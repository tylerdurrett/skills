import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import test from 'node:test'
import { run } from './discussion.mjs'

const alex = 'alex-dev'
const sam = 'sam-dev'
const issue = 'repos/{owner}/{repo}/issues'
const row = (id, login, body) => ({
  id, user: { login }, body, created_at: '2026-12-18T10:00:00Z', html_url: 'https://example.org/#' + id,
})

// Stub only gh. A hook can interleave another checkout or interrupt a write.
function checkout(rows, login, post = add => add(), ticket = { labels: [{ name: 'wayfinder:map' }] }) {
  function exec(binary, [api, path, ...flags], { input }) {
    assert.deepEqual([binary, api], ['gh', 'api'])
    if (path === 'user') return JSON.stringify({ login })
    if (path === issue + '/1') {
      if (input) {
        assert.deepEqual(flags, ['--method', 'PATCH', '--input', '-'])
        post(() => Object.assign(ticket, JSON.parse(input)))
      }
      return JSON.stringify(ticket)
    }
    if (input) {
      assert.equal(path, issue + '/1/comments')
      assert.deepEqual(flags, ['--input', '-'])
      post(() => rows.push(row(rows.length + 1, login, JSON.parse(input).body)))
      return JSON.stringify(rows.at(-1) ?? {})
    }
    assert.deepEqual(flags, ['--paginate', '--slurp'])
    assert.ok([issue + '?state=open&labels=wayfinder:map&per_page=100', issue + '/1/comments?per_page=100'].includes(path))
    return JSON.stringify([rows.slice(0, 100), rows.slice(100)])
  }
  return (command, draft) => run(command.split(' '), exec, draft)
}

test('the CLI rejects missing arguments before calling gh', () => {
  const result = spawnSync(process.execPath, ['discussion.mjs'], { cwd: import.meta.dirname, env: { PATH: '' } })
  assert.equal(result.status, 1)
  assert.match(result.stderr.toString(), /Expected a GitHub issue number/)
})

test('discovery shows both matches across pages, excluding PRs', () => {
  const maps = Array.from({ length: 101 }, (_, i) => ({
    number: i + 1, title: 'Video', assignees: [{ login: sam }], pull_request: i > 0 && i < 100 ? {} : null,
  }))
  const found = checkout(maps, alex)('maps')
  assert.deepEqual(found.map(m => m.number), [1, 101])
  assert.deepEqual(found[1].assignees, [sam])
})

test('a solo interview can resume, save a plan and publish without other participants', () => {
  const rows = []
  const map = { body: 'Export formats', labels: [{ name: 'wayfinder:map' }] }
  const first = checkout(rows, alex, undefined, map)
  first('save 1 ' + first('history 1').revision, 'Plan v1: export CSV.')
  const resumed = checkout(rows, alex, undefined, map)
  const plan = resumed('history 1')
  assert.equal(plan.comments[0].body, 'Plan v1: export CSV.')
  resumed('save 1 ' + plan.revision, 'Approve v1.')
  const claim = resumed('claim 1 publish')
  resumed('update-map 1 ' + claim.revision + ' publish', '**Resulting spec:** #2')
  resumed('release 1 publish Published.')
  assert.equal(resumed('history 1').body, '**Resulting spec:** #2')
  assert.ok(rows.every(r => r.user.login === alex))
})

test('two interviewers save only the question and answer, without claims', () => {
  const rows = []
  const ticket = { labels: [{ name: 'wayfinder:grilling' }] }
  const a = checkout(rows, alex, undefined, ticket)
  const b = checkout(rows, sam, undefined, ticket)
  const start = a('history 1').revision
  assert.throws(() => a('claim 1 token'), /map/)
  assert.throws(() => a('update-map 1 ' + start, 'Summary'), /map/)
  assert.throws(() => checkout(rows, null)('save 1 ' + start, 'Question'), /authenticated/)
  assert.throws(() => a('save 1 ' + start, '<!-- wayfinder-claim:old -->'), /Markdown/)
  const question = 'Which states? I recommend Intake then Edit.'
  const answer = 'Yes, use your recommendation.'
  a('save 1 ' + start, question)
  assert.throws(() => b('save 1 ' + start, answer), /Reread/)
  b('save 1 ' + b('history 1').revision, answer)
  assert.deepEqual(rows.map(r => r.body), [question, answer])
  assert.deepEqual(a('history 1').comments.map(c => c.login), [alex, sam])
})

test('competing publishers leave one winner and readable status comments', () => {
  const rows = []
  const map = { body: 'Plan', labels: [{ name: 'wayfinder:map' }] }
  assert.throws(() => checkout(rows, null)('claim 1 unknown'), /authenticated/)
  const a = checkout(rows, alex, undefined, map)
  const b = checkout(rows, sam, add => { a('claim 1 first'); add() }, map)
  assert.throws(() => b('claim 1 second'), /lost/)
  assert.ok(rows.at(-1).body.endsWith('<!-- wayfinder-release:second -->'))
  const { active, revision } = a('history 1')
  assert.deepEqual(active.map(c => c.login), [alex])
  assert.throws(() => b('save 1 ' + revision, 'My answer'), /claim/)
  assert.throws(() => b('update-map 1 ' + revision + ' first', 'My spec'), /claim/)
  assert.throws(() => a('update-map 1 ' + revision, 'My spec'), /claim/)
  a('update-map 1 ' + revision + ' first', 'Resulting spec #17')
  assert.equal(b('history 1').body, 'Resulting spec #17')
  assert.throws(() => a('release 1 first'), /outcome/)
  a('release 1 first Published.')
  assert.deepEqual(b('history 1').active, [])
  assert.ok(rows.every(r => !r.body.startsWith('<!--')))
  assert.equal(b('history 1').comments.at(-1).body, 'Published.')
})

test('a delayed claim cannot revive its token after a retry and release', () => {
  const rows = [row(1, alex, '<!-- wayfinder-release:old -->')]
  let delayed
  const first = checkout(rows, alex, add => { delayed = add; throw Error('timeout') })
  assert.throws(() => first('claim 1 old'), /timeout/)
  const retry = checkout(rows, alex)
  retry('claim 1 old')
  retry('release 1 old Paused.')
  delayed()
  assert.deepEqual(retry('history 1').active, [])
  assert.throws(() => retry('claim 1 old'), /retired/)
  assert.equal(checkout(rows, sam)('claim 1 new').active[0].login, sam)
})

test('a crash leaves a visible claim until explicit recovery', () => {
  const rows = []
  const a = checkout(rows, alex)
  const b = checkout(rows, sam)
  a('claim 1 old')
  assert.throws(() => b('claim 1 new'), /lost/)
  assert.throws(() => b('release 1 old'), /abandonment/)
  b('release 1 old confirmed')
  b('release 1 old confirmed')
  assert.equal(b('history 1').comments.at(-1).body, 'confirmed')
  assert.throws(() => a('claim 1 old'), /retired/)
  assert.equal(b('claim 1 new').active[0].login, sam)
  assert.equal(rows.length, 3)
})

test('early wording, author and links survive later revisions beyond a GitHub page', () => {
  const early = 'I recommend Intake then Edit.\n\n“Yes, use your recommendation.”'
  const rows = [row(1, sam, early)]
  for (let i = 2; i <= 100; i++) rows.push(row(i, alex, 'Review ' + i))
  rows.push(row(101, sam, 'Version 2 replaces [the original](https://example.org/#1)'))
  rows.push(row(102, sam, '<!-- wayfinder-claim:late -->'))
  const a = checkout(rows, alex)
  assert.equal(a('history 1').page, 11)
  assert.equal(a('history 1 1').active[0].login, sam)
  assert.match(a('history 1').comments[0].body, /Version 2/)
  const first = a('history 1 1').comments[0]
  assert.deepEqual(first, { login: sam, time: rows[0].created_at, link: rows[0].html_url, body: early })
  assert.equal(rows.length, 102)
})

test('unreleased legacy markers block edits until recovery, then stay out of the transcript', () => {
  const rows = [row(1, alex, '<!-- wayfinder-claim:old -->')]
  const b = checkout(rows, sam, undefined, { labels: [{ name: 'wayfinder:grilling' }] })
  const start = b('history 1')
  assert.deepEqual(start.comments, [])
  assert.throws(() => b('save 1 ' + start.revision, 'Answer'), /claim/)
  b('release 1 old Recovered.')
  b('save 1 ' + b('history 1').revision, 'Answer')
  assert.deepEqual(b('history 1').comments.map(c => c.body), ['Recovered.', 'Answer'])
})

test('map edits detect stale descriptions, new replies and overlapping writes without posting', () => {
  const rows = []
  const map = { body: 'Plan', labels: [{ name: 'wayfinder:map' }] }
  const a = checkout(rows, alex, undefined, map)
  const b = checkout(rows, sam, undefined, map)
  const start = a('history 1')
  const edit = b('update-map 1 ' + start.revision, start.body + ' + Sam')
  assert.throws(() => a('update-map 1 ' + start.revision, 'Plan + Alex'), /Reread/)
  assert.equal(a('history 1').body, 'Plan + Sam')
  assert.equal(rows.length, 0)
  b('save 1 ' + edit.revision, 'Hold')
  assert.throws(() => a('update-map 1 ' + edit.revision, 'Ready'), /Reread/)
  const latest = a('history 1')
  a('update-map 1 ' + latest.revision, latest.body + ' + Alex')
  assert.equal(map.body, 'Plan + Sam + Alex')
  const race = checkout(rows, alex, add => { add(); map.body = 'Concurrent edit' }, map)
  assert.throws(() => race('update-map 1 ' + a('history 1').revision, 'Ready'), /Reread/)
  assert.equal(map.body, 'Concurrent edit')
  assert.deepEqual(rows.map(r => r.body), ['Hold'])
})

test('stale edits stop a save. A concurrent reply during POST is surfaced and preserved', () => {
  const rows = [row(1, sam, 'Pending')]
  const a = checkout(rows, alex)
  const old = a('history 1').revision
  rows[0].body = 'Please wait'
  assert.throws(() => a('save 1 ' + old, 'Done'), /Reread/)
  assert.equal(rows.length, 1)
  const live = a('history 1').revision
  const racing = checkout(rows, alex, add => { rows.push(row(2, sam, 'New answer')); add() })
  assert.throws(() => racing('save 1 ' + live, 'Follow-up'), /Saved.*Reread/)
  assert.deepEqual(a('history 1').comments.map(c => c.body), ['Please wait', 'New answer', 'Follow-up'])
})

test('a lost map response is verified and a new reply during the edit forces a reread', () => {
  const rows = []
  const map = { body: 'Original', labels: [{ name: 'wayfinder:map' }] }
  const lost = checkout(rows, alex, add => { add(); throw Error('timeout') }, map)
  const saved = lost('update-map 1 ' + lost('history 1').revision, 'Revised')
  assert.equal(lost('history 1').revision, saved.revision)
  const race = checkout(rows, alex, add => { add(); rows.push(row(1, sam, 'Hold')) }, map)
  assert.throws(() => race('update-map 1 ' + saved.revision, 'Ready'), /Reread/)
  assert.equal(race('history 1').comments[0].body, 'Hold')
})

test('failed, uncertain and repeated saves leave one verified copy', () => {
  const rows = []
  const offline = checkout(rows, sam, () => { throw Error('offline') })
  const lost = checkout(rows, sam, add => { add(); throw Error('timeout') })
  const save = 'save 1 ' + lost('history 1').revision
  const body = 'Plan 1 — hold for review.'
  assert.throws(() => offline(save, body), /offline/)
  assert.throws(() => checkout(rows, sam, () => {})(save, body), /unverified/)
  assert.equal(lost(save, body).link, rows.at(-1).html_url)
  assert.equal(lost(save, body).link, rows.at(-1).html_url)
  assert.equal(rows.length, 1)
})

test('a delayed write landing during retry reports both links and preserves all replies', () => {
  const body = '2026-12-18 12:04 UTC · Hold publication.'
  const rows = [row(1, alex, body)]
  const session = checkout(rows, sam)
  const save = 'save 1 ' + session('history 1').revision
  let delayed
  const first = checkout(rows, sam, add => { delayed = add; throw Error('timeout') })
  assert.throws(() => first(save, body), /timeout/)
  const retry = checkout(rows, sam, add => { delayed(); add() })
  const duplicate = { message: 'Duplicate draft. Reconcile https://example.org/#2 and https://example.org/#3' }
  assert.throws(() => retry(save, body), duplicate)
  assert.throws(() => session(save, body), duplicate)
  assert.deepEqual(session('history 1').comments.map(c => c.login), [alex, sam, sam])
})

test('reviewers see a hold, scoped exception and new plan before retrying', () => {
  const rows = []
  const a = checkout(rows, alex)
  const b = checkout(rows, sam)
  const plan = '2026-12-18 12:00 UTC · Plan v1. Require Intake. Prototype A at 36c212a.'
  const verdict = '12:02 Alex · I accept A at 36c212a and approve v1.'
  const hold = '12:04 Sam · I disagree. Make Intake optional. Hold publication.'
  const waiver = '12:06 Alex · Waive Sam’s verdict on A at 36c212a only. Keep the hold.'
  const next = '12:07 Plan v2 supersedes v1. Intake is optional. Requested reviews pending.'

  const start = a('history 1').revision
  const first = a('save 1 ' + start, plan)
  const approval = a('save 1 ' + first.revision, verdict)
  const objection = b('save 1 ' + approval.revision, hold)
  const change = a('save 1 ' + objection.revision, waiver)
  const current = a('save 1 ' + change.revision, next)
  assert.throws(() => a('save 1 ' + approval.revision, 'Publish v1'), /Reread/)
  assert.throws(() => a('save 1 ' + first.revision, verdict), /Reread/)
  assert.throws(() => a('save 1 ' + current.revision, verdict), /Date/)
  assert.deepEqual(b('history 1').comments.map(c => c.body), [plan, verdict, hold, waiver, next])
})
