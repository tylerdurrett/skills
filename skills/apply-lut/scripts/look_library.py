"""Local Apple Log 2 conversion and a starter set of Rec. 709 creative LUTs."""

from dataclasses import dataclass
from hashlib import sha256
from itertools import product
from pathlib import Path
from struct import iter_unpack
from tempfile import NamedTemporaryFile

IMOVIE = Path("/Applications/iMovie.app/Contents/Frameworks/Helium.framework/Versions/A/Resources")
APPLE_NAME = "AppleLog2ToRec709_v0.9"
APPLE_SHA256 = "5ea3dc2faaaec00e2618c5543349178396a089f4fa71d2d90b7b3b75911e3699"


@dataclass(frozen=True)
class Look:
    name: str
    note: str
    cubes: tuple[Path, ...]


def write_cube(path, size, colors):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", dir=path.parent, delete=False) as f:
        print(f'LUT_3D_SIZE {size}', file=f)
        for r, g, b in colors:
            print(f'{r:.8f} {g:.8f} {b:.8f}', file=f)
    Path(f.name).replace(path)


def apple_cube(folder):
    cube = folder / f"{APPLE_NAME}.cube"
    if not cube.exists():
        source = IMOVIE / f"{APPLE_NAME}.3dlut"
        data = source.read_bytes() if source.exists() else b""
        if sha256(data).hexdigest() != APPLE_SHA256:
            raise SystemExit(f"Matching iMovie table unavailable. Supply Apple's Apple Log 2 to Rec. 709 .cube at {cube}")
        # This iMovie resource is a headerless 65³ grid, R fastest, big-endian RGB16.
        samples = iter_unpack(">HHH", data)
        write_cube(cube, 65, ((r / 65535, g / 65535, b / 65535) for r, g, b in samples))
    return cube


def grade(name, r, g, b):
    """Grade display RGB. Fade the tints at both ends of the tonal range."""
    y = .2126*r + .7152*g + .0722*b
    mid = 4*y*(1-y)
    if name == "Soft Portrait":
        # Ease magenta spill in the midtones without warming the lamp further.
        lift = .064*mid
        pink = max(0, min(r-g, b-g))
        rgb = (.90*r + .10*y + lift, .90*g + .10*y + lift + .018*mid + .32*pink,
               .90*b + .10*y + lift - .016*mid - .22*pink)
    elif name == "Amber":
        base = .05 + .91*y + .025*mid
        rgb = (base + .81*(r-y) + .060*mid, base + .81*(g-y) + .012*mid,
               base + .81*(b-y) - .071*mid)
    elif name == "Deep Teal":
        base = y + .23*(y-.5)*mid
        cool = mid*(1-y)
        rgb = (base + .93*(r-y) - .096*cool, base + .93*(g-y) + .044*cool,
               base + .93*(b-y) + .073*cool)
    elif name == "Silver":
        value = .36*r + .55*g + .09*b
        rgb = (value + .21*(value-.40)*4*value*(1-value),) * 3
    else:
        raise ValueError(name)
    return tuple(max(0, min(1, c)) for c in rgb)


def library(project, folder=None):
    local = (project / "luts").resolve()
    folder = folder.resolve() if folder else local
    apple = apple_cube(folder)
    looks = [Look("Rec. 709", "Apple’s SDR conversion", (apple,))]
    for name, note in [
        ("Soft Portrait", "Brighter mids, softer pinks"),
        ("Amber", "Warm tones, lifted blacks"),
        ("Deep Teal", "Cool shadows, more contrast"),
        ("Silver", "Rich black and white"),
    ]:
        cube = folder / "starter" / f"{name}.cube"
        if not cube.exists():
            # .cube indexing increments red first.
            grid = product((i / 32 for i in range(33)), repeat=3)
            write_cube(cube, 33, (grade(name, r, g, b) for b, g, r in grid))
        looks.append(Look(name, note, (apple, cube)))

    # The folder determines the input color space. Never stack two conversions.
    for root in dict.fromkeys([folder, local]):
        for folder, prefix, note in [
            ("apple-log-2", (), "Apple Log 2 to Rec. 709"),
            ("rec709", (apple,), "After Apple’s conversion"),
        ]:
            for path in sorted((root / folder).glob("*")):
                if path.suffix.lower() == ".cube" and path.is_file():
                    if path.stem.casefold() in {look.name.casefold() for look in looks}:
                        raise SystemExit(f"Duplicate look name. Rename {path}")
                    looks.append(Look(path.stem, note, prefix + (path,)))
    return looks
