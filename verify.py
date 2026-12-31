"""Copy only the approved, hash-verified static dashboard. Run no incoming code."""
from hashlib import sha256
from pathlib import Path
import re
import sys

FILES = frozenset("""
index.html daily-candle-history.json eod-chains.json eod-iv-history.json
exchange-calendar.json expiry-volatility-models.json index-pilot-history.json
index-research.json latest-snapshot.json live_state.json pricing-inputs.json
secondary-latest-snapshot.json smile-history.json apple-touch-icon.png
favicon-192.png favicon-48.png favicon-96.png icon-512.png og-image.png
favicon.ico favicon.svg scripts/d1-feed.js scripts/desk-surface.js
scripts/eod-desk.js scripts/expiry-chain.js scripts/index-pilot.js
scripts/options-charts.js scripts/remaining-volatility.js scripts/snapshot-metrics.js
scripts/trading-sessions.js scripts/desk-presentation.css vendor/chart.umd.js
vendor/dashboard.css vendor/jetbrains-mono.woff2 vendor/licenses.txt
vendor/plus-jakarta-sans.woff2
""".split())

def check(ok):
    if not ok:
        raise ValueError("Unexpected public release")


def decision(revision, expected, served_revision, served_manifest, receipt):
    """Compare exact bytes. A previous partial sync can repair only its receipt."""
    check(re.fullmatch("[0-9a-f]{40}", revision))
    check(re.fullmatch("[0-9a-f]{64}", expected))
    head = (revision + "\n").encode("ascii")
    if served_revision != head or sha256(served_manifest).hexdigest() != expected:
        return "publish"
    if not re.fullmatch(head + expected.encode("ascii") + rb"\n[1-9][0-9]*\n", receipt):
        return "repair"
    return "current"


def stage(source, dest, revision):
    check(re.fullmatch("[0-9a-f]{40}", revision))
    # A rollback to a release before the replay must remain possible.
    expected = FILES
    script = source / "scripts/expiry-chain.js"
    check(not script.parent.is_symlink() and not script.is_symlink() and script.is_file()
          and 0 < script.stat().st_size <= 32_000_000)
    if b"expiry-replay.json" in script.read_bytes():
        expected = FILES | {"expiry-replay.json"}
    for item in source.rglob("*"):
        if item.relative_to(source).parts[0] == ".git":
            continue
        check(not item.is_symlink())
        if item.is_dir():
            check(item.relative_to(source).as_posix() in {"vendor", "scripts"})
        else:
            check(item.relative_to(source).as_posix() in expected | {"robots.txt", "release.sha256"})
            check(item.is_file() and 0 < item.stat().st_size <= 32_000_000)
    files = {}
    manifest = (source / "release.sha256").read_bytes()
    for line in manifest.decode("ascii").splitlines():
        h, file = line.split("  ")
        check(file in expected and file not in files)
        data = (source / file).read_bytes()
        check(sha256(data).hexdigest() == h)
        files[file] = data
    check(files.keys() == expected and sum(map(len, files.values())) < 128_000_000)
    check(b'href="https://pankagsaini.github.io/lab/"' in files["index.html"])
    check(b'/github/v1/' in files["scripts/d1-feed.js"])
    dest.mkdir(exist_ok=False)
    for name, data in files.items():
        path = dest / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    (dest / "robots.txt").write_bytes(b"User-agent: *\nDisallow: /lab/\n")
    (dest / "release.sha256").write_bytes(manifest)
    (dest / "build.txt").write_bytes((revision + "\n").encode("ascii"))


if __name__ == "__main__":
    if sys.argv[1] == "--compare":
        folder = Path(sys.argv[2])
        print(decision(sys.argv[3], sys.argv[4], *(
            (folder / f).read_bytes() for f in ("build.txt", "served.sha256", "receipt.txt")
        )))
    else:
        stage(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
