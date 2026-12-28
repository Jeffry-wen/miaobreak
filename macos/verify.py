"""Offline integrity checks for the two ad-hoc signed Mach-O slices and bundle."""
from hashlib import sha256
import json
from pathlib import Path
import plistlib
from struct import unpack_from
import sys


def check(condition, description):
    if not condition:
        raise ValueError(description)


def verify_slice(image, cpu, seals, bundle_id):
    magic, kind, _, filetype, count = unpack_from("<5I", image)
    check((magic, kind, filetype) == (0xfeedfacf, cpu, 2), "Invalid Mach-O executable")
    pos = 32
    signature = None
    for _ in range(count):
        cmd, size = unpack_from("<II", image, pos)
        if cmd == 0x1d:  # LC_CODE_SIGNATURE
            limit, length = unpack_from("<II", image, pos + 8)
            signature = image[limit:limit + length]
        pos += size
    check(signature and unpack_from(">I", signature)[0] == 0xfade0cc0, "Missing signature")
    slots = dict(unpack_from(">II", signature, 12 + 8*i)
                 for i in range(unpack_from(">I", signature, 8)[0]))
    directory = signature[slots[0]:]
    magic, _, _, flags, hashes, name, special, pages, end, width, kind, _, shift = unpack_from(">9I4B", directory)
    check(magic == 0xfade0c02 and flags & 2 and (width, kind) == (32, 2), "Expected ad-hoc SHA-256")
    check(directory[name:].split(b"\0", 1)[0].decode() == bundle_id, "Bundle identifier mismatch")
    step = 1 << shift
    check(end == limit and pages == (end + step - 1) // step and special >= 3, "Invalid code coverage")
    for slot in range(pages):
        block = image[slot * step:min(end, (slot + 1) * step)]
        start = hashes + slot * width
        check(directory[start:start+width] == sha256(block).digest(), f"Invalid code page {slot}")
    for slot, blob in seals.items():
        start = hashes - slot * width
        check(directory[start:start+width] == sha256(blob).digest(), f"Invalid seal {slot}")


def verify(app):
    contents = app / "Contents"
    seals = {1: (contents / "Info.plist").read_bytes(),
             3: (contents / "_CodeSignature/CodeResources").read_bytes()}
    info = plistlib.loads(seals[1])
    executable = contents / "MacOS" / info["CFBundleExecutable"]
    check(executable.stat().st_mode & 0o111, "App executable bit is missing")
    binary = executable.read_bytes()
    check(unpack_from(">II", binary) == (0xcafebabe, 2), "Expected Universal 2")
    expected = {0x0100000c, 0x01000007}
    for i in range(2):
        cpu, _, offset, length, _ = unpack_from(">5I", binary, 8 + i * 20)
        expected.remove(cpu)
        verify_slice(binary[offset:offset+length], cpu, seals, info["CFBundleIdentifier"])
    resources = plistlib.loads(seals[3])["files2"]
    base = contents / "Resources"
    check(set(resources) == {str(p.relative_to(contents)) for p in base.iterdir()}, "Resource manifest mismatch")
    for path, entry in resources.items():
        check(sha256((contents / path).read_bytes()).digest() == entry["hash2"], path)
    catalog = json.loads((base / "catalog.json").read_text(encoding="utf-8"))
    check(len(catalog["cats"]) == 50 and len(catalog["titles"]) == 5, "Invalid catalog")
    for c in catalog["cats"]:
        for key in ("key", "scene"):
            check((base / (c[key] + ".png")).is_file(), f"Missing art {c[key]}")
    for name in ("royal-box", "royal-dusk", "royal-tide", "royal-dawn"):
        png = (base / (name + ".png")).read_bytes()
        check(png.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"), f"Invalid PNG {name}")
        width, height = unpack_from(">II", png, 16)
        # The unopened box appears only in a 160 × 92 tile. Skies also fill a reminder window.
        nominal, minimum = (800, 184) if name == "royal-box" else (1600, 460)
        check(height >= minimum and abs(width*460 - height*nominal) <= nominal,
              f"Unexpected dimensions for {name}")
    print("Verified arm64 + x86_64 code pages, Info.plist and", len(resources), "sealed resources")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
