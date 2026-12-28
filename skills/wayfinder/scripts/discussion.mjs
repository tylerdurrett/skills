// Check ordinary writes against GitHub. Only spec publication claims the map.
import { execFileSync } from 'node:child_process'
import { hash } from 'node:crypto'
import { existsSync, readFileSync, realpathSync } from 'node:fs'

const issues = 'repos/{owner}/{repo}/issues'
const marker = /(?:^|\n)<!-- wayfinder-(claim|release):([^\s<>]+) -->$/
const clean = body => body.replaceAll('\r\n', '\n').trimEnd()
const revision = ({ body, state }, comments) =>
  hash('sha256', JSON.stringify([body, state, comments])).slice(0, 16)

function discussion(issue, rows) {
  const claimed = new Set()
  const active = new Map()
  const comments = []
  for (let { body, ...author } of rows) {
    const control = marker.exec(body)
    if (control) {
      const [, action, token] = control
      if (action === 'release') active.delete(token)
      else if (!claimed.has(token)) {
        claimed.add(token)
        active.set(token, { token, ...author })
      }
      body = body.slice(0, control.index).trimEnd()
    }
    if (body) comments.push({ ...author, body })
  }
  return { issue, rows, claimed, active: [...active.values()], comments, revision: revision(issue, comments) }
}

export function run(args, exec = execFileSync, draft) {
  const [command, number, value, arg] = args
  function api(path, flags = [], input) {
    return JSON.parse(exec('gh', ['api', path, ...flags], { input, maxBuffer: 64 * 1024 * 1024 }))
  }
  const all = path => api(path, ['--paginate', '--slurp']).flat()
  if (command === 'maps' && args.length === 1) {
    return all(issues + '?state=open&labels=wayfinder:map&per_page=100')
      .filter(issue => !issue.pull_request)
      .map(({ number, title, html_url: link, updated_at: time, assignees }) =>
        ({ number, title, link, time, assignees: assignees.map(user => user.login) }))
  }

  if (!/^[1-9]\d*$/.test(number) || args.length > 4) throw Error('Expected a GitHub issue number')
  const path = issues + '/' + number
  function read() {
    const rows = all(path + '/comments?per_page=100').map(({ user, created_at, html_url, body }) =>
      ({ login: user?.login, time: created_at, link: html_url, body: clean(body) }))
    return discussion(api(path), rows)
  }
  if (command === 'history') {
    const { issue, active, comments, revision } = read()
    const pages = Math.max(1, Math.ceil(comments.length / 10))
    const page = Number(value ?? pages)
    if (arg || !Number.isInteger(page) || page < 1 || page > pages) throw Error('Expected page 1–' + pages)
    return { body: issue.body, state: issue.state, active, revision, page, pages, comments: comments.slice((page - 1) * 10, page * 10) }
  }

  if (!['claim', 'save', 'update-map', 'release'].includes(command) || !value || /[\s<>]/.test(value) ||
      (['claim', 'save'].includes(command) && args.length !== 3))
    throw Error('Expected save N REV, update-map N REV [TOKEN], claim N TOKEN or release N TOKEN OUTCOME')
  // Finish reading stdin before checking for concurrent changes.
  const editing = command === 'save' || command === 'update-map'
  if (editing) {
    draft = clean(draft ?? readFileSync(0, 'utf8'))
    if (!draft || marker.test(draft)) throw Error('Expected a Markdown draft')
  }
  const { login } = api('user')
  if (!login) throw Error('No authenticated GitHub login')
  let current = read()
  const isMap = () => !current.issue.pull_request && current.issue.labels.some(l => l.name === 'wayfinder:map')
  const owns = token => current.active[0]?.token === token && current.active[0].login === login
  function find(body) {
    const matches = current.rows.filter(c => c.login === login && c.body === body)
    if (command === 'save' && matches.length > 1)
      throw Error('Duplicate draft. Reconcile ' + matches.map(c => c.link).join(' and '))
    return matches[0]
  }

  function write(target, flags, body) {
    // A lost response may still have left a verifiable write.
    let failure
    try { api(target, [...flags, '--input', '-'], JSON.stringify({ body })) } catch (error) { failure = error }
    current = read()
    return failure
  }

  function append(body) {
    const failure = write(path + '/comments', [], body)
    const saved = find(body)
    if (!saved?.link) throw failure ?? Error('Write unverified. Keep the draft and retry unchanged.')
    return saved
  }

  if (editing) {
    const body = draft
    const canWrite = () => arg ? owns(arg) : !current.active.length
    if (!canWrite()) throw Error('Check the active claim before writing.')
    if (command === 'update-map') {
      if (!isMap()) throw Error('Expected a Wayfinder map')
      if (value !== current.revision) throw Error('Map changed. Reread and merge before editing.')
      const expected = revision({ ...current.issue, body }, current.comments)
      if (current.issue.body !== body) {
        const failure = write(path, ['--method', 'PATCH'], body)
        if (failure && current.issue.body !== body) throw failure
      }
      if (!isMap() || !canWrite() || current.revision !== expected)
        throw Error('Map edit unverified. Reread and reconcile before continuing.')
      return { revision: current.revision }
    }

    let saved = find(body)
    if (!saved) {
      if (value !== current.revision) throw Error('Discussion changed. Reread before saving.')
      saved = append(body)
    }
    // Only an identical draft against its original view is an automatic retry.
    const { issue, comments } = current
    if (!canWrite() || saved.link !== comments.at(-1)?.link || value !== revision(issue, comments.slice(0, -1)))
      throw Error('Saved at ' + saved.link + '. Reread history. Date any new exchange separately.')
    return { link: saved.link, revision: current.revision }
  }

  const token = value
  const holder = () => current.active.find(c => c.token === token)
  const claim = '<!-- wayfinder-claim:' + token + ' -->'
  const release = '<!-- wayfinder-release:' + token + ' -->'
  const known = current.claimed.has(token)
  if (command === 'release') {
    if (!holder() && !known) throw Error('Unknown claim')
    if (!arg?.trim() || marker.test(arg.trim()))
      throw Error('Include the publication outcome or explain verified abandonment.')
    if (holder()) append(arg.trim() + '\n\n' + release)
    if (holder()) throw Error('Release unverified')
  } else {
    if (!isMap()) throw Error('Only claim a Wayfinder map for spec publication.')
    if (!current.active.length && !known) append('Preparing to publish the agreed plan as a spec.\n\n' + claim)
    if (!owns(token)) {
      if (holder()?.login === login) append('Another session is publishing this spec. Stepping aside.\n\n' + release)
      throw Error('Claim lost or retired. Check history before continuing.')
    }
  }
  return { active: current.active, revision: current.revision }
}

const entry = process.argv[1]
if (entry && existsSync(entry) && realpathSync(entry) === import.meta.filename) {
  try { console.log(JSON.stringify(run(process.argv.slice(2)), null, 2)) }
  catch (error) { console.error(error.message); process.exitCode = 1 }
}
