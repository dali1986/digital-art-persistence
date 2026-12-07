#!/usr/bin/env python3
"""conservator: package, check and log browser-based digital artworks.

Each work lives in STORE/<id>/ as two linked objects:

  genesis/   a BagIt bag, immutable once sealed, addressed by its manifest hash
  ledger/    an append-only, hash-chained record of everything done since

Since 0.3 every ledger entry can be signed (Ed25519), and the ledger can be
exported as a portable persistence record that anyone can verify without this
store: see keygen, parties, link-token, attest, anchored, record, record-verify.

Commands: intake, seal, check, drill, status, route, export, anchor, document-add,
          ledger-verify, version-new, version-test, version-seal, version-approve
"""
import argparse
import contextlib
import datetime as dt
import functools
import hashlib
import http.server
import json
import os
import platform
import re
import shutil
import sys
import tempfile
import threading
import zipfile
from pathlib import Path
from urllib.parse import urlencode

VERSION = "0.3.0"
HERE = Path(__file__).resolve().parent
HARNESS = HERE / "harness.js"
TEMPLATES = HERE / "templates"

DEFAULT_PROCEDURE = {
    "entry": "index.html",
    "url_params": {},
    "viewport": [480, 270],
    "seed": 1,
    "fps": 30,
    "epoch_ms": 1767225600000,
    "settle_ms": 1500,
    "budget_s": 40,
    "capture_frames": [],
    "metric": {
        "name": "block SSIM (8x8, luma) and changed-pixel fraction (any channel differs by more than 8/255)",
        "ssim_min": 0.98,
        "changed_fraction_max": 0.02,
    },
}

CHROME_ARGS = [
    "--use-angle=swiftshader",
    "--enable-unsafe-swiftshader",
    "--ignore-gpu-blocklist",
    "--hide-scrollbars",
    "--force-color-profile=srgb",
    "--disable-lcd-text",
    "--mute-audio",
]


# ----------------------------------------------------------------- utilities

def now_iso():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def die(msg, code=2):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)


def work_dir(store, wid):
    w = Path(store) / wid
    if not w.is_dir():
        die(f"no work '{wid}' in {store}")
    return w


def all_ids(store):
    return sorted(p.name for p in Path(store).iterdir() if (p / "genesis").is_dir())


def is_sealed(work):
    return (work / "genesis" / "manifest-sha256.txt").is_file()


def genesis_hash(work):
    m = work / "genesis" / "manifest-sha256.txt"
    return sha256_file(m) if m.is_file() else None


def read_json(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def write_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# -------------------------------------------------------------------- ledger

def ledger_path(work):
    return work / "ledger" / "ledger.jsonl"


def ledger_entries(work):
    p = ledger_path(work)
    if not p.is_file():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


SIGNER = {"key": None, "name": None}   # set in main() from --key / --as


def load_private_key(path):
    from cryptography.hazmat.primitives import serialization
    return serialization.load_pem_private_key(Path(path).read_bytes(), password=None)


def public_id(private_key):
    from cryptography.hazmat.primitives import serialization
    raw = private_key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return "ed25519:" + raw.hex()


def read_key_id(value):
    """Accept 'ed25519:<hex>' or a path to a .pub file holding that string."""
    if value is None:
        return None
    if value.startswith("ed25519:"):
        return value.strip()
    return Path(value).read_text(encoding="utf-8").strip()


def signature_ok(entry):
    """True, False, or None when the entry is unsigned."""
    if "sig" not in entry:
        return None
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        key = Ed25519PublicKey.from_public_bytes(bytes.fromhex(entry["signer"]["key"].split(":", 1)[1]))
        key.verify(bytes.fromhex(entry["sig"]), bytes.fromhex(entry["hash"]))
        return True
    except Exception:
        return False


def entry_hash(entry):
    body = {k: v for k, v in entry.items() if k not in ("hash", "sig")}
    return sha256_bytes(json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())


def ledger_append(work, typ, data):
    entries = ledger_entries(work)
    entry = {
        "seq": len(entries) + 1,
        "ts": now_iso(),
        "type": typ,
        "genesis": genesis_hash(work),
        "tool": f"conservator {VERSION}",
        "data": data,
        "prev": entries[-1]["hash"] if entries else "0" * 64,
    }
    key = load_private_key(SIGNER["key"]) if SIGNER["key"] else None
    if key:
        entry["signer"] = {"name": SIGNER["name"] or "unnamed", "key": public_id(key)}
    entry["hash"] = entry_hash(entry)
    if key:
        entry["sig"] = key.sign(bytes.fromhex(entry["hash"])).hex()
    p = ledger_path(work)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, sort_keys=True, ensure_ascii=False) + "\n")
    return entry


def ledger_verify(work):
    prev = "0" * 64
    for i, e in enumerate(ledger_entries(work), 1):
        if e.get("seq") != i:
            return False, f"entry {i}: sequence number is {e.get('seq')}"
        if e.get("prev") != prev:
            return False, f"entry {i}: does not chain to the entry before it"
        if entry_hash(e) != e.get("hash"):
            return False, f"entry {i}: content does not match its hash"
        if signature_ok(e) is False:
            return False, f"entry {i}: signature does not verify"
        prev = e["hash"]
    return True, f"{len(ledger_entries(work))} entries, chain intact"


# --------------------------------------------------------------------- BagIt

def bag_files(root, sub="data"):
    base = root / sub
    return sorted(p for p in base.rglob("*") if p.is_file())


def write_bag(root, ident):
    """Write BagIt tag files for the payload under root/data. Returns manifest hash."""
    files = bag_files(root)
    lines, octets = [], 0
    for p in files:
        octets += p.stat().st_size
        lines.append(f"{sha256_file(p)}  {p.relative_to(root).as_posix()}")
    (root / "manifest-sha256.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (root / "bagit.txt").write_text("BagIt-Version: 1.0\nTag-File-Character-Encoding: UTF-8\n", encoding="utf-8")
    (root / "bag-info.txt").write_text(
        f"External-Identifier: {ident}\nBagging-Date: {now_iso()[:10]}\n"
        f"Payload-Oxum: {octets}.{len(files)}\nBag-Software-Agent: conservator {VERSION}\n",
        encoding="utf-8",
    )
    tags = [f"{sha256_file(root / n)}  {n}" for n in ("bag-info.txt", "bagit.txt", "manifest-sha256.txt")]
    (root / "tagmanifest-sha256.txt").write_text("\n".join(tags) + "\n", encoding="utf-8")
    return sha256_file(root / "manifest-sha256.txt"), len(files), octets


def verify_bag(root):
    """Re-hash every file against the manifests. Returns (ok, problems)."""
    problems = []
    for mname in ("tagmanifest-sha256.txt", "manifest-sha256.txt"):
        m = root / mname
        if not m.is_file():
            return False, [f"{mname} is missing"]
        listed = set()
        for line in m.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            digest, rel = line.split("  ", 1)
            listed.add(rel)
            p = root / rel
            if not p.is_file():
                problems.append(f"missing: {rel}")
            elif sha256_file(p) != digest:
                problems.append(f"changed: {rel}")
        if mname == "manifest-sha256.txt":
            for p in bag_files(root):
                rel = p.relative_to(root).as_posix()
                if rel not in listed:
                    problems.append(f"unlisted: {rel}")
    return not problems, problems


# ---------------------------------------------------------------- static scan

LOAD_PATTERNS = [
    (r"<script[^>]+src=[\"'](https?:)?//([^\"']+)[\"']", "script"),
    (r"<link[^>]+href=[\"'](https?:)?//([^\"']+)[\"']", "link"),
    (r"<(?:img|video|audio|source|iframe)[^>]+src=[\"'](https?:)?//([^\"']+)[\"']", "media"),
    (r"@import\s+(?:url\()?[\"']?(https?:)?//([^\"')\s]+)", "css-import"),
    (r"url\(\s*[\"']?(https?:)?//([^\"')\s]+)", "css-url"),
    (r"\bfrom\s+[\"'](https?:)//([^\"']+)[\"']", "es-import"),
    (r"\bimport\(\s*[\"'](https?:)//([^\"']+)[\"']", "dynamic-import"),
    (r"\b(?:fetch|importScripts|WebSocket|EventSource)\(\s*[\"'`](https?:|wss?:)//([^\"'`]+)[\"'`]", "network-call"),
]


def scan_static(release):
    """Find URLs the work would load from other hosts. Heuristic; the render test is authoritative."""
    found = {}
    for p in sorted(release.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in (".html", ".htm", ".js", ".mjs", ".css", ".svg"):
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for pattern, kind in LOAD_PATTERNS:
            for m in re.finditer(pattern, text, flags=re.I):
                tag = m.group(0)
                if kind == "link" and re.search(r"rel=[\"'](canonical|alternate|me|author)[\"']", tag, flags=re.I):
                    continue
                url = (m.group(1) or "https:") + "//" + m.group(2)
                if "w3.org" in url:
                    continue
                found.setdefault(url, {"kind": kind, "file": p.relative_to(release).as_posix()})
    return [{"url": u, **v} for u, v in sorted(found.items())]


# -------------------------------------------------------------------- render

@contextlib.contextmanager
def serve(directory):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(directory)))
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{httpd.server_address[1]}/"
    finally:
        httpd.shutdown()
        httpd.server_close()


def launch(p):
    exe = os.environ.get("CONSERVATOR_BROWSER")
    if not exe:
        for cand in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
            if Path(cand).exists():
                exe = cand
                break
    kwargs = {"headless": True, "args": CHROME_ARGS}
    if exe:
        kwargs["executable_path"] = exe
    return p.chromium.launch(**kwargs)


WEBGL_PROBE = """() => {
  try {
    const c = document.createElement('canvas');
    const gl = c.getContext('webgl2') || c.getContext('webgl');
    if (!gl) return 'no WebGL';
    const ext = gl.getExtension('WEBGL_debug_renderer_info');
    return ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
  } catch (e) { return 'probe failed: ' + e; }
}"""


def frame_names(proc):
    return [f"frame-{n:05d}.png" for n in proc["capture_frames"]]


def plan_frames(release, proc):
    """Time a few frames, then choose three capture points that fit the time budget.

    Software rendering can cost seconds per frame for shader-heavy work, so the
    capture points are chosen once at intake and then fixed in procedure.json.
    """
    import time
    from playwright.sync_api import sync_playwright

    cfg = {"seed": proc["seed"], "epoch": proc["epoch_ms"], "fps": proc["fps"]}
    w, h = proc["viewport"]
    with serve(release) as base, sync_playwright() as p:
        browser = launch(p)
        ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1, service_workers="block")
        ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith((base, "data:", "blob:", "about:")) else r.abort())
        page = ctx.new_page()
        page.add_init_script(f"window.__CONSERVATOR__ = {json.dumps(cfg)};\n" + HARNESS.read_text(encoding="utf-8"))
        cost = 1.0
        try:
            page.goto(base + proc["entry"] + ("?" + urlencode(proc["url_params"]) if proc.get("url_params") else ""),
                      wait_until="load", timeout=90000)
            page.wait_for_timeout(proc["settle_ms"])
            page.evaluate("n => window.__conservatorStep(n)", 2)
            page.screenshot(type="png")
            t0 = time.time()
            page.evaluate("n => window.__conservatorStep(n)", 4)
            page.screenshot(type="png")
            cost = max((time.time() - t0) / 4, 0.005)
        except Exception:
            pass
        browser.close()
    n = int(max(6, min(240, proc["budget_s"] / cost)))
    return sorted({max(2, n // 6), n // 2, n}), round(cost, 3)


def render(release, proc, out_dir, inject=None):
    """Run the work offline under the replay harness and capture frames."""
    from playwright.sync_api import sync_playwright

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    res = {"frames": [], "console_errors": [], "page_errors": [], "blocked_requests": []}
    cfg = {"seed": proc["seed"], "epoch": proc["epoch_ms"], "fps": proc["fps"]}
    w, h = proc["viewport"]
    with serve(release) as base, sync_playwright() as p:
        browser = launch(p)
        ctx = browser.new_context(
            viewport={"width": w, "height": h}, device_scale_factor=1,
            service_workers="block", locale="en-GB", timezone_id="UTC",
        )

        def gate(route):
            url = route.request.url
            if url.startswith(base) or url.startswith(("data:", "blob:", "about:")):
                route.continue_()
            else:
                if url not in res["blocked_requests"]:
                    res["blocked_requests"].append(url)
                route.abort()

        ctx.route("**/*", gate)
        page = ctx.new_page()
        page.add_init_script(f"window.__CONSERVATOR__ = {json.dumps(cfg)};\n" + HARNESS.read_text(encoding="utf-8"))
        if inject:
            page.add_init_script(Path(inject).read_text(encoding="utf-8"))
        page.on("console", lambda m: res["console_errors"].append(m.text[:400]) if m.type == "error" else None)
        page.on("pageerror", lambda e: res["page_errors"].append(str(e)[:400]))
        url = base + proc["entry"]
        if proc.get("url_params"):
            url += "?" + urlencode(proc["url_params"])
        try:
            page.goto(url, wait_until="load", timeout=90000)
            page.wait_for_timeout(proc["settle_ms"])
            done = 0
            for target, name in zip(proc["capture_frames"], frame_names(proc)):
                frames = target - done
                while frames > 0:
                    n = min(5, frames)
                    page.evaluate("n => window.__conservatorStep(n)", n)
                    frames -= n
                page.wait_for_timeout(120)
                page.screenshot(path=str(out_dir / name), type="png")
                res["frames"].append(name)
                done = target
            res["webgl_renderer"] = page.evaluate(WEBGL_PROBE)
        except Exception as e:  # the work failing to run is a finding, not a crash
            res["page_errors"].append(f"render aborted: {str(e)[:300]}")
        res["browser"] = f"{browser.browser_type.name} {browser.version}"
        browser.close()
    res["blocked_requests"].sort()
    return res


# ------------------------------------------------------------------- compare

def load_rgb(path):
    import numpy as np
    from PIL import Image
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.float64)


def block_ssim(a, b, k=8):
    import numpy as np
    wts = np.array([0.299, 0.587, 0.114])
    la, lb = a @ wts, b @ wts
    hh, ww = (la.shape[0] // k) * k, (la.shape[1] // k) * k
    la = la[:hh, :ww].reshape(hh // k, k, ww // k, k).swapaxes(1, 2).reshape(-1, k * k)
    lb = lb[:hh, :ww].reshape(hh // k, k, ww // k, k).swapaxes(1, 2).reshape(-1, k * k)
    ma, mb = la.mean(1), lb.mean(1)
    va, vb = la.var(1), lb.var(1)
    cov = ((la - ma[:, None]) * (lb - mb[:, None])).mean(1)
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    ssim = ((2 * ma * mb + c1) * (2 * cov + c2)) / ((ma ** 2 + mb ** 2 + c1) * (va + vb + c2))
    return float(ssim.mean())


def compare(ref_path, new_path, diff_path=None):
    import numpy as np
    from PIL import Image
    a, b = load_rgb(ref_path), load_rgb(new_path)
    if a.shape != b.shape:
        return {"ssim": 0.0, "changed_fraction": 1.0, "note": f"size differs: {a.shape} vs {b.shape}"}
    changed = (np.abs(a - b).max(axis=2) > 8)
    out = {"ssim": round(block_ssim(a, b), 5), "changed_fraction": round(float(changed.mean()), 5)}
    if diff_path is not None and changed.any():
        vis = (a * 0.35).astype(np.uint8)
        vis[changed] = [255, 40, 40]
        Image.fromarray(vis).save(diff_path)
    return out


def is_blank(path):
    return float(load_rgb(path).std()) < 2.0


def passes(metrics, proc):
    m = proc["metric"]
    return metrics["ssim"] >= m["ssim_min"] and metrics["changed_fraction"] <= m["changed_fraction_max"]


def compare_set(ref_dir, new_dir, frames, proc, diff_dir=None):
    results, ok = {}, True
    for name in frames:
        ref, new = Path(ref_dir) / name, Path(new_dir) / name
        if not ref.is_file() or not new.is_file():
            results[name] = {"ssim": 0.0, "changed_fraction": 1.0, "note": "frame missing"}
            ok = False
            continue
        diff = (Path(diff_dir) / f"diff-{name}") if diff_dir else None
        results[name] = compare(ref, new, diff)
        ok = ok and passes(results[name], proc)
    return ok, results


# -------------------------------------------------------------------- intake

def environment_record(res):
    import playwright
    return {
        "recorded": now_iso(),
        "browser": res.get("browser"),
        "webgl_renderer": res.get("webgl_renderer"),
        "os": f"{platform.system()} {platform.release()} {platform.machine()}",
        "python": platform.python_version(),
        "playwright": getattr(playwright, "__version__", "unknown"),
        "conservator": VERSION,
        "browser_flags": CHROME_ARGS,
    }


def dormancy_readme(work_id, title, proc, release):
    files = sorted(p for p in release.rglob("*") if p.is_file())
    kinds = {}
    for p in files:
        kinds[p.suffix.lower() or "(none)"] = kinds.get(p.suffix.lower() or "(none)", 0) + 1
    inv = "\n".join(f"  {p.stat().st_size:>10}  {p.relative_to(release).as_posix()}" for p in files[:200])
    return f"""START HERE. This file assumes no network and no special software.

WHAT THIS IS
  A digital artwork: "{title}" (identifier {work_id}).
  It is a web page that draws itself when opened in a web browser.
  This folder is a preservation package made by a tool called conservator {VERSION}.

HOW TO RUN IT
  1. Find a web browser from about the date in ../environment/environment.json,
     or any later browser that still supports the same web standards.
  2. Serve the folder ../release/ from a local web server. Any will do.
     With Python:  python3 -m http.server --directory release 8000
  3. Open  http://localhost:8000/{proc['entry']}
  Nothing in ../release/ should need the internet. If the package was sealed
  with outside dependencies, they are listed in the first ledger entry.

HOW TO TELL IF IT IS RUNNING CORRECTLY
  ../captures/ holds reference pictures taken when the package was made.
  They were taken with random seed {proc['seed']}, a window of {proc['viewport'][0]} x {proc['viewport'][1]} pixels,
  after {', '.join(str(n) for n in proc['capture_frames'])} animation frames, with the work's own clock advancing
  1/{proc['fps']} of a second per frame (frame N is N/{proc['fps']} seconds of the work's time).
  ../tests/harness.js is the small script that fixes the seed and the clock.
  ../tests/procedure.json holds the same settings in machine-readable form.
  ../score/score.md says what the artist considers essential.

WHAT THE FILES ARE
  File types in release/: {', '.join(f'{k} x{v}' for k, v in sorted(kinds.items()))}
  .html .js .css are plain text (UTF-8). Read algorithm.md beside this file
  for an account of what the code does.

FILE LIST (bytes, path under release/)
{inv}
"""


def cmd_intake(a):
    src = Path(a.source).resolve()
    work = Path(a.store) / a.id
    if is_sealed(work):
        die(f"'{a.id}' is already sealed; genesis packages never change. Use version-new for changes.")
    data = work / "genesis" / "data"
    release = data / "release"
    if release.exists():
        shutil.rmtree(data)
    release.mkdir(parents=True)

    if src.is_dir():
        shutil.copytree(src, release, dirs_exist_ok=True, symlinks=False,
                        ignore=shutil.ignore_patterns(".git", ".DS_Store", "node_modules"))
        entry = a.entry or "index.html"
    elif src.is_file():
        shutil.copy2(src, release / src.name)
        for extra in a.include or []:
            e = (src.parent / extra).resolve()
            if not e.is_file() or src.parent not in e.parents:
                die(f"--include {extra}: not a file beside the source")
            dest = release / e.relative_to(src.parent)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(e, dest)
        entry = a.entry or src.name
    else:
        die(f"source not found: {src}")
    if not (release / entry).is_file():
        die(f"entry page {entry} not found in the source")

    proc = json.loads(json.dumps(DEFAULT_PROCEDURE))
    proc["entry"] = entry
    if a.viewport:
        proc["viewport"] = [int(x) for x in a.viewport.lower().split("x")]
    if a.frames:
        proc["capture_frames"] = sorted(int(x) for x in a.frames.split(","))
    if a.fps:
        proc["fps"] = a.fps
    if a.budget:
        proc["budget_s"] = a.budget
    if a.settle_ms is not None:
        proc["settle_ms"] = a.settle_ms
    if a.seed is not None:
        proc["seed"] = a.seed
    for kv in a.param or []:
        k, _, v = kv.partition("=")
        proc["url_params"][k] = v

    title = a.title or a.id
    for name, dest in (("score.md", "score/score.md"), ("display.md", "score/display.md"),
                       ("algorithm.md", "dormancy/algorithm.md"), ("rights.md", "rights/rights.md"),
                       ("provenance.md", "provenance/provenance.md")):
        d = data / dest
        d.parent.mkdir(parents=True, exist_ok=True)
        d.write_text((TEMPLATES / name).read_text(encoding="utf-8").replace("{{title}}", title).replace("{{id}}", a.id),
                     encoding="utf-8")
    (data / "tests").mkdir(exist_ok=True)
    shutil.copy2(HARNESS, data / "tests" / "harness.js")

    externals = scan_static(release)
    if not proc["capture_frames"]:
        proc["capture_frames"], cost = plan_frames(release, proc)
        proc["measured_seconds_per_frame"] = cost
        print(f"[{a.id}] about {cost}s per frame on this machine; capturing at frames {proc['capture_frames']}")
    print(f"[{a.id}] rendering reference frames (run 1 of 2)...")
    res1 = render(release, proc, data / "captures")
    print(f"[{a.id}] rendering again to measure repeatability (run 2 of 2)...")
    with tempfile.TemporaryDirectory() as tmp:
        res2 = render(release, proc, tmp)
        same, cal = compare_set(data / "captures", tmp, res1["frames"], proc)
    blank = [f for f in res1["frames"] if is_blank(data / "captures" / f)]
    proc["calibration"] = {
        "repeatable": bool(same and res1["frames"] and res1["frames"] == res2["frames"]),
        "run_to_run": cal,
        "note": "Two renders on the same machine compared with the metric above.",
    }
    write_json(data / "tests" / "procedure.json", proc)
    write_json(data / "environment" / "environment.json", environment_record(res1))
    (data / "dormancy" / "README.txt").write_text(dormancy_readme(a.id, title, proc, release), encoding="utf-8")

    report = {
        "id": a.id, "title": title, "intake": now_iso(), "source": str(src),
        "files": len(bag_files(work / "genesis")),
        "static_external_urls": externals,
        "blocked_requests_at_render": res1["blocked_requests"],
        "console_errors": res1["console_errors"][:10], "page_errors": res1["page_errors"][:10],
        "frames": res1["frames"], "blank_frames": blank,
        "repeatable": proc["calibration"]["repeatable"], "run_to_run": cal,
        "webgl_renderer": res1.get("webgl_renderer"), "browser": res1.get("browser"),
    }
    write_json(work / "intake-report.json", report)
    ext = sorted({e["url"] for e in externals} | set(res1["blocked_requests"]))
    print(f"[{a.id}] intake done: {report['files']} files, {len(res1['frames'])} frames, "
          f"repeatable={report['repeatable']}, outside dependencies={len(ext)}, blank frames={len(blank)}")
    for u in ext[:12]:
        print(f"    outside: {u[:110]}")
    for e in (res1["page_errors"] + res1["console_errors"])[:5]:
        print(f"    error: {e[:140]}")
    return 0


def todo_files(data):
    out = []
    for rel in ("score/score.md", "score/display.md", "dormancy/algorithm.md", "rights/rights.md",
                "provenance/provenance.md"):
        p = data / rel
        if not p.is_file() or "TODO" in p.read_text(encoding="utf-8"):
            out.append(rel)
    return out


def cmd_seal(a):
    work = work_dir(a.store, a.id)
    if is_sealed(work):
        die(f"'{a.id}' is already sealed")
    report = read_json(work / "intake-report.json") or die("run intake first")
    ext = sorted({e["url"] for e in report["static_external_urls"]} | set(report["blocked_requests_at_render"]))
    if ext and not a.accept_external:
        die(f"{len(ext)} outside dependencies found. Bundle them into the work, or seal with "
            f"--accept-external to record them as a known weakness.")
    if report["blank_frames"] and not a.accept_blank:
        die(f"reference frames are blank: {report['blank_frames']}. Fix the capture settings, or use --accept-blank.")
    digest, n, octets = write_bag(work / "genesis", a.id)
    todo = todo_files(work / "genesis" / "data")
    ledger_append(work, "sealed", {
        "title": report["title"], "files": n, "bytes": octets,
        "outside_dependencies": ext, "repeatable": report["repeatable"],
        "blank_frames": report["blank_frames"], "unfinished_documents": todo,
        "environment": read_json(work / "genesis" / "data" / "environment" / "environment.json"),
    })
    print(f"[{a.id}] sealed. genesis hash {digest}")
    print(f"    {n} files, {octets} bytes. Unfinished documents: {', '.join(todo) or 'none'}")
    return 0


# --------------------------------------------------------------------- check

def current_release(work):
    """Return (label, root) of the version a viewer should see: last approved version, else genesis."""
    es = ledger_entries(work)
    if any(e["type"] == "parties-declared" for e in es):
        # once roles are declared, only an approval signed by an entitled key counts
        v = verify_record(build_record(work))["state"]["current_version"]
        return (v, work / "versions" / v) if v != "genesis" else ("genesis", work / "genesis")
    approved = [e for e in es if e["type"] == "version-approved"]
    if approved:
        v = approved[-1]["data"]["version"]
        return v, work / "versions" / v
    return "genesis", work / "genesis"


def run_check(work, wid, inject=None, root=None, label="genesis", log=True, kind="check"):
    root = root or work / "genesis"
    data = work / "genesis" / "data"
    proc = read_json(data / "tests" / "procedure.json")
    fix_ok, problems = verify_bag(root)
    stamp = now_iso().replace(":", "").replace("-", "")
    inc = work / "ledger" / "incidents" / stamp
    with tempfile.TemporaryDirectory() as tmp:
        res = render(root / "data" / "release", proc, tmp, inject=inject)
        inc.mkdir(parents=True, exist_ok=True)
        ren_ok, metrics = compare_set(data / "captures", tmp, frame_names(proc), proc, diff_dir=inc)
        accepted = set()
        sealed = [e for e in ledger_entries(work) if e["type"] == "sealed"]
        if sealed:
            accepted = set(sealed[0]["data"].get("outside_dependencies", []))
        new_blocked = [u for u in res["blocked_requests"] if u not in accepted]
        ok = fix_ok and ren_ok and not new_blocked
        if not ok:
            for f in res["frames"]:
                shutil.copy2(Path(tmp) / f, inc / f"actual-{f}")
    result = {
        "target": label, "fixity": "pass" if fix_ok else "fail", "fixity_problems": problems[:50],
        "render": "pass" if ren_ok else "fail", "metrics": metrics,
        "new_outside_requests": new_blocked, "page_errors": res["page_errors"][:10],
        "console_errors": res["console_errors"][:10], "browser": res.get("browser"),
        "webgl_renderer": res.get("webgl_renderer"), "result": "pass" if ok else "fail",
    }
    if inject:
        result["fire_drill"] = Path(inject).name
        kind = "fire-drill"
    if ok:
        shutil.rmtree(inc, ignore_errors=True)
    else:
        result["incident"] = inc.relative_to(work).as_posix()
        write_incident(inc, wid, result, proc)
    if log:
        ledger_append(work, kind, result)
    return ok, result


def classify(result):
    """Suggest where on the strategy ladder a failure belongs. Advice for the agent, not a decision."""
    if result["fixity"] == "fail":
        return ("bits damaged", "Tier 1. Restore the damaged files from another storage route, then re-run check. "
                "Do not edit the genesis package by hand.")
    if result["new_outside_requests"]:
        return ("new outside dependency", "The work tried to reach a host that was not recorded at sealing. "
                "Find what changed. Bundling the resource is an alteration: Tier 3.")
    if any("render aborted" in e for e in result["page_errors"]) or not result["metrics"]:
        return ("does not run", "Rung 2 first: try the pinned browser recorded in environment.json (Tier 2). "
                "Only if that fails, propose a migration (Tier 3).")
    if result["page_errors"] or result["console_errors"]:
        return ("runs with errors, output differs", "Likely runtime drift: a browser feature changed or was removed. "
                "Rung 2: pin the recorded browser (Tier 2). Rung 4: minimal patch as a new version (Tier 3).")
    return ("output differs, no errors", "Could be graphics-stack variation. Compare the diff images with the score's "
            "tolerance. If within the artist's tolerance, propose a threshold change (Tier 2). Otherwise treat as drift.")


def write_incident(inc, wid, result, proc):
    kind, advice = classify(result)
    lines = [f"# Incident: {wid}", "", f"- When: {now_iso()}", f"- Target: {result['target']}",
             f"- Kind: {kind}", f"- Fixity: {result['fixity']}", f"- Render: {result['render']}",
             f"- Browser: {result.get('browser')}", f"- Graphics: {result.get('webgl_renderer')}", ""]
    if result.get("fire_drill"):
        lines += [f"**This was a fire drill** ({result['fire_drill']}). The failure was injected on purpose.", ""]
    lines += ["## Suggested handling", "", advice, "", "## Frame comparison", "",
              f"Pass needs SSIM >= {proc['metric']['ssim_min']} and changed fraction <= {proc['metric']['changed_fraction_max']}.", "",
              "| Frame | SSIM | Changed fraction |", "| --- | --- | --- |"]
    for name, m in result["metrics"].items():
        lines.append(f"| {name} | {m['ssim']} | {m['changed_fraction']} {m.get('note', '')} |")
    for title, key in (("Fixity problems", "fixity_problems"), ("New outside requests", "new_outside_requests"),
                       ("Page errors", "page_errors"), ("Console errors", "console_errors")):
        if result[key]:
            lines += ["", f"## {title}", ""] + [f"- `{x}`" for x in result[key]]
    lines += ["", "Files here: `actual-*.png` are what rendered; `diff-*.png` mark changed pixels in red."]
    (inc / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_json(inc / "report.json", result)


def cmd_check(a):
    ids = all_ids(a.store) if a.all else [a.id]
    if not ids or ids == [None]:
        die("give a work id or --all")
    failed = 0
    for wid in ids:
        work = work_dir(a.store, wid)
        if not is_sealed(work):
            print(f"[{wid}] skipped: not sealed")
            continue
        label, root = current_release(work)
        ok, r = run_check(work, wid, inject=a.inject, root=root, label=label)
        worst = min((m["ssim"] for m in r["metrics"].values()), default=0)
        print(f"[{wid}] {'PASS' if ok else 'FAIL'}  fixity={r['fixity']} render={r['render']} "
              f"lowest SSIM={worst}  target={label}" + (f"  incident={r['incident']}" if not ok else ""))
        failed += 0 if ok else 1
    return 1 if failed else 0


def cmd_drill(a):
    """Restore drill: rebuild from a copy of the genesis package alone and check it."""
    work = work_dir(a.store, a.id)
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "restored"
        shutil.copytree(work / "genesis", copy)
        fix_ok, problems = verify_bag(copy)
        proc = read_json(copy / "data" / "tests" / "procedure.json")
        res = render(copy / "data" / "release", proc, Path(tmp) / "frames")
        ren_ok, metrics = compare_set(copy / "data" / "captures", Path(tmp) / "frames", frame_names(proc), proc)
    ok = fix_ok and ren_ok
    ledger_append(work, "restore-drill", {"route": a.route, "fixity": "pass" if fix_ok else "fail",
                                          "render": "pass" if ren_ok else "fail", "metrics": metrics,
                                          "fixity_problems": problems[:20], "result": "pass" if ok else "fail"})
    print(f"[{a.id}] restore drill from '{a.route}': {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


# ------------------------------------------------------------------ versions

def cmd_version_new(a):
    work = work_dir(a.store, a.id)
    n = len([p for p in (work / "versions").glob("v*")]) + 1 if (work / "versions").is_dir() else 1
    v = work / "versions" / f"v{n:03d}"
    _, parent = current_release(work)
    shutil.copytree(parent / "data" / "release", v / "data" / "release")
    (v / "data" / "CHANGES.md").write_text(
        f"# Changes in v{n:03d} of {a.id}\n\nTODO: what was changed, why, and which rung of the strategy ladder this is.\n",
        encoding="utf-8")
    print(f"[{a.id}] working copy at {v}/data/release  (edit there; the genesis package stays untouched)")
    return 0


def version_dir(work, v):
    d = work / "versions" / v
    if not d.is_dir():
        die(f"no version {v}")
    return d


def cmd_version_test(a):
    work = work_dir(a.store, a.id)
    v = version_dir(work, a.version)
    proc = read_json(work / "genesis" / "data" / "tests" / "procedure.json")
    out = v / "test-frames"
    shutil.rmtree(out, ignore_errors=True)
    res = render(v / "data" / "release", proc, out, inject=a.inject)
    ok, metrics = compare_set(work / "genesis" / "data" / "captures", out, frame_names(proc), proc, diff_dir=out)
    write_json(v / "test-result.json", {"result": "pass" if ok else "fail", "metrics": metrics,
                                        "page_errors": res["page_errors"], "blocked_requests": res["blocked_requests"],
                                        "browser": res.get("browser"), "inject": a.inject and Path(a.inject).name})
    print(f"[{a.id}] {a.version} against genesis captures: {'PASS' if ok else 'FAIL'}  "
          + "  ".join(f"{k[6:11]} ssim={m['ssim']}" for k, m in metrics.items()))
    return 0 if ok else 1


def cmd_version_seal(a):
    work = work_dir(a.store, a.id)
    v = version_dir(work, a.version)
    if (v / "manifest-sha256.txt").exists():
        die("version already sealed")
    changes = (v / "data" / "CHANGES.md").read_text(encoding="utf-8")
    if "TODO" in changes:
        die("write CHANGES.md before sealing a version")
    test = read_json(v / "test-result.json") or die("run version-test first")
    shutil.rmtree(v / "test-frames", ignore_errors=True)
    digest, n, octets = write_bag(v, f"{a.id}/{a.version}")
    ledger_append(work, "version-proposed", {"version": a.version, "hash": digest, "tier": a.tier,
                                             "files": n, "bytes": octets, "test": test, "changes": changes[:2000],
                                             "status": "awaiting approval"})
    need = "a human conservator" if a.tier == 2 else "a trustees' vote, with the artist or estate consulted"
    print(f"[{a.id}] {a.version} sealed as a Tier {a.tier} proposal ({digest[:16]}...). It needs {need}.")
    return 0


def cmd_version_approve(a):
    work = work_dir(a.store, a.id)
    v = version_dir(work, a.version)
    proposed = [e for e in ledger_entries(work) if e["type"] == "version-proposed" and e["data"]["version"] == a.version]
    if not proposed:
        die("that version has not been sealed as a proposal")
    ok, problems = verify_bag(v)
    if not ok or sha256_file(v / "manifest-sha256.txt") != proposed[-1]["data"]["hash"]:
        die(f"version changed since it was proposed: {problems[:3]}")
    ledger_append(work, "version-approved", {"version": a.version, "hash": proposed[-1]["data"]["hash"],
                                             "approved_by": a.by, "role": a.role, "note": a.note or ""})
    print(f"[{a.id}] {a.version} approved by {a.by} ({a.role}). It is now the current version; genesis is unchanged.")
    return 0


# ----------------------------------------------------------------- documents

DOC_KINDS = {"score": "score/score.md", "display": "score/display.md", "algorithm": "dormancy/algorithm.md",
             "rights": "rights/rights.md", "provenance": "provenance/provenance.md"}


def cmd_document_add(a):
    """Add or replace a document after sealing. The genesis package is not touched:
    the file goes in addenda/ and its hash goes in the ledger."""
    work = work_dir(a.store, a.id)
    if not is_sealed(work):
        die("before sealing, edit the files in genesis/data directly")
    src = Path(a.file)
    text = src.read_text(encoding="utf-8")
    if "TODO" in text:
        die("the document still contains TODO markers")
    n = len([e for e in ledger_entries(work) if e["type"] == "document-added"]) + 1
    dest = work / "addenda" / f"{n:03d}-{a.kind}{src.suffix or '.md'}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    ledger_append(work, "document-added", {"kind": a.kind, "replaces": DOC_KINDS[a.kind],
                                           "file": dest.relative_to(work).as_posix(),
                                           "sha256": sha256_file(dest), "by": a.by})
    print(f"[{a.id}] {a.kind} recorded as {dest.relative_to(work)} (by {a.by})")
    return 0


# ---------------------------------------------------------- routes and export

def cmd_route(a):
    work = work_dir(a.store, a.id)
    if not is_sealed(work):
        die("seal the work before recording storage routes")
    ledger_append(work, "route-recorded", {"route": a.kind, "location": a.location, "recorded_by": a.by})
    print(f"[{a.id}] recorded {a.kind} route: {a.location}")
    return 0


def cmd_export(a):
    """Write a zip of the genesis package, versions and a ledger snapshot for an offline copy."""
    work = work_dir(a.store, a.id)
    out = Path(a.out or f"{a.id}-{now_iso()[:10]}.zip").resolve()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for sub in ("genesis", "versions", "addenda", "ledger"):
            base = work / sub
            if not base.is_dir():
                continue
            for p in sorted(base.rglob("*")):
                if p.is_file() and "test-frames" not in p.parts:
                    z.write(p, f"{a.id}/{p.relative_to(work).as_posix()}")
    print(f"[{a.id}] wrote {out} ({out.stat().st_size} bytes, sha256 {sha256_file(out)})")
    return 0


# -------------------------------------------------------------------- anchor

def cmd_anchor(a):
    """Write the persistence manifest a token's metadata carries (Persistent Artwork Token, draft 0.1),
    with the values to pass to the token contract."""
    work = work_dir(a.store, a.id)
    if not is_sealed(work):
        die("seal the work first")
    data = work / "genesis" / "data"
    es = ledger_entries(work)
    sealed = [e for e in es if e["type"] == "sealed"][0]["data"]
    proc = read_json(data / "tests" / "procedure.json")
    label, root = current_release(work)
    checks = [e for e in es if e["type"] == "check"]
    ev = evidence(work)
    docs = {}
    for kind, rel in DOC_KINDS.items():
        added = [e for e in es if e["type"] == "document-added" and e["data"]["kind"] == kind]
        if added:
            docs[kind] = {"path": added[-1]["data"]["file"], "sha256": added[-1]["data"]["sha256"], "finished": True}
        else:
            docs[kind] = {"path": "genesis/data/" + rel, "sha256": sha256_file(data / rel),
                          "finished": rel not in sealed["unfinished_documents"]}
    ext = sealed["outside_dependencies"]
    manifest = {
        "name": sealed["title"],
        "persistence": {
            "standard": "PAT-0.1",
            "genesis": {"algorithm": "sha2-256", "digest": "0x" + genesis_hash(work), "packaging": "BagIt 1.0",
                        "files": sealed["files"], "bytes": sealed["bytes"]},
            "current_version": {"id": 0 if label == "genesis" else int(label[1:]),
                                "digest": "0x" + sha256_file(root / "manifest-sha256.txt")},
            "entry": "genesis/data/release/" + proc["entry"],
            "work_class": "C" if ext else "B",
            "outside_dependencies": ext,
            "routes": [{"kind": e["data"]["route"], "uri": e["data"]["location"]} for e in es if e["type"] == "route-recorded"],
            "documents": docs,
            "test": {"procedure": "genesis/data/tests/procedure.json",
                     "sha256": sha256_file(data / "tests" / "procedure.json"),
                     "harness": "genesis/data/tests/harness.js", "metric": proc["metric"]},
            "environment": sealed.get("environment"),
            "ledger": {"entries": len(es), "head": "0x" + es[-1]["hash"]},
            "grade_evidence": {"grade": ev["grade"], "missing": ev["missing"]},
        },
        "onchain": {
            "mint": {"genesisDigest": "0x" + genesis_hash(work)},
            "recordCheck": checks and {"passed": checks[-1]["data"]["result"] == "pass",
                                       "reportDigest": "0x" + checks[-1]["hash"], "ledger_seq": checks[-1]["seq"]},
        },
    }
    out = Path(a.out) if a.out else work / "ledger" / "anchor.json"
    write_json(out, manifest)
    print(f"[{a.id}] wrote {out}")
    print(f"    genesisDigest  0x{genesis_hash(work)}")
    if checks:
        print(f"    last check     passed={manifest['onchain']['recordCheck']['passed']} reportDigest={manifest['onchain']['recordCheck']['reportDigest']}")
    return 0


# ------------------------------------------------------ signed record (0.3)

RECORD_FORMAT = "artwork-persistence-record/0.1"
STEP_IN_DAYS, DORMANCY_DAYS, MAX_GRADE_DAYS = 180, 1095, 366


def cmd_keygen(a):
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    key = Ed25519PrivateKey.generate()
    priv = out / f"{a.name}.key"
    if priv.exists():
        die(f"{priv} already exists; keys are never overwritten")
    priv.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                       serialization.NoEncryption()))
    os.chmod(priv, 0o600)
    (out / f"{a.name}.pub").write_text(public_id(key) + "\n", encoding="utf-8")
    print(f"{a.name}: {public_id(key)}")
    print(f"    private key: {priv}  (keep it secret; it is not encrypted)")
    return 0


def cmd_parties(a):
    """Declare which key holds which role. The first declaration is signed by the artist."""
    work = work_dir(a.store, a.id)
    data = {"artist": read_key_id(a.artist), "custodian": read_key_id(a.custodian),
            "successor": read_key_id(a.successor), "trustees": read_key_id(a.trustees),
            "verifiers": [read_key_id(v) for v in (a.verifier or [])]}
    roles = [data["custodian"], data["trustees"]] + ([data["successor"]] if data["successor"] else [])
    if len(set(roles)) != len(roles):
        die("custodian, successor and trustees must be different keys")
    if data["custodian"] in data["verifiers"] or data["trustees"] in data["verifiers"]:
        die("a verifier must not be the custodian or the trustees")
    if a.licence:
        data["licence"] = {"sha256": sha256_file(a.licence), "file": Path(a.licence).name}
    ledger_append(work, "parties-declared", data)
    print(f"[{a.id}] parties declared" + ("" if a.licence else " (no licence: the work counts as salvaged)"))
    return 0


def link_statement(work, asset_id):
    return f"I link the artwork with genesis digest sha2-256:{genesis_hash(work)} to the token {asset_id}."


def cmd_link_token(a):
    """Point the record at a standard NFT (CAIP-19 asset id), or state that there is none."""
    work = work_dir(a.store, a.id)
    if a.none:
        ledger_append(work, "token-linked", {"asset_id": None, "note": a.none})
        print(f"[{a.id}] recorded: no token ({a.none})")
        return 0
    if not re.match(r"^[-a-z0-9]{3,8}:[-_a-zA-Z0-9]{1,32}/[-a-z0-9]{3,8}:[-.%a-zA-Z0-9]{1,128}(/[-.%a-zA-Z0-9]{1,78})?$", a.asset or ""):
        die("give --asset as a CAIP-19 id, e.g. eip155:1/erc721:0xCONTRACT/TOKENID, or use --none REASON")
    statement = link_statement(work, a.asset)
    wallet = None
    if a.wallet_signature:
        wallet = {"address": a.wallet_address, "signature": a.wallet_signature, "scheme": "eip191", "statement": statement}
    ledger_append(work, "token-linked", {"asset_id": a.asset, "wallet_proof": wallet})
    print(f"[{a.id}] linked to {a.asset}")
    if not wallet:
        print("    To prove the link from the token's side, sign this exact text with the wallet that minted it,")
        print("    then run link-token again with --wallet-address and --wallet-signature:")
        print(f"    {statement}")
    return 0


def cmd_attest(a):
    """Write a signed grade with an expiry date. The grade is whatever the ledger supports."""
    work = work_dir(a.store, a.id)
    if not SIGNER["key"]:
        die("a grade must be signed: pass --key")
    if not 1 <= a.valid_days <= MAX_GRADE_DAYS:
        die(f"--valid-days must be between 1 and {MAX_GRADE_DAYS}")
    ev = evidence(work)
    grade = ev["grade"]
    if a.p4:
        drills = [e for e in ledger_entries(work) if e["type"] == "restore-drill" and e["data"]["result"] == "pass"]
        if grade != "P3" or not drills:
            die("P4 needs P3 evidence and a passed restore drill first")
        grade = "P4"
    until = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=a.valid_days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    ledger_append(work, "grade-attested", {"grade": grade, "valid_until": until, "missing_for_next": ev["missing"]})
    print(f"[{a.id}] attested {grade}, valid until {until}")
    return 0


def cmd_anchored(a):
    """Record that the ledger's current head hash was published somewhere outside this store."""
    work = work_dir(a.store, a.id)
    es = ledger_entries(work)
    if not es:
        die("nothing to anchor")
    ledger_append(work, "anchored", {"head": es[-1]["hash"], "through_seq": es[-1]["seq"], "where": a.where,
                                     "reference": a.ref, "note": a.note or ""})
    print(f"[{a.id}] recorded anchor of head {es[-1]['hash'][:16]}... at {a.where} ({a.ref})")
    return 0


def build_record(work):
    es = ledger_entries(work)
    sealed = [e for e in es if e["type"] == "sealed"]
    if not sealed:
        die("seal the work first")
    links = [e for e in es if e["type"] == "token-linked"]
    return {
        "format": RECORD_FORMAT,
        "title": sealed[0]["data"]["title"],
        "genesis": {"algorithm": "sha2-256", "digest": genesis_hash(work), "packaging": "BagIt 1.0"},
        "token": links[-1]["data"]["asset_id"] if links else None,
        "entries": es,
        "head": es[-1]["hash"],
    }


def cmd_record(a):
    """Export the portable persistence record: the whole signed ledger in one file."""
    work = work_dir(a.store, a.id)
    rec = build_record(work)
    out = Path(a.out) if a.out else work / f"{a.id}.record.json"
    write_json(out, rec)
    print(f"[{a.id}] wrote {out}: {len(rec['entries'])} entries, head {rec['head']}")
    print(f"    record file sha256 {sha256_file(out)}  (anchor the head, not the file hash)")
    return 0


def parse_ts(ts):
    return dt.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def verify_record(rec, bag=None, at=None, expect_head=None):
    """Check a record with nothing but the record itself. Returns a report dict.

    A broken chain, a bad signature or a wrong genesis digest makes the record invalid.
    An entry signed by a key with no right to make it is rejected and ignored, and the
    record stays valid: one rogue entry must not be able to destroy a work's history.
    """
    at = at or dt.datetime.now(dt.timezone.utc)
    fails, warns, notes, rejected = [], [], [], []
    es = rec.get("entries", [])
    if rec.get("format") != RECORD_FORMAT:
        warns.append(f"unknown format {rec.get('format')!r}")
    if not es:
        return {"ok": False, "fails": ["no entries"], "rejected": [], "warns": warns, "notes": notes}

    # 1. hash chain, head, signatures, one genesis throughout
    prev, signed = "0" * 64, 0
    for i, e in enumerate(es, 1):
        if e.get("seq") != i or e.get("prev") != prev or entry_hash(e) != e.get("hash"):
            fails.append(f"entry {i}: hash chain broken")
            break
        ok = signature_ok(e)
        if ok is False:
            fails.append(f"entry {i}: signature does not verify")
        signed += 1 if ok else 0
        if e.get("genesis") != rec["genesis"]["digest"]:
            fails.append(f"entry {i}: refers to a different genesis digest")
        prev = e["hash"]
    if rec.get("head") != es[-1]["hash"]:
        fails.append("head does not match the last entry")
    if expect_head:
        want = expect_head.lower().removeprefix("0x")
        if want not in {e.get("hash") for e in es}:
            fails.append("the anchored head is not in this record: it is an older copy or a different history")
        else:
            notes.append("contains the anchored head: at least as recent as that anchor")
    if es[0]["type"] != "sealed":
        fails.append("first entry is not the sealing of a genesis package")
    notes.append(f"{len(es)} entries, {signed} signed")

    # 2. the package itself, if one was supplied
    if bag:
        bag = Path(bag)
        ok, problems = verify_bag(bag)
        if not ok:
            fails.append(f"package fails fixity: {problems[:3]}")
        elif sha256_file(bag / "manifest-sha256.txt") != rec["genesis"]["digest"]:
            fails.append("package manifest hash differs from the record's genesis digest")
        else:
            notes.append("package matches the genesis digest")

    # 3. roles: who was entitled to sign what
    parties, proposer, licence = None, {}, None
    grade, heartbeat, token, anchors, current = None, None, None, [], "genesis"
    key_of = lambda e: (e.get("signer") or {}).get("key") if signature_ok(e) else None
    for e in es:
        t, d, k, n = e["type"], e["data"], key_of(e), e["seq"]
        if t == "parties-declared":
            authority = d["artist"] if parties is None else parties["trustees"]
            if k != authority:
                rejected.append(f"entry {n}: parties declared without the {'artist' if parties is None else 'trustees'}'s signature")
                continue
            parties, licence = d, d.get("licence") or licence
            continue
        if parties is None:
            continue                      # entries before any declaration are unattributed
        stewards = {parties["custodian"], parties.get("successor")} - {None}
        if k is None and t != "sealed":
            warns.append(f"entry {n} ({t}): unsigned after parties were declared; ignored")
            continue
        if t == "check":
            if k in stewards:
                heartbeat = e["ts"]
            elif k not in parties.get("verifiers", []):
                rejected.append(f"entry {n}: check signed by a key with no role")
        elif t in ("route-recorded", "version-proposed", "restore-drill", "anchored", "fire-drill"):
            if k != parties["custodian"]:
                rejected.append(f"entry {n}: {t} not signed by the custodian")
            if t == "version-proposed":
                proposer[d["version"]] = (k, d["tier"])
            if t == "anchored":
                anchors.append(d)
        elif t == "version-approved":
            pk, tier = proposer.get(d["version"], (None, 3))
            allowed = {parties["trustees"]} | ({parties["artist"]} if tier == 2 else set())
            if k not in allowed:
                rejected.append(f"entry {n}: version approved by a key not entitled to approve tier {tier}")
            elif k == pk:
                rejected.append(f"entry {n}: version approved by its own proposer")
            else:
                current = d["version"]
        elif t == "grade-attested":
            need = parties["trustees"] if d["grade"] == "P4" else parties["custodian"]
            span = (parse_ts(d["valid_until"]) - parse_ts(e["ts"])).days
            if k != need:
                rejected.append(f"entry {n}: grade {d['grade']} attested by the wrong role")
            elif span > MAX_GRADE_DAYS:
                rejected.append(f"entry {n}: grade valid for {span} days, over the {MAX_GRADE_DAYS}-day limit")
            else:
                grade = d
        elif t == "token-linked":
            if k != parties["artist"]:
                rejected.append(f"entry {n}: token link not signed by the artist")
            else:
                token = d
    if parties is None:
        warns.append("no parties declared: nobody is accountable for this record yet")

    # 4. what is in force at the chosen time
    state = {"grade": "none", "current_version": current, "token": token and token.get("asset_id"),
             "salvaged": licence is None, "dormant": False}
    if heartbeat:
        silent = (at - parse_ts(heartbeat)).days
        state["days_since_heartbeat"] = silent
        state["dormant"] = silent > DORMANCY_DAYS
        if silent > STEP_IN_DAYS:
            warns.append(f"no steward check for {silent} days: the successor may step in")
    if grade:
        g = grade["grade"]
        lapsed = parse_ts(grade["valid_until"]) < at or state["dormant"]
        if lapsed and g in ("P3", "P4"):
            g = "P2"
        state["grade"] = g
        state["grade_valid_until"] = grade["valid_until"]
        if lapsed:
            warns.append(f"grade attestation lapsed; in force: {g}")
    if state["dormant"] and not state["salvaged"]:
        notes.append("dormant with a licence on record: open to public archives")
    if token and token.get("asset_id") and not token.get("wallet_proof"):
        warns.append("token link is signed by the artist's record key only; no wallet signature ties it to the minter")
    elif token and token.get("wallet_proof"):
        notes.append("wallet signature present for the token link; this tool does not verify wallet signatures")
    if anchors:
        notes.append(f"{len(anchors)} anchor(s) claimed; latest covers entries 1-{anchors[-1]['through_seq']} at "
                     f"{anchors[-1]['where']} ({anchors[-1]['reference']}). Check it at the source.")
    else:
        warns.append("no anchors: nothing outside the record fixes its history in time")
    return {"ok": not fails, "fails": fails, "rejected": rejected, "warns": warns, "notes": notes, "state": state}


def cmd_record_verify(a):
    rec = read_json(a.file) or die(f"cannot read {a.file}")
    at = parse_ts(a.at) if a.at else None
    rep = verify_record(rec, bag=a.bag, at=at, expect_head=a.anchored_head)
    if a.json:
        print(json.dumps(rep, indent=2))
        return 0 if rep["ok"] else 1
    print(f"{rec.get('title')}: {'VALID' if rep['ok'] else 'INVALID'}")
    for label, key in (("FAIL", "fails"), ("REJECTED", "rejected"), ("warn", "warns"), ("note", "notes")):
        for x in rep[key]:
            print(f"  {label}: {x}")
    if "state" in rep:
        st = rep["state"]
        print(f"  in force: grade {st['grade']}, version {st['current_version']}, token {st['token']}, "
              f"salvaged={st['salvaged']}, dormant={st['dormant']}")
    return 0 if rep["ok"] else 1


# -------------------------------------------------------------------- status

def evidence(work):
    es = ledger_entries(work)
    sealed = [e for e in es if e["type"] == "sealed"]
    checks = [e for e in es if e["type"] == "check"]
    drills = [e for e in es if e["type"] == "restore-drill" and e["data"]["result"] == "pass"]
    routes = {e["data"]["route"] for e in es if e["type"] == "route-recorded"}
    last = checks[-1] if checks else None
    age_days = None
    if last:
        age_days = (dt.datetime.now(dt.timezone.utc) - dt.datetime.strptime(last["ts"], "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=dt.timezone.utc)).days
    missing = []
    grade = "P0"
    if not sealed:
        return {"grade": "P0", "missing": ["not sealed"], "last_check": None, "routes": []}
    s = sealed[0]["data"]
    fix_ok = bool(last and last["data"]["fixity"] == "pass")
    if len(routes) >= 2 and fix_ok:
        grade = "P1"
    else:
        missing.append(f"P1 needs two recorded storage routes and a passing fixity check (routes: {len(routes)})")
    p2 = []
    if len(routes) < 3:
        p2.append("three routes")
    if s["outside_dependencies"]:
        p2.append(f"{len(s['outside_dependencies'])} outside dependencies bundled")
    added = {e["data"]["replaces"] for e in es if e["type"] == "document-added"}
    unfinished = [d for d in s["unfinished_documents"] if d not in added]
    if unfinished:
        p2.append("documents finished: " + ", ".join(unfinished))
    if not s["repeatable"]:
        p2.append("a repeatable render or a replay recording")
    if grade == "P1" and not p2:
        grade = "P2"
    elif p2:
        missing.append("P2 needs " + "; ".join(p2))
    if grade == "P2":
        if last and last["data"]["result"] == "pass" and age_days is not None and age_days <= 365:
            grade = "P3"
        else:
            missing.append("P3 needs a passing check within twelve months")
    if grade == "P3":
        missing.append("P4 cannot be granted by this tool: it needs trustees, a fund, independent verifiers"
                       + ("" if drills else " and a passed restore drill"))
    return {"grade": grade, "missing": missing, "routes": sorted(routes),
            "last_check": last and {"ts": last["ts"], "result": last["data"]["result"], "age_days": age_days}}


def cmd_status(a):
    rows = []
    for wid in all_ids(a.store):
        work = Path(a.store) / wid
        ev = evidence(work)
        chain_ok, _ = ledger_verify(work)
        label, _ = current_release(work) if is_sealed(work) else ("draft", None)
        rows.append({"id": wid, "grade": ev["grade"], "current": label, "ledger": "intact" if chain_ok else "BROKEN",
                     "last_check": ev["last_check"], "routes": ev["routes"], "missing": ev["missing"]})
    if a.json:
        print(json.dumps(rows, indent=2))
        return 0
    for r in rows:
        lc = r["last_check"]
        print(f"{r['id']:<28} {r['grade']}  current={r['current']:<8} ledger={r['ledger']:<7} "
              f"last check={(lc['result'] + ' ' + lc['ts'][:10]) if lc else 'never'}")
        for m in r["missing"]:
            print(f"    - {m}")
    return 0


def cmd_ledger_verify(a):
    bad = 0
    for wid in (all_ids(a.store) if a.all else [a.id]):
        ok, msg = ledger_verify(work_dir(a.store, wid))
        print(f"[{wid}] {'ok' if ok else 'BROKEN'}: {msg}")
        bad += 0 if ok else 1
    return 1 if bad else 0


# ----------------------------------------------------------------------- cli

def main(argv=None):
    ap = argparse.ArgumentParser(prog="conservator", description=__doc__.split("\n")[0])
    ap.add_argument("--store", default=os.environ.get("CONSERVATOR_STORE", "store"), help="directory holding the works")
    ap.add_argument("--key", default=os.environ.get("CONSERVATOR_KEY"), help="Ed25519 private key file; signs every entry written")
    ap.add_argument("--as", dest="signer_name", default=os.environ.get("CONSERVATOR_SIGNER"), help="name recorded with the signature")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("intake", help="copy a work in, scan it, capture reference frames")
    s.add_argument("source"); s.add_argument("--id", required=True); s.add_argument("--title")
    s.add_argument("--entry"); s.add_argument("--include", action="append")
    s.add_argument("--viewport"); s.add_argument("--seed", type=int)
    s.add_argument("--frames", help="capture after these frame counts, e.g. 10,60,180; default is chosen to fit --budget")
    s.add_argument("--fps", type=int, help="virtual frames per second of the work's clock (default 30)")
    s.add_argument("--budget", type=float, help="seconds of real time one render may take (default 40)")
    s.add_argument("--settle-ms", type=int, dest="settle_ms")
    s.add_argument("--param", action="append", help="URL parameter k=v, repeatable")
    s.set_defaults(fn=cmd_intake)

    s = sub.add_parser("seal", help="freeze the genesis package and start the ledger")
    s.add_argument("id"); s.add_argument("--accept-external", action="store_true")
    s.add_argument("--accept-blank", action="store_true"); s.set_defaults(fn=cmd_seal)

    s = sub.add_parser("check", help="fixity and render check; non-zero exit on failure")
    s.add_argument("id", nargs="?"); s.add_argument("--all", action="store_true")
    s.add_argument("--inject", help="fire drill: a script that simulates platform drift")
    s.set_defaults(fn=cmd_check)

    s = sub.add_parser("drill", help="restore drill from a copy of the genesis package alone")
    s.add_argument("id"); s.add_argument("--route", default="local store"); s.set_defaults(fn=cmd_drill)

    s = sub.add_parser("status", help="grade evidence for every work")
    s.add_argument("--json", action="store_true"); s.set_defaults(fn=cmd_status)

    s = sub.add_parser("route", help="record that a copy exists on a storage route")
    s.add_argument("id"); s.add_argument("kind", choices=["public-network", "archive", "offline"])
    s.add_argument("location"); s.add_argument("--by", required=True); s.set_defaults(fn=cmd_route)

    s = sub.add_parser("document-add", help="add a finished score, rights or other document after sealing")
    s.add_argument("id"); s.add_argument("kind", choices=sorted(DOC_KINDS)); s.add_argument("file")
    s.add_argument("--by", required=True); s.set_defaults(fn=cmd_document_add)

    s = sub.add_parser("export", help="zip the package and ledger for an offline copy")
    s.add_argument("id"); s.add_argument("--out"); s.set_defaults(fn=cmd_export)

    s = sub.add_parser("anchor", help="write the manifest and values a persistence token stores")
    s.add_argument("id"); s.add_argument("--out"); s.set_defaults(fn=cmd_anchor)

    s = sub.add_parser("keygen", help="make an Ed25519 key pair for a role")
    s.add_argument("name"); s.add_argument("--out", default="keys"); s.set_defaults(fn=cmd_keygen)

    s = sub.add_parser("parties", help="declare which key holds which role (sign as the artist)")
    s.add_argument("id"); s.add_argument("--artist", required=True); s.add_argument("--custodian", required=True)
    s.add_argument("--trustees", required=True); s.add_argument("--successor"); s.add_argument("--verifier", action="append")
    s.add_argument("--licence", help="the signed conservation licence file; its hash is recorded")
    s.set_defaults(fn=cmd_parties)

    s = sub.add_parser("link-token", help="point the record at a standard NFT, or state there is none")
    s.add_argument("id"); s.add_argument("--asset", help="CAIP-19 id: eip155:1/erc721:0xCONTRACT/TOKENID")
    s.add_argument("--none", help="reason there is no token"); s.add_argument("--wallet-address")
    s.add_argument("--wallet-signature"); s.set_defaults(fn=cmd_link_token)

    s = sub.add_parser("attest", help="write a signed grade with an expiry date")
    s.add_argument("id"); s.add_argument("--valid-days", type=int, default=365)
    s.add_argument("--p4", action="store_true", help="trustees only: attest P4 on top of P3 evidence")
    s.set_defaults(fn=cmd_attest)

    s = sub.add_parser("anchored", help="record that the ledger head was published elsewhere")
    s.add_argument("id"); s.add_argument("--where", required=True); s.add_argument("--ref", required=True)
    s.add_argument("--note"); s.set_defaults(fn=cmd_anchored)

    s = sub.add_parser("record", help="export the portable persistence record")
    s.add_argument("id"); s.add_argument("--out"); s.set_defaults(fn=cmd_record)

    s = sub.add_parser("record-verify", help="verify a record file on its own; needs no store")
    s.add_argument("file"); s.add_argument("--bag", help="a copy of the genesis package to check against")
    s.add_argument("--at", help="judge grades and dormancy as of this time (YYYY-MM-DDTHH:MM:SSZ)")
    s.add_argument("--anchored-head", help="a head hash read from an outside anchor; the record must contain it")
    s.add_argument("--json", action="store_true"); s.set_defaults(fn=cmd_record_verify)

    s = sub.add_parser("ledger-verify", help="check the ledger's hash chain")
    s.add_argument("id", nargs="?"); s.add_argument("--all", action="store_true"); s.set_defaults(fn=cmd_ledger_verify)

    s = sub.add_parser("version-new", help="start a working copy for a proposed change")
    s.add_argument("id"); s.set_defaults(fn=cmd_version_new)
    s = sub.add_parser("version-test", help="render a version and compare with the genesis captures")
    s.add_argument("id"); s.add_argument("version"); s.add_argument("--inject"); s.set_defaults(fn=cmd_version_test)
    s = sub.add_parser("version-seal", help="freeze a version and log it as a proposal")
    s.add_argument("id"); s.add_argument("version"); s.add_argument("--tier", type=int, choices=[2, 3], required=True)
    s.set_defaults(fn=cmd_version_seal)
    s = sub.add_parser("version-approve", help="record a human approval; makes the version current")
    s.add_argument("id"); s.add_argument("version"); s.add_argument("--by", required=True)
    s.add_argument("--role", required=True, choices=["conservator", "trustee", "artist"]); s.add_argument("--note")
    s.set_defaults(fn=cmd_version_approve)

    a = ap.parse_args(argv)
    SIGNER["key"], SIGNER["name"] = a.key, a.signer_name
    if a.cmd in ("check", "ledger-verify") and not a.all and not a.id:
        die("give a work id or --all")
    Path(a.store).mkdir(parents=True, exist_ok=True)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
