#!/usr/bin/env python3
"""tkit - keeps Claude Code sessions lean in Python projects.

Part of the plugin kleinnconrad-token-toolkit (https://github.com/kleinnconrad/utilities.skills). Installed into a project
at .claude/tkit/tkit.py, configured by .claude/tkit.toml. Standard library only, Python 3.11+.

What it does, in the order of this file:
  1. setup      root, config, profile plugins (.claude/tkit/profiles/<name>.py)
  2. index      what is in the files: AST for Python, headings for Markdown, keys for JSON (cached by mtime)
  3. look-up    map, outline, find, show, impact, info: answers that replace whole-file reads
  4. targets    run, status, log, wait, publish: builds/tests with summarised output, skipped when inputs are unchanged
  5. upkeep     doctor, coverage, init
  6. hooks      SessionStart (inject the map, a handover), PreToolUse (read guards), UserPromptSubmit (handover
                hint), status line (cost, context size, cost per request)

`tkit help` lists the commands.
"""
from __future__ import annotations

import ast
import bisect
import hashlib
import importlib.util
import json
import math
import os
import re
import shlex
import shutil
import signal
import struct
import subprocess
import sys
import time
from pathlib import Path

try:
    import tomllib
except ImportError:  # Python < 3.11: hooks stay silent, the CLI says what is missing
    tomllib = None

VERSION = "1.6.1"
sys.dont_write_bytecode = True  # loading profile plugins must not leave __pycache__ folders in .claude/tkit


# ===================================================================================================== 1. setup
def _find_root() -> Path:
    env = os.environ.get("TKIT_ROOT")
    if env:
        return Path(env).resolve()
    here = Path(__file__).resolve()
    if here.parent.name == "tkit" and here.parent.parent.name == ".claude":
        return here.parents[2]
    cwd = Path.cwd().resolve()
    for d in (cwd, *cwd.parents):
        if (d / ".claude" / "tkit.toml").is_file():
            return d
    return cwd


ROOT = _find_root()
KIT = ROOT / ".claude" / "tkit"
CONFIG = ROOT / ".claude" / "tkit.toml"
CACHE = ROOT / ".claude" / "cache" / "tkit"

DEFAULTS: dict = {
    "profiles": [],
    "project": {
        "source_dirs": ["."],
        "doc_globs": ["*.md", "docs/**/*.md"],
        "ignore_dirs": [".git", ".hg", ".svn", ".venv", "venv", ".env", "env", "node_modules", "__pycache__", ".claude",
                        ".mypy_cache", ".pytest_cache", ".ruff_cache", ".tox", ".nox", ".ipynb_checkpoints", "build",
                        "dist", "site-packages", "*.egg-info", "out", "out_*", "output", "outputs"],
        "artifact_globs": [],          # files that are never read raw (profiles fill this)
        # files tkit never prints (show, outline, info, coverage); templates such as .env.example are not secrets
        "secret_globs": [".env", ".env.*", "*.pem", "*.key", "*.p12", "*.pfx", "*.keystore", "id_rsa*", "id_ecdsa*",
                         "id_ed25519*", ".netrc", ".pypirc", ".git-credentials", "credentials.json", "secrets.*",
                         "service-account*.json", "*.tfstate"],
    },
    "guards": {
        "large_file_lines": 300,       # a full Read of a longer text file is refused once, with its outline
        "duplicate_reads": True,       # re-reading an unchanged file (same range) is refused once
        "artifacts": True,             # raw reads of artifact_globs are refused (small offset/limit reads pass)
        "direct_target_commands": True,  # running a target's command by hand is refused once: use `tkit run`
        "small_read_lines": 200,       # a Read with limit <= this always passes the artifact guard
        "small_grep_lines": 20,        # a content Grep with head_limit <= this always passes the artifact guard
        "small_artifact_bytes": 4096,  # a text artifact up to this size is read like any file (cheaper than info)
        # A refusal makes Claude send one more request, which re-reads the whole context. The large file and the
        # duplicate read guards therefore refuse only if the expected saving outweighs that request (see README).
        "weigh_refusals": True,
        "expected_requests": 20,       # requests that still follow in a session (for the value of a token not read)
    },
    "map": {"inject": True, "max_files": 45, "max_chars": 6000, "recent_commits": 5},
    "savings": {"prices": {}},       # `tkit savings`: model id prefix -> [input, output, cache read] $ per M tokens
    # Every request re-reads the whole conversation. When a handover to a fresh conversation would save at least
    # min_gain_usd over the next task (next_task_requests requests), after its one-off cost, Claude is told to offer
    # it if a new task starts; again after hint_step tokens more. A handover file is loaded after /clear or at the
    # next start if it is not older than max_age_hours.
    "handover": {"hint": True, "next_task_requests": 20, "min_gain_usd": 0.10, "hint_step": 50_000,
                 "max_age_hours": 12},
    "summary": {"patterns": [r"(?i)\b(error|exception|traceback|fail(ed|ure|s)?|warn(ing)?|assert\w*)\b"],
                "max_lines": 25, "tail_on_failure": 20},
    "targets": {},
}


def _merge(a: dict, b: dict) -> dict:
    out = dict(a)
    for k, v in b.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


# Lists that every layer (core, each profile, the project's tkit.toml) extends instead of replacing, so profiles
# combine. An entry "!x" removes x from what the layers before brought.
EXTEND = {"project": ("artifact_globs", "ignore_dirs", "secret_globs"), "summary": ("patterns",)}


def _extend(base: list, add: list) -> list:
    out = list(base)
    for x in add:
        if isinstance(x, str) and x.startswith("!"):
            out = [y for y in out if y != x[1:]]
        elif x not in out:
            out.append(x)
    return out


def _layer(cfg: dict, layer: dict) -> dict:
    merged = _merge(cfg, layer)
    for sec, keys in EXTEND.items():
        for k in keys:
            new = (layer.get(sec) or {}).get(k) if isinstance(layer.get(sec), dict) else None
            if isinstance(new, list):
                merged[sec][k] = _extend((cfg.get(sec) or {}).get(k, []), new)
    return merged


def _read_toml(path: Path) -> dict:
    if tomllib is None or not path.is_file():
        return {}
    with open(path, "rb") as f:
        return tomllib.load(f)


_CFG: dict | None = None


def config() -> dict:
    """Defaults < profile defaults (.claude/tkit/profiles/<p>.toml) < .claude/tkit.toml (EXTEND lists add up)."""
    global _CFG
    if _CFG is None:
        proj = _read_toml(CONFIG)
        cfg = dict(DEFAULTS)
        for p in proj.get("profiles", []):
            cfg = _layer(cfg, _read_toml(KIT / "profiles" / f"{p}.toml"))
        cfg = _layer(cfg, proj)
        cfg["name"] = proj.get("name") or ROOT.name
        _CFG = cfg
    return _CFG


_PLUGINS: list | None = None


def plugins() -> list:
    """Profile plugins: .claude/tkit/profiles/<profile>.py with optional info(), normalize(), detect()."""
    global _PLUGINS
    if _PLUGINS is None:
        _PLUGINS = []
        for p in config().get("profiles", []):
            path = KIT / "profiles" / f"{p}.py"
            if path.is_file():
                spec = importlib.util.spec_from_file_location(f"tkit_profile_{p}", path)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                _PLUGINS.append(mod)
    return _PLUGINS


# ------------------------------------------------------------------------------------------------- small helpers
def rel(p: Path | str) -> str:
    p = Path(p)
    if not p.is_absolute():
        p = ROOT / p
    try:
        return p.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return p.as_posix()


def tok(nbytes: int) -> str:
    """Rough token count of text: ~3.5 bytes per token for code and prose."""
    t = nbytes / 3.5
    return f"{t / 1000:.1f}k" if t >= 1000 else f"{t:.0f}"


def ago(ts: float | None) -> str:
    if not ts:
        return "never"
    s = time.time() - ts
    for unit, n in (("d", 86400), ("h", 3600), ("min", 60)):
        if s >= n:
            return f"{s / n:.0f} {unit} ago"
    return "just now"


def dur(s: float) -> str:
    return f"{int(s // 60)}m{int(s % 60):02d}s" if s >= 60 else f"{s:.1f}s"


def short(text: str, n: int = 110) -> str:
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 3] + "..."


def sha1(data: bytes) -> str:
    return hashlib.sha1(data).hexdigest()


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(obj, indent=1), encoding="utf-8")
    os.replace(tmp, path)


def read_json(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


_GLOB_CACHE: dict = {}


def glob_re(pattern: str) -> re.Pattern:
    """Glob -> regex: `**/` any depth, `*` and `?` inside one path segment, case-insensitive."""
    if pattern not in _GLOB_CACHE:
        out, i = "", 0
        while i < len(pattern):
            if pattern.startswith("**/", i):
                out, i = out + "(?:.*/)?", i + 3
            elif pattern.startswith("**", i):
                out, i = out + ".*", i + 2
            elif pattern[i] == "*":
                out, i = out + "[^/]*", i + 1
            elif pattern[i] == "?":
                out, i = out + "[^/]", i + 1
            elif pattern[i] == "[" and "]" in pattern[i + 1:]:
                j = pattern.index("]", i + 1)
                out, i = out + pattern[i:j + 1], j + 1
            else:
                out, i = out + re.escape(pattern[i]), i + 1
        _GLOB_CACHE[pattern] = re.compile(out + r"\Z", re.I)
    return _GLOB_CACHE[pattern]


def path_matches(relpath: str, pattern: str) -> bool:
    target = relpath if "/" in pattern else relpath.rsplit("/", 1)[-1]
    return bool(glob_re(pattern).match(target))


def is_artifact(relpath: str) -> bool:
    return any(path_matches(relpath, g) for g in config()["project"]["artifact_globs"])


def is_secret(relpath: str) -> bool:
    name = relpath.rsplit("/", 1)[-1].lower()
    if name.endswith((".example", ".sample", ".template", ".dist")):
        return False
    return any(path_matches(relpath, g) for g in config()["project"]["secret_globs"])


def artifact_dirs() -> list[str]:
    """The literal leading folders of artifact globs with a path (`data/**/*.json` -> `data`)."""
    out = set()
    for g in config()["project"]["artifact_globs"]:
        segs = []
        for s in g.split("/")[:-1]:
            if any(c in s for c in "*?["):
                break
            segs.append(s)
        if segs:
            out.add("/".join(segs))
    return sorted(out)


def _ignored_dir(name: str) -> bool:
    return any(glob_re(g).match(name) for g in config()["project"]["ignore_dirs"])


def walk(base: Path, suffixes: tuple) -> list[Path]:
    if base.is_file():
        return [base] if base.suffix in suffixes else []
    found = []
    for dp, dns, fns in os.walk(base):
        dns[:] = sorted(d for d in dns if not _ignored_dir(d))
        found += [Path(dp) / f for f in sorted(fns) if Path(f).suffix in suffixes]
    return found


def source_files() -> list[str]:
    seen = []
    for d in config()["project"]["source_dirs"]:
        for p in walk(ROOT / d, (".py",)):
            r = rel(p)
            if r not in seen and not is_secret(r):
                seen.append(r)
    return seen


def doc_files() -> list[str]:
    seen = []
    for g in config()["project"]["doc_globs"]:
        for p in sorted(ROOT.glob(g)):
            r = rel(p)
            if (p.is_file() and r not in seen and not is_secret(r)
                    and not any(_ignored_dir(part) for part in r.split("/")[:-1])):
                seen.append(r)
    return seen


def git(*args: str) -> str:
    try:
        r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=8)
        return r.stdout if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


# ===================================================================================================== 2. index
INDEX_VERSION = 4
SECTION_RE = re.compile(r"^#\s*(?:%%|[-=*#~_]{4,})\s*(.*?)\s*[-=*#~_]*\s*$")


def _first_sentence(doc: str) -> str:
    para = " ".join(doc.strip().split("\n\n")[0].split())
    m = re.search(r"(?<=[.!?])\s", para)
    return short(para[: m.start()] if m else para, 120)


def _names(target) -> list[str]:
    if isinstance(target, ast.Name):
        return [target.id]
    if isinstance(target, (ast.Tuple, ast.List)):
        return [n for e in target.elts for n in _names(e)]
    return []


def _start(node) -> int:
    return min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])


def _sig(node) -> str:
    try:
        return short(f"{node.name}({ast.unparse(node.args)})", 90)
    except Exception:
        return node.name + "(...)"


def scan_py(text: str) -> dict:
    lines = text.splitlines()
    out = {"d": "", "sym": [], "imp": [], "sec": []}
    for i, ln in enumerate(lines, 1):
        m = SECTION_RE.match(ln)
        if m and m.group(1).strip():
            out["sec"].append([short(m.group(1), 60), i])
    try:
        tree = ast.parse(text)
    except SyntaxError as exc:
        out["err"] = f"syntax error, line {exc.lineno}"
        return out
    out["d"] = _first_sentence(ast.get_docstring(tree) or "")

    def stmt_end(node) -> int:  # include indented comment lines that continue a constant's comment
        end = node.end_lineno
        while end < len(lines) and lines[end][:1] in (" ", "\t") and lines[end].lstrip().startswith("#"):
            end += 1
        return end

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out["sym"].append(["def", node.name, _start(node), node.end_lineno, _sig(node)])
        elif isinstance(node, ast.ClassDef):
            bases = ", ".join(short(ast.unparse(b), 30) for b in node.bases)
            out["sym"].append(["class", node.name, _start(node), node.end_lineno, f"{node.name}({bases})"])
            for sub in node.body:
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    out["sym"].append(["method", f"{node.name}.{sub.name}", _start(sub), sub.end_lineno, _sig(sub)])
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for t in targets:
                for n in _names(t):
                    out["sym"].append(["const", n, node.lineno, stmt_end(node), ""])
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out["imp"] += [[a.name, 0, []] for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            out["imp"].append([node.module or "", node.level, [a.name for a in node.names]])
    return out


def scan_md(text: str) -> dict:
    heads, fence = [], False
    lines = text.splitlines()
    for i, ln in enumerate(lines, 1):
        if ln.lstrip().startswith(("```", "~~~")):
            fence = not fence
            continue
        m = None if fence else re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", ln)
        if m:
            heads.append([len(m.group(1)), short(m.group(2), 80), i, len(lines)])
    for k, h in enumerate(heads):  # a section ends before the next heading of the same or a higher level
        for nxt in heads[k + 1:]:
            if nxt[0] <= h[0]:
                h[3] = nxt[2] - 1
                break
    first = next((ln.strip() for ln in lines if ln.strip()), "")
    return {"d": heads[0][1] if heads else short(first, 100), "heads": heads}


def _jdesc(v) -> str:
    if isinstance(v, dict):
        return f"{{{len(v)} keys: {short(', '.join(map(str, v)), 60)}}}"
    if isinstance(v, list):
        inner = f" of {{{short(', '.join(map(str, v[0])), 50)}}}" if v and isinstance(v[0], dict) else ""
        return f"[{len(v)}]{inner}"
    return short(json.dumps(v), 60)


DATA_SCAN_MAX = 20_000  # files counted per data folder for the map at session start (the hook must stay fast)
SCAN_JSON_MAX = 2_000_000  # bytes; larger JSON (data dumps) is not parsed for the index: `tkit info` summarises it


def scan_json(text: str) -> dict:
    if len(text) > SCAN_JSON_MAX:
        return {"d": f"large JSON ({len(text) / 1e6:.0f} MB): tkit info summarises it", "keys": []}
    try:
        obj = json.loads(text)
    except ValueError:
        return {"d": "invalid JSON"}
    if isinstance(obj, dict):
        return {"d": f"object, {len(obj)} keys", "keys": [[k, _jdesc(v)] for k, v in list(obj.items())[:40]]}
    return {"d": _jdesc(obj), "keys": []}


def scan_file(path: Path, st: os.stat_result) -> dict:
    data = path.read_bytes()
    e = {"m": st.st_mtime_ns, "s": st.st_size, "h": sha1(data), "k": "bin", "n": 0, "t": st.st_size, "d": ""}
    if b"\0" in data[:8192]:
        return e
    text = data.decode("utf-8", errors="replace")
    e.update(n=text.count("\n") + (0 if text.endswith("\n") or not text else 1), t=len(data))
    suffix = path.suffix.lower()
    if suffix == ".py":
        e.update(k="py", **scan_py(text))
    elif suffix in (".md", ".markdown"):
        e.update(k="md", **scan_md(text))
    elif suffix == ".json":
        e.update(k="json", **scan_json(text))
    else:
        first = next((ln.strip() for ln in text.splitlines() if ln.strip()), "")
        e.update(k="text", d=short(first, 100))
    return e


class Index:
    def __init__(self):
        self.path = CACHE / "index.json"
        d = read_json(self.path, {})
        ok = d.get("v") == INDEX_VERSION
        self.files = d.get("files", {}) if ok else {}
        self.hashes = d.get("hashes", {}) if ok else {}  # {file: [mtime_ns, size, sha1]} of target inputs
        self.dirty = False
        self._deps: dict | None = None

    def digest(self, r: str) -> str | None:
        """sha1 of a file, cached by modification time and size (target inputs need no scan)."""
        p = ROOT / r
        try:
            st = p.stat()
        except OSError:
            return None
        for e in (self.files.get(r), self.hashes.get(r)):
            if isinstance(e, dict) and e["m"] == st.st_mtime_ns and e["s"] == st.st_size:
                return e["h"]
            if isinstance(e, list) and e[0] == st.st_mtime_ns and e[1] == st.st_size:
                return e[2]
        h = sha1(p.read_bytes())
        self.hashes[r] = [st.st_mtime_ns, st.st_size, h]
        self.dirty = True
        return h

    def get(self, r: str) -> dict | None:
        p = ROOT / r
        try:
            st = p.stat()
        except OSError:
            return None
        if not p.is_file():
            return None
        e = self.files.get(r)
        if not e or e["m"] != st.st_mtime_ns or e["s"] != st.st_size:
            e = scan_file(p, st)
            self.files[r] = e
            self.dirty = True
        return e

    def save(self):
        if self.dirty:
            write_json(CACHE / "index.json", {"v": INDEX_VERSION, "files": self.files, "hashes": self.hashes})
            self.dirty = False

    # ---- local import graph
    def resolve(self, frm: str, mod: str, level: int) -> str | None:
        src = ROOT / frm
        if level:
            base = src.parent
            for _ in range(level - 1):
                base = base.parent
            bases = [base]
        else:
            bases = [src.parent] + [ROOT / d for d in config()["project"]["source_dirs"]] + [ROOT]
        parts = mod.split(".") if mod else []
        for b in bases:
            p = b.joinpath(*parts)
            for cand in ([p.with_suffix(".py")] if parts else []) + [p / "__init__.py"]:
                if cand.is_file():
                    return rel(cand)
        return None

    def deps(self) -> dict:
        if self._deps is None:
            self._deps = {}
            for r in source_files():
                e = self.get(r) or {}
                out = set()
                for mod, level, names in e.get("imp", []):
                    hit = self.resolve(r, mod, level)
                    if hit:
                        out.add(hit)
                    for n in names:  # `from pkg import module`
                        sub = self.resolve(r, f"{mod}.{n}" if mod else n, level)
                        if sub:
                            out.add(sub)
                out.discard(r)
                self._deps[r] = sorted(out)
        return self._deps

    def closure(self, start: str) -> list[str]:
        deps, seen, todo = self.deps(), [], [start]
        while todo:
            r = todo.pop()
            if r in seen:
                continue
            seen.append(r)
            if r not in deps and r.endswith(".py") and (ROOT / r).is_file():
                deps[r] = []
                e = self.get(r) or {}
                for mod, level, names in e.get("imp", []):
                    for m in [mod] + [f"{mod}.{n}" if mod else n for n in names]:
                        hit = self.resolve(r, m, level)
                        if hit and hit != r:
                            deps[r].append(hit)
            todo += deps.get(r, [])
        return sorted(seen)


# ===================================================================================================== 3. look-up
def outline_lines(r: str, e: dict, full: bool = False, limit: int = 70) -> list[str]:
    head = f"{r} · {e['n']} lines · ~{tok(e['t'])} tok" + (f" · {e['d']}" if e.get("d") else "")
    body: list[str] = []
    k = e["k"]
    if k == "py":
        body = _outline_py(e)
    elif k == "md":
        body = [f"  L{a}-{b}  {'#' * lvl} {title}" for lvl, title, a, b in e.get("heads", []) if full or lvl <= 3]
    elif k == "json":
        body = [f"  {key}: {desc}" for key, desc in e.get("keys", [])]
    elif k == "bin":
        body = ["  binary file - `tkit info` summarises known formats"]
    if e.get("err"):
        body.insert(0, f"  ({e['err']}: outline from comments only)")
    if not full and len(body) > limit:
        body = body[:limit] + [f"  ... {len(body) - limit} more lines: tkit outline {r} --all"]
    return [head] + body


def _outline_py(e: dict) -> list[str]:
    secs = sorted(e.get("sec", []), key=lambda s: s[1])
    bounds = [s[1] for s in secs]
    regions: dict[int, dict] = {}
    for kind, name, a, b, sig in e.get("sym", []):
        if kind == "method":
            continue
        idx = bisect.bisect_right(bounds, a) - 1
        reg = regions.setdefault(idx, {"const": [], "code": []})
        reg["const" if kind == "const" else "code"].append((kind, name, a, b, sig))
    methods: dict[str, list] = {}
    for kind, name, a, b, sig in e.get("sym", []):
        if kind == "method":
            methods.setdefault(name.split(".")[0], []).append((name, a, b, sig))
    out = []
    for idx in sorted(set(regions) | set(range(len(secs)))):
        reg = regions.get(idx, {"const": [], "code": []})
        names = [c[1] for c in reg["const"]]
        listed = " ".join(names[:12]) + (f" (+{len(names) - 12})" if len(names) > 12 else "")
        if idx >= 0:
            a = secs[idx][1]
            b = bounds[idx + 1] - 1 if idx + 1 < len(bounds) else e["n"]
            out.append(f"  L{a}-{b}  § {secs[idx][0]}" + (f": {listed}" if names else ""))
            ind = "    "
        else:
            if names:
                out.append(f"  L{reg['const'][0][2]}-{reg['const'][-1][3]}  constants: {listed}")
            ind = "  "
        for kind, name, a, b, sig in reg["code"]:
            out.append(f"{ind}L{a}-{b}  {'class ' if kind == 'class' else 'def '}{sig}")
            for mname, ma, mb, msig in methods.get(name, [])[:15]:
                out.append(f"{ind}  L{ma}-{mb}  .{msig}")
            if len(methods.get(name, [])) > 15:
                out.append(f"{ind}  ... +{len(methods[name]) - 15} methods")
    return out


def target_states(idx: Index) -> list[str]:
    out = []
    for name in topo(list(config()["targets"])):
        st = state(name)
        if not st:
            out.append(f"{name}: never run")
            continue
        stale = staleness(idx, name, st)
        verdict = st.get("status", "never run").upper() if st else "never run"
        when = f" {ago(st.get('end'))}" if st.get("end") else ""
        out.append(f"{name}: {verdict}{when}" + (f", stale ({stale})" if stale else ", up to date" if st else ""))
    return out


def data_dirs_summary() -> list[str]:
    """Folders of the artifact globs (e.g. data/): file count, size and the subfolders, which often name datasets."""
    out = []
    for d in artifact_dirs():
        base = ROOT / d
        if not base.is_dir():
            continue
        n, size, capped = 0, 0, False
        for dp, dns, fns in os.walk(base):
            dns[:] = [x for x in dns if not _ignored_dir(x)]
            prefix = os.path.relpath(dp, ROOT).replace(os.sep, "/")
            for f in fns:
                if is_artifact(f"{prefix}/{f}"):
                    n += 1
                    try:
                        size += os.stat(os.path.join(dp, f)).st_size
                    except OSError:
                        pass
            if n >= DATA_SCAN_MAX:
                capped = True
                break
        if not n:
            continue
        subs = sorted(x.name for x in base.iterdir() if x.is_dir() and not _ignored_dir(x.name))
        listed = (": " + ", ".join(subs[:14]) + (f" (+{len(subs) - 14})" if len(subs) > 14 else "")) if subs else ""
        count = f"more than {n:,} files" if capped else f"{n} files, {size / 1e6:.0f} MB"
        out.append(f"{d}/ {count}{listed}")
    return out


def build_map(idx: Index, full: bool = False) -> str:
    cfg = config()
    mcfg = cfg["map"]
    src = source_files()
    entries = [(r, idx.get(r)) for r in src]
    entries = [(r, e) for r, e in entries if e]
    total_lines = sum(e["n"] for _, e in entries)
    total_bytes = sum(e["t"] for _, e in entries)
    profiles = ", ".join(cfg.get("profiles", [])) or "core"
    out = [f"tkit map · {cfg['name']} · {time.strftime('%Y-%m-%d %H:%M')} · profiles: {profiles}",
           f"Python: {len(entries)} files, {total_lines} lines, ~{tok(total_bytes)} tok "
           f"({', '.join(cfg['project']['source_dirs'])})"]
    shown = entries
    if not full and len(entries) > mcfg["max_files"]:
        shown = sorted(sorted(entries, key=lambda x: -x[1]["t"])[: mcfg["max_files"]])
    for r, e in shown:
        out.append(short(f"  {r} {e['n']}L ~{tok(e['t'])}  {e.get('d') or '(no docstring)'}", 150))
    if len(shown) < len(entries):
        out.append(f"  ... {len(entries) - len(shown)} smaller files: tkit map --all")
    docs = [(r, idx.get(r)) for r in doc_files()]
    if docs:
        out.append("Docs: " + " · ".join(f"{r} {e['n']}L/{len(e.get('heads', []))}§ ~{tok(e['t'])}"
                                         for r, e in docs if e))
    data = data_dirs_summary()
    if data:
        out.append("Data and artifacts (never read whole; `tkit info FILE`): " + " · ".join(data))
    tl = target_states(idx)
    if tl:
        out.append("Targets (tkit run NAME): " + " · ".join(tl))
    n = mcfg.get("recent_commits", 5)
    if n:
        log = git("log", f"-{n}", "--format=%h %ad %s", "--date=short").strip().splitlines()
        if log:
            out.append("Recent commits: " + " | ".join(short(ln, 80) for ln in log))
        changed = [ln[3:] for ln in git("status", "--porcelain").splitlines()]
        if changed:
            out.append(f"Uncommitted: {len(changed)} - " + ", ".join(changed[:8]) + (" ..." if len(changed) > 8 else ""))
    out.append("Look-ups: tkit find NAME · outline FILE · show FILE SYMBOL · impact FILE · info FILE · status")
    text = "\n".join(out)
    if not full and len(text) > mcfg["max_chars"]:
        text = text[: mcfg["max_chars"]] + "\n... (cut: tkit map --all)"
    return text


def cmd_map(args):
    idx = Index()
    print(build_map(idx, full="--all" in args))
    idx.save()


def _resolve_arg(a: str) -> str:
    p = Path(a)
    if not p.is_absolute():
        p = next((c for c in (Path.cwd() / p, ROOT / p) if c.exists()), ROOT / p)
    return rel(p)


def project_file(a: str) -> str | None:
    """A command-line path as a project-relative path, or None (after saying why) for a path outside the project
    or a secrets file: tkit's look-ups are pre-approved, so they must not become a way around Read permissions."""
    r = _resolve_arg(a)
    if Path(r).is_absolute() or r.startswith("../") or r == "..":
        print(f"{a}: outside this project ({ROOT}) - tkit only reads project files")
        return None
    if is_secret(r):
        print(f"{a}: looks like a secrets file (project.secret_globs) - tkit does not print it")
        return None
    return r


def cmd_outline(args):
    full = "--all" in args
    idx = Index()
    for a in [a for a in args if not a.startswith("--")]:
        r = project_file(a)
        if r is None:
            continue
        e = idx.get(r)
        print("\n".join(outline_lines(r, e, full)) if e else f"{a}: not found")
    idx.save()


def _word(key: str) -> re.Pattern:
    return re.compile(rf"(?<![\w]){re.escape(key)}(?![\w])")


def cmd_find(args):
    if not args:
        return print("usage: tkit find NAME [--all]")
    name, full = args[0], "--all" in args
    key = name.rsplit(".", 1)[-1]
    idx = Index()
    files = source_files()
    defs = []
    for r in files:
        e = idx.get(r) or {}
        for kind, qual, a, b, sig in e.get("sym", []):
            if qual == key or qual.endswith("." + key) or qual == name:
                defs.append((r, kind, qual, a, b))
    def_lines = {(r, a) for r, _, _, a, _ in defs}
    pat, uses, per_file = _word(key), [], {}
    for r in files:
        try:
            lines = (ROOT / r).read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for i, ln in enumerate(lines, 1):
            if (r, i) in def_lines or not pat.search(ln):
                continue
            per_file[r] = per_file.get(r, 0) + 1
            uses.append(f"  {r}:{i}  {short(ln.strip(), 110)}")
    if not defs and not uses:
        cands = sorted({s[1] for r in files for s in (idx.get(r) or {}).get("sym", []) if key.lower() in s[1].lower()})
        idx.save()
        return print(f"{name}: not found in {len(files)} source files"
                     + (f". Similar: {', '.join(cands[:12])}" if cands else ""))
    for r, kind, qual, a, b in defs:
        lines = (ROOT / r).read_text(encoding="utf-8", errors="replace").splitlines()
        print(f"{qual}: {kind} at {r}:{a}" + (f"-{b}" if b > a else ""))
        span = lines[a - 1:b] if kind == "const" else lines[a - 1:a]
        for i, ln in enumerate(span[:6], a):
            print(f"  {i:>5}  {short(ln.rstrip(), 130)}")
    if uses:
        print(f"uses: {len(uses)} in {len(per_file)} files - "
              + ", ".join(f"{r.rsplit('/', 1)[-1]} {n}" for r, n in sorted(per_file.items(), key=lambda x: -x[1])))
        cap = len(uses) if full else 12
        print("\n".join(uses[:cap]) + (f"\n  ... {len(uses) - cap} more: tkit find {name} --all" if len(uses) > cap else ""))
    docs = []
    for r in doc_files():
        try:
            n = len(_word(key).findall((ROOT / r).read_text(encoding="utf-8", errors="replace")))
        except OSError:
            n = 0
        if n:
            docs.append(f"{r} {n}")
    if docs:
        print("docs: " + ", ".join(docs))
    idx.save()


def _numbered(lines: list[str], start: int) -> str:
    return "\n".join(f"{i:>6}\t{ln}" for i, ln in enumerate(lines, start))


def cmd_show(args):
    if not args:
        return print("usage: tkit show FILE [SYMBOL | L10-40 | heading text | json.key.path]")
    r = project_file(args[0])
    if r is None:
        return
    idx = Index()
    e = idx.get(r)
    idx.save()
    if not e:
        return print(f"{args[0]}: not found")
    if len(args) < 2:
        return print("\n".join(outline_lines(r, e)))
    what = " ".join(args[1:])
    text = (ROOT / r).read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    m = re.fullmatch(r"L?(\d+)-L?(\d+)", what)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        return print(_numbered(lines[a - 1:b], a))
    if e["k"] == "py":
        hits = [s for s in e.get("sym", []) if s[1] == what or s[1].endswith("." + what)]
        if not hits:
            hits = [s for s in e.get("sym", []) if what.lower() in s[1].lower()]
        if not hits:
            return print(f"{what}: no such symbol in {r}. tkit outline {r}")
        for kind, name, a, b, _ in hits[:3]:
            seg = lines[a - 1:b]
            print(f"# {r} {kind} {name} L{a}-{b}")
            print(_numbered(seg[:400], a) + (f"\n... {len(seg) - 400} more lines" if len(seg) > 400 else ""))
        return
    if e["k"] == "md":
        hits = [h for h in e.get("heads", []) if what.lower() in h[1].lower()]
        if not hits:
            return print(f"{what}: no such heading in {r}. tkit outline {r}")
        _, title, a, b = hits[0]
        seg = lines[a - 1:b]
        return print(f"# {r} § {title} L{a}-{b}\n" + _numbered(seg[:400], a))
    if e["k"] == "json":
        obj = json.loads(text)
        for part in what.split("."):
            if isinstance(obj, list):
                obj = next((o for o in obj if isinstance(o, dict) and part in map(str, o.values())), None) \
                    if not part.isdigit() else obj[int(part)]
            elif isinstance(obj, dict):
                obj = obj.get(part)
            if obj is None:
                return print(f"{what}: not found in {r}")
        out = json.dumps(obj, indent=1).splitlines()
        return print("\n".join(out[:200]) + (f"\n... {len(out) - 200} more lines" if len(out) > 200 else ""))
    print(f"{r}: give a line range like L10-40")


def cmd_impact(args):
    if not args:
        return print("usage: tkit impact FILE...")
    idx = Index()
    deps = idx.deps()
    rev: dict[str, set] = {}
    for a, bs in deps.items():
        for b in bs:
            rev.setdefault(b, set()).add(a)
    for arg in args:
        r = project_file(arg)
        if r is None:
            continue
        direct = sorted(rev.get(r, set()))
        seen, todo = set(), list(direct)
        while todo:
            x = todo.pop()
            if x not in seen:
                seen.add(x)
                todo += rev.get(x, set())
        tgts = [n for n in config()["targets"] if r in target_inputs(idx, n)]
        print(f"{r}:")
        print(f"  imported by: {', '.join(direct) or '-'}" + (f" (+{len(seen) - len(direct)} indirectly)" if len(seen) > len(direct) else ""))
        print(f"  feeds targets: {', '.join(tgts) or '-'}" + (f"  ->  tkit run {' '.join(tgts)}" if tgts else ""))
    idx.save()


# ------------------------------------------------------------------------------------------------- info
def image_size(data: bytes) -> tuple[int, int] | None:
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        return struct.unpack(">II", data[16:24])
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return struct.unpack("<HH", data[6:10])
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        if data[12:16] == b"VP8X":
            return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
        if data[12:16] == b"VP8 ":
            w, h = struct.unpack("<HH", data[26:30])
            return w & 0x3FFF, h & 0x3FFF
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker, size = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            i += 2 + size
    return None


def image_tokens(w: int, h: int) -> int:
    """Approximate tokens when Claude views the image: downscaled to <= 1568 px and ~1.15 MP, then w*h/750."""
    s = min(1.0, 1568 / max(w, h), math.sqrt(1.15e6 / (w * h)))
    return int(w * s * h * s / 750)


def info_lines(path: Path) -> list[str]:
    r = rel(path)
    if not path.is_file():
        return [f"{r}: not found"]
    data = path.read_bytes()
    head = f"{r}: {len(data) / 1024:.0f} KB"
    for plug in plugins():
        fn = getattr(plug, "info", None)
        if fn:
            res = fn(path, data)
            if res:
                return [head] + ["  " + x for x in res]
    wh = image_size(data)
    if wh:
        return [head, f"  image {wh[0]} x {wh[1]} px, ~{image_tokens(*wh)} tokens when viewed"]
    if b"\0" in data[:8192]:
        return [head, "  binary, no summary for this format"]
    text = data.decode("utf-8", errors="replace")
    out = [head, f"  text, {text.count(chr(10))} lines, ~{tok(len(data))} tokens"]
    if path.suffix.lower() == ".csv":
        rows = text.splitlines()
        out.append(f"  csv: {max(len(rows) - 1, 0)} rows, header: {short(rows[0], 200) if rows else '-'}")
    elif path.suffix.lower() == ".ipynb":
        try:
            nb = json.loads(text)
            cells = nb.get("cells", [])
            outs = sum(len(json.dumps(c.get("outputs", []))) for c in cells)
            out.append(f"  notebook: {len(cells)} cells ({sum(c.get('cell_type') == 'code' for c in cells)} code), "
                       f"outputs ~{tok(outs)} tokens")
        except ValueError:
            pass
    return out


def cmd_info(args):
    for a in args:
        r = project_file(a)
        if r is not None:
            print("\n".join(info_lines(ROOT / r)))


# ===================================================================================================== 4. targets
def plain_name(name: str) -> bool:
    """A target or job name: letters, digits, '_', '-', '.' - never a path."""
    return bool(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", name or "")) and ".." not in name


def state(name: str) -> dict:
    if not plain_name(name):
        return {}
    return read_json(CACHE / "targets" / f"{name}.json", {}) or {}


def save_state(name: str, st: dict):
    write_json(CACHE / "targets" / f"{name}.json", st)


def topo(names: list[str]) -> list[str]:
    tg, out = config()["targets"], []

    def visit(n, stack=()):
        if n in out or n in stack or n not in tg:
            return
        for r in tg[n].get("requires", []):
            visit(r, stack + (n,))
        out.append(n)

    for n in names:
        visit(n)
    return out


def _script_of(t: dict) -> str | None:
    if t.get("script"):
        return t["script"]
    for part in shlex.split(t.get("cmd", ""), posix=True):
        if part.endswith(".py") and (ROOT / part).is_file():
            return rel(part)
    return None


def target_inputs(idx: Index, name: str) -> dict[str, str]:
    """{file: sha1} of everything a target reads: the import closure of its script, its `inputs` globs and the
    import closure of every Python file among them (a test file pulls in the modules it tests)."""
    t = config()["targets"][name]
    files: dict[str, str] = {}
    py: list[str] = []
    script = _script_of(t)
    if script:
        py.append(script)
    for g in t.get("inputs", []):
        fixed = 0  # leading folders the glob names literally: an input there counts even if the folder is ignored
        for seg in g.split("/")[:-1]:
            if any(c in seg for c in "*?["):
                break
            fixed += 1
        for p in sorted(ROOT.glob(g)):
            r = rel(p)
            if not p.is_file() or any(_ignored_dir(part) for part in r.split("/")[fixed:-1]):
                continue  # __pycache__, .pytest_cache, ...: written by the run itself
            h = idx.digest(r)
            if h:
                files[r] = h
                if r.endswith(".py"):
                    py.append(r)
    seen: set = set()
    for start in py:
        if start in seen:
            continue
        for r in idx.closure(start):
            seen.add(r)
            if r not in files:
                h = idx.digest(r)
                if h:
                    files[r] = h
    return files


def inputs_hash(name: str, files: dict) -> str:
    t = config()["targets"][name]
    return sha1(json.dumps([t.get("cmd", ""), sorted(files.items())]).encode())


def staleness(idx: Index, name: str, st: dict | None = None) -> str:
    st = state(name) if st is None else st
    files = target_inputs(idx, name)
    if not files:
        return "no inputs declared"
    if not st:
        return "never run"
    if st.get("status") == "running":
        return "running" if _alive(st.get("pid", 0)) else "interrupted"
    if st.get("inputs") == inputs_hash(name, files):
        return "" if st.get("status") == "pass" else "last run failed"
    old = st.get("files", {})
    changed = sorted(r for r in set(files) | set(old) if files.get(r) != old.get(r))
    names = [c.rsplit("/", 1)[-1] for c in changed]
    return ("changed: " + ", ".join(names[:5]) + (f" (+{len(names) - 5})" if len(names) > 5 else "")) if names else "command changed"


def _flatten(obj, prefix="", out=None) -> dict:
    out = {} if out is None else out
    if isinstance(obj, dict):
        for k, v in obj.items():
            _flatten(v, f"{prefix}.{k}" if prefix else str(k), out)
    elif isinstance(obj, list):
        idkey = None
        if obj and all(isinstance(o, dict) for o in obj):
            idkey = next((k for k in ("part", "name", "id", "label", "key") if all(k in o for o in obj)), None)
        for i, v in enumerate(obj):
            label = v[idkey] if idkey else i
            _flatten(v, f"{prefix}[{label}]", out)
    else:
        out[prefix] = obj
    return out


def metrics_diff(name: str, globs: list[str]) -> list[str]:
    cur: dict = {}
    for g in globs:
        for p in sorted(ROOT.glob(g)):
            try:
                cur.update({f"{rel(p)}:{k}" if len(globs) > 1 or "*" in g else k: v
                            for k, v in _flatten(json.loads(p.read_text(encoding="utf-8"))).items()})
            except (OSError, ValueError):
                pass
    if not cur:
        return [f"metrics: none of {', '.join(globs)} found"]
    snap = CACHE / "metrics" / f"{name}.json"
    old = read_json(snap)
    write_json(snap, cur)
    if old is None:
        return [f"metrics: baseline stored ({len(cur)} values)"]
    changed = [k for k in cur if k in old and cur[k] != old[k]]
    added = [k for k in cur if k not in old]
    removed = [k for k in old if k not in cur]
    if not (changed or added or removed):
        return [f"metrics: unchanged ({len(cur)} values)"]
    out = [f"metrics vs previous run: {len(changed)} changed, {len(added)} new, {len(removed)} gone"]
    for k in changed[:25]:
        a, b = old[k], cur[k]
        delta = f" ({b - a:+.4g})" if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) else ""
        out.append(f"  {k}: {json.dumps(a)} -> {json.dumps(b)}{delta}")
    if len(changed) > 25:
        out.append(f"  ... {len(changed) - 25} more changes")
    for label, keys in (("new", added), ("gone", removed)):
        if keys:
            out.append(f"  {label}: " + ", ".join(keys[:8]) + (" ..." if len(keys) > 8 else ""))
    return out


def summarise(text: str, t: dict, ok: bool) -> list[str]:
    s = config()["summary"]
    pats = [re.compile(p) for p in s["patterns"] + t.get("summary", [])]
    if t.get("success"):
        pats.append(re.compile(t["success"]))
    lines = [ln.rstrip() for ln in text.splitlines()]
    keep, seen = [], set()
    for ln in lines:
        if ln.strip() and any(p.search(ln) for p in pats) and ln not in seen:
            seen.add(ln)
            keep.append(short(ln, 200))
    extra = max(0, len(keep) - s["max_lines"])
    keep = keep[: s["max_lines"]]
    if extra:
        keep.append(f"... {extra} more matching lines: tkit log NAME --grep REGEX")
    nonempty = [ln for ln in lines if ln.strip()]
    if not ok:
        keep += ["-- last lines --"] + [short(ln, 200) for ln in nonempty[-s["tail_on_failure"]:]]
    elif nonempty and short(nonempty[-1], 200) not in keep:
        keep.append(short(nonempty[-1], 200))
    return keep


def _kill(p: subprocess.Popen):
    try:
        if os.name == "posix":
            os.killpg(p.pid, signal.SIGTERM)
        else:
            p.kill()
    except (OSError, ProcessLookupError):
        pass


def execute(idx: Index, name: str, timeout: float | None) -> int:
    t = config()["targets"][name]
    files = target_inputs(idx, name)
    logdir = CACHE / "logs"
    logdir.mkdir(parents=True, exist_ok=True)
    for old in sorted(logdir.glob(f"{name}-*.log"))[:-4]:  # keep the last 5 logs per target
        old.unlink(missing_ok=True)
    log = logdir / f"{name}-{time.strftime('%Y%m%d-%H%M%S')}.log"
    start = time.time()
    save_state(name, {**state(name), "status": "running", "start": start, "pid": os.getpid()})
    kw = {"start_new_session": True} if os.name == "posix" else {}

    def on_term(signum, frame):  # killed from outside (e.g. a tool timeout): take the build down with us
        raise KeyboardInterrupt

    if os.name == "posix":
        signal.signal(signal.SIGTERM, on_term)
    with open(log, "wb") as f:
        p = subprocess.Popen(t["cmd"], shell=True, cwd=ROOT / t.get("cwd", "."), stdout=f, stderr=subprocess.STDOUT,
                             stdin=subprocess.DEVNULL, env={**os.environ, "PYTHONUNBUFFERED": "1"}, **kw)
        try:
            rc = p.wait(timeout=timeout or t.get("timeout", 1800))
        except subprocess.TimeoutExpired:
            _kill(p)
            p.wait()
            rc = "timeout"
        except KeyboardInterrupt:
            _kill(p)
            save_state(name, {**state(name), "status": "interrupted", "end": time.time()})
            raise
    end = time.time()
    text = log.read_text(encoding="utf-8", errors="replace")
    success_found = bool(re.search(t["success"], text)) if t.get("success") else True
    ok = rc == 0 and success_found
    note = "" if success_found else f", no line matching '{t['success']}'"
    head = (f"{name}: {'PASS' if ok else 'TIMEOUT' if rc == 'timeout' else 'FAIL'} in {dur(end - start)} "
            f"(exit {rc}{note})  log: {rel(log)} ({text.count(chr(10))} lines)")
    report = [head] + ["  " + ln for ln in summarise(text, t, ok)]
    if ok and t.get("metrics"):
        report += metrics_diff(name, t["metrics"])
    if ok and t.get("publish"):
        report.append(f"outputs not yet copied into the repo: tkit publish {name}")
    save_state(name, {"status": "pass" if ok else "fail", "rc": rc, "start": start, "end": end, "dur": end - start,
                      "inputs": inputs_hash(name, files), "files": files, "log": rel(log), "report": report})
    print("\n".join(report), flush=True)
    return 0 if ok else 1


def expand_targets(idx: Index, names: list[str]) -> list[str]:
    tg = config()["targets"]
    out: list[str] = []
    for n in names:
        if n == "all":
            new = [x for x in tg if not tg[x].get("manual")]
        elif n == "affected":
            new = [x for x in tg if not tg[x].get("manual") and staleness(idx, x)]
        elif n in tg:
            new = [n]
        else:
            raise SystemExit(f"tkit: unknown target '{n}'. Targets: {', '.join(tg) or 'none (see .claude/tkit.toml)'}")
        out += [x for x in new if x not in out]
    return out


def run_targets(names: list[str], force=False, deps=True, timeout=None) -> int:
    idx = Index()
    named = expand_targets(idx, names)
    if not named:
        print("nothing to run: every target is up to date" if "affected" in names else "no targets")
        return 0
    order = topo(named) if deps else [n for n in topo(named) if n in named]  # required targets first
    failed: set = set()
    for n in order:
        t = config()["targets"][n]
        if any(r in failed for r in t.get("requires", [])):
            print(f"{n}: skipped, a required target failed")
            failed.add(n)
            continue
        st = state(n)
        if not (force and n in named) and not staleness(idx, n, st):
            if n in named:
                print(f"{n}: up to date - PASS {ago(st.get('end'))}, inputs unchanged. `--force` reruns it.")
            continue
        if execute(idx, n, timeout):
            failed.add(n)
        idx.save()
        idx = Index()  # outputs of this target may be inputs of the next one
    idx.save()
    return 1 if failed else 0


def cmd_run(args):
    names = [a for a in args if not a.startswith("--")]
    flags = [a for a in args if a.startswith("--")]
    timeout = next((float(a.split("=", 1)[1]) for a in flags if a.startswith("--timeout=")), None)
    if not names:
        return print("usage: tkit run TARGET...|affected|all [--force] [--no-deps] [--detach] [--timeout=S]")
    if "--detach" in flags:
        job = {"id": time.strftime("%Y%m%d-%H%M%S"), "targets": names, "started": time.time()}
        out = CACHE / "jobs" / f"{job['id']}.out"
        out.parent.mkdir(parents=True, exist_ok=True)
        child = [sys.executable, str(Path(__file__).resolve()), "run", *names,
                 *[f for f in flags if f != "--detach"], f"--job={job['id']}"]
        kw = ({"start_new_session": True} if os.name == "posix"
              else {"creationflags": getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)})
        with open(out, "wb") as f:
            p = subprocess.Popen(child, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, **kw)
        job["pid"] = p.pid
        write_json(CACHE / "jobs" / f"{job['id']}.json", job)
        return print(f"started in the background (job {job['id']}, pid {p.pid}): {' '.join(names)}\n"
                     f"`tkit wait` waits up to 9 min per call and prints the result.")
    jobid = next((a.split("=", 1)[1] for a in flags if a.startswith("--job=")), None)
    rc = run_targets(names, force="--force" in flags, deps="--no-deps" not in flags, timeout=timeout)
    if jobid:  # the child writes its own file, so it never races with the parent's job file
        write_json(CACHE / "jobs" / f"{jobid}.done", {"rc": rc, "end": time.time()})
    return rc


def _alive(pid: int) -> bool:
    if os.name != "posix":
        return True  # rely on the done flag
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def cmd_wait(args):
    named = args[0] if args and not args[0].startswith("--") else ""
    if named and not plain_name(named):
        return print(f"{named}: not a job id")
    jobs = sorted((CACHE / "jobs").glob("*.json"))
    if not jobs:
        return print("no background job")
    jp = CACHE / "jobs" / f"{named}.json" if named else jobs[-1]
    limit = next((float(a.split("=", 1)[1]) for a in args if a.startswith("--max=")), 540.0)
    t0 = time.time()
    done_path = jp.with_suffix(".done")
    while True:
        job = read_json(jp, {})
        done = read_json(done_path)
        if done is not None:
            job.update(done=True, **done)
            break
        if not _alive(job.get("pid", 0)):
            break
        if time.time() - t0 > limit:
            out = (jp.with_suffix(".out")).read_text(encoding="utf-8", errors="replace").strip().splitlines()
            running = [n for n in job.get("targets", []) if state(n).get("status") == "running"]
            return print(f"job {job.get('id')} still running after {dur(time.time() - job['started'])}"
                         + (f" (now: {', '.join(running)})" if running else "")
                         + ("\n  " + "\n  ".join(out[-3:]) if out else "") + "\nrun `tkit wait` again")
        time.sleep(3)
    out = jp.with_suffix(".out").read_text(encoding="utf-8", errors="replace").strip()
    status = "done" if job.get("done") else "ended without finishing (crashed or killed)"
    print(f"job {job.get('id')} {status} after {dur(job.get('end', time.time()) - job['started'])}\n{out}")


def cmd_status(args):
    idx = Index()
    tg = config()["targets"]
    if not tg:
        return print("no targets configured (.claude/tkit.toml, [targets.NAME])")
    for n in topo(list(tg)):
        st = state(n)
        stale = staleness(idx, n, st)
        verdict = st.get("status", "-").upper() if st else "-"
        took = f" ({dur(st['dur'])})" if st.get("dur") else ""
        flag = " manual" if tg[n].get("manual") else ""
        print(f"  {n:<14} {verdict:<8} {ago(st.get('end')):<12}{took:<10} {stale or 'up to date'}{flag}")
        if "-v" in args and st.get("report"):
            print("\n".join("      " + ln for ln in st["report"][1:]))
    idx.save()


def cmd_log(args):
    if not args:
        return print("usage: tkit log TARGET [--tail=N] [--head=N] [--grep=REGEX]")
    st = state(args[0])
    if not st.get("log"):
        return print(f"{args[0]}: no log yet")
    log = (ROOT / st["log"]).resolve()
    try:
        log.relative_to((CACHE / "logs").resolve())
    except ValueError:
        return print(f"{args[0]}: the recorded log is not in .claude/cache/tkit/logs - not shown")
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    opt = {a.split("=", 1)[0]: a.split("=", 1)[1] for a in args[1:] if "=" in a}
    if "--grep" in opt:
        pat = re.compile(opt["--grep"])
        hits = [f"{i}: {short(ln, 200)}" for i, ln in enumerate(lines, 1) if pat.search(ln)]
        return print("\n".join(hits[:80]) + (f"\n... {len(hits) - 80} more" if len(hits) > 80 else "") if hits else "no match")
    if "--head" in opt:
        return print("\n".join(lines[: int(opt["--head"])]))
    print("\n".join(lines[-int(opt.get("--tail", 40)):]))


def same_content(a: Path, b: Path) -> bool:
    if not b.is_file():
        return False
    da, db = a.read_bytes(), b.read_bytes()
    if da == db:
        return True
    for plug in plugins():
        fn = getattr(plug, "normalize", None)
        if fn:
            na, nb = fn(a, da), fn(b, db)
            if na is not None and nb is not None:
                return na == nb
    if a.suffix.lower() == ".json":
        try:
            return json.loads(da) == json.loads(db)
        except ValueError:
            return False
    return False


def cmd_publish(args):
    names = [a for a in args if not a.startswith("--")]
    dry, prune, force = "--dry-run" in args, "--prune" in args, "--force" in args
    tg = config()["targets"]
    idx = Index()
    for n in names or [x for x in tg if tg[x].get("publish")]:
        t = tg.get(n, {})
        mapping = t.get("publish") or {}
        if not mapping:
            print(f"{n}: no [targets.{n}.publish] mapping")
            continue
        st = state(n)
        if st.get("status") != "pass" and not force:
            print(f"{n}: last run is {st.get('status', 'missing')} - not publishing (`tkit run {n}` first, or --force)")
            continue
        stale = staleness(idx, n, st)
        if stale and not force:
            print(f"{n}: outputs are stale ({stale}) - run `tkit run {n}` first, or --force")
            continue
        new, upd, same, gone = [], [], 0, []
        for src_glob, dest in mapping.items():
            matches = [p for p in sorted(ROOT.glob(src_glob)) if p.is_file()]
            dest_path = ROOT / dest
            as_dir = dest.endswith("/") or dest_path.is_dir() or len(matches) > 1 or any(c in src_glob for c in "*?[")
            for m in matches:
                target = dest_path / m.name if as_dir else dest_path
                if same_content(m, target):
                    same += 1
                    continue
                (upd if target.exists() else new).append(rel(target))
                if not dry:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(m, target)
            if as_dir and dest_path.is_dir():
                produced = {m.name for m in matches}
                pat = src_glob.rsplit("/", 1)[-1]
                for old in sorted(dest_path.iterdir()):
                    if old.is_file() and glob_re(pat).match(old.name) and old.name not in produced:
                        gone.append(rel(old))
                        if prune and not dry:
                            old.unlink()
        verb = "would copy" if dry else "copied"
        print(f"publish {n}: {verb} {len(new)} new, {len(upd)} changed; {same} unchanged (ignoring export timestamps)")
        for label, files in (("new", new), ("changed", upd)):
            if files:
                print(f"  {label}: " + ", ".join(f.rsplit('/', 1)[-1] for f in files[:20]) + (" ..." if len(files) > 20 else ""))
        if gone:
            print(f"  {'removed' if prune and not dry else 'no longer produced (--prune removes)'}: "
                  + ", ".join(g.rsplit('/', 1)[-1] for g in gone[:20]))
    idx.save()


# ===================================================================================================== 5. upkeep
def _frontmatter(text: str) -> dict:
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    out = {}
    for ln in (m.group(1).splitlines() if m else []):
        if ":" in ln and not ln.startswith(" "):
            k, v = ln.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def _agent_model(fm: dict, settings: dict) -> str:
    """The model a subagent runs on: its `model` field (inherit = the main model), else the settings default."""
    m = fm.get("model", "")
    if m == "inherit":
        return "main model"
    return m or settings.get("env", {}).get("CLAUDE_CODE_SUBAGENT_MODEL") or "main model"


def cmd_doctor(args):
    cfg = config()
    idx = Index()
    print(f"tkit doctor · {cfg['name']} · tkit {VERSION} · profiles: {', '.join(cfg.get('profiles', [])) or 'core'}")
    print("Always loaded (every session, and every subagent without omitClaudeMd):")
    always = [p for p in (ROOT / "CLAUDE.md", ROOT / ".claude" / "CLAUDE.md", ROOT / "CLAUDE.local.md") if p.is_file()]
    rules = sorted((ROOT / ".claude" / "rules").rglob("*.md")) if (ROOT / ".claude" / "rules").is_dir() else []
    always += [r for r in rules if "paths:" not in r.read_text(encoding="utf-8", errors="replace")[:400]]
    total = 0
    for p in always:
        text = p.read_text(encoding="utf-8", errors="replace")
        imports = re.findall(r"(?m)(?:^|\s)@([\w./-]+\.\w+)", text)
        size = len(text.encode()) + sum((p.parent / i).stat().st_size for i in imports if (p.parent / i).is_file())
        total += size
        n = text.count("\n")
        warn = "  <- over 200 lines: run /slim-claude-md" if n > 200 else ""
        print(f"  {rel(p)}: {n} lines, {size / 1000:.1f} kB, ~{tok(size)} tok" + (f" (+{len(imports)} @imports)" if imports else "") + warn)
    print(f"  total ~{tok(total)} tokens per session start" if always else "  nothing")
    scoped = [r for r in rules if r not in always]
    if scoped:
        print(f"Path-scoped rules (load on demand): {len(scoped)} files, ~{tok(sum(r.stat().st_size for r in scoped))} tok")
    big = sorted(((r, idx.get(r)) for r in source_files() + doc_files()), key=lambda x: -(x[1] or {}).get("t", 0))
    lim = cfg["guards"]["large_file_lines"]
    big = [(r, e) for r, e in big if e and e["n"] > lim]
    if big:
        print(f"Large files (a full Read is refused once and the outline shown; limit {lim} lines):")
        for r, e in big[:10]:
            print(f"  {r}: {e['n']} lines, ~{tok(e['t'])} tok")
    nodoc = [r for r in source_files() if (idx.get(r) or {}).get("k") == "py" and not (idx.get(r) or {}).get("d")]
    if nodoc:
        print(f"Python files without a module docstring (the map shows no purpose for them): {len(nodoc)} - "
              + ", ".join(nodoc[:10]) + (" ..." if len(nodoc) > 10 else ""))
    if cfg["project"]["artifact_globs"]:
        tracked = [f for f in git("ls-files").splitlines() if is_artifact(f)]
        if tracked:
            size = sum((ROOT / f).stat().st_size for f in tracked if (ROOT / f).is_file())
            print(f"Artifacts in git: {len(tracked)} files, {size / 1e6:.0f} MB (never read raw; `tkit info FILE`)")
    settings = read_json(ROOT / ".claude" / "settings.json", {}) or {}
    agents = sorted((ROOT / ".claude" / "agents").glob("*.md")) if (ROOT / ".claude" / "agents").is_dir() else []
    if agents:
        print("Subagents: " + ", ".join(
            f"{fm.get('name', a.stem)} ({_agent_model(fm, settings)}{', no CLAUDE.md' if fm.get('omitClaudeMd') == 'true' else ''})"
            for a in agents for fm in [_frontmatter(a.read_text(encoding="utf-8", errors="replace"))]))
    hooks = json.dumps(settings.get("hooks", {}))
    print(f"Hooks: {'installed' if '.claude/tkit/bin/hook' in hooks else 'MISSING - re-run the installer'}; "
          f"subagent default model: {settings.get('env', {}).get('CLAUDE_CODE_SUBAGENT_MODEL', 'parent model')}")
    mcp = read_json(ROOT / ".mcp.json", {}) or {}
    if mcp.get("mcpServers"):
        print(f"MCP servers in .mcp.json: {', '.join(mcp['mcpServers'])} (their tool lists load into every session)")
    tg = cfg["targets"]
    print(f"Targets: {', '.join(tg) or 'none - run /tkit-tune'}")
    for n, t in tg.items():
        notes = []
        if not t.get("success"):
            notes.append("no success pattern (exit code only)")
        if not _script_of(t) and not t.get("inputs"):
            notes.append("no script/inputs: never skipped as up to date")
        if notes:
            print(f"  {n}: " + "; ".join(notes))
    if tomllib is None:
        print("WARNING: this Python has no tomllib (needs 3.11+): hooks are inactive")
    idx.save()


def _units(text: str) -> list[tuple[int, str]]:
    """Sentences and bullet items of a Markdown file, whitespace-normalised, with their first line number."""
    units, block, start, fence = [], [], 0, False

    def flush():
        if block:
            joined = " ".join(" ".join(block).split())
            for s in re.split(r"(?<=[.!?])\s+(?=[A-Z(`\"*])", joined):
                s = s.strip()
                if len(s) >= 25:
                    units.append((start, s))
            block.clear()

    for i, ln in enumerate(text.splitlines(), 1):
        if ln.lstrip().startswith(("```", "~~~")):
            fence = not fence
            continue
        stripped = ln.strip()
        bullet = re.match(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)", ln)
        if fence or not stripped or stripped.startswith("#") or stripped.startswith("|") or stripped == "---":
            flush()
            if fence and stripped and len(stripped) >= 25:
                units.append((i, " ".join(stripped.split())))
            continue
        if bullet:
            flush()
            start, block[:] = i, [bullet.group(1)]
        else:
            if not block:
                start = i
            block.append(stripped)
    flush()
    return units


def cmd_coverage(args):
    """Check that every sentence of OLD still exists in the NEW files (for splitting CLAUDE.md without losing rules)."""
    if len(args) < 2:
        return print("usage: tkit coverage OLD.md NEW1.md [NEW2.md ...]")
    paths = [project_file(a) for a in args]
    if None in paths:
        return 2
    old = (ROOT / paths[0]).read_text(encoding="utf-8", errors="replace")
    new = " ".join(" ".join((ROOT / a).read_text(encoding="utf-8", errors="replace").split()) for a in paths[1:])
    new = re.sub(r"\s*\n\s*", " ", new)
    missing = [(ln, s) for ln, s in _units(old) if s not in new]
    total = len(_units(old))
    if not missing:
        print(f"coverage OK: all {total} sentences/items of {args[0]} are in the new files")
        return 0
    print(f"coverage: {len(missing)} of {total} sentences/items of {args[0]} not found verbatim:")
    for ln, s in missing[:60]:
        print(f"  L{ln}: {short(s, 160)}")
    return 1


def _toml_value(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, list):
        return "[" + ", ".join(_toml_value(x) for x in v) + "]"
    return json.dumps(v)


def _toml_key(k: str) -> str:
    return k if re.fullmatch(r"[A-Za-z0-9_-]+", k) else json.dumps(k)


def detect_config(profiles: list[str]) -> tuple[dict, list[str]]:
    """Best guess for a new project's .claude/tkit.toml; returns (config, notes)."""
    notes = []
    py_dirs = sorted({p.relative_to(ROOT).parts[0] for p in walk(ROOT, (".py",))
                      if len(p.relative_to(ROOT).parts) > 1})
    root_py = [p for p in ROOT.glob("*.py")]
    source_dirs = (["."] if root_py else []) + [d for d in py_dirs if d not in ("tests", "test")]
    if (ROOT / "uv.lock").is_file():
        py = "uv run python"
    elif (ROOT / "poetry.lock").is_file():
        py = "poetry run python"
    elif (ROOT / ".venv").is_dir():
        py = ".venv/bin/python" if os.name == "posix" else ".venv\\Scripts\\python"
    else:
        py = "python3"
    docs = ["*.md", "docs/**/*.md"] + sorted({f"{p.parent.relative_to(ROOT).as_posix()}/README.md"
                                              for p in ROOT.glob("*/README.md")})
    cfg: dict = {"profiles": profiles, "project": {"source_dirs": source_dirs or ["."], "doc_globs": docs}, "targets": {}}
    tests = [d for d in ("tests", "test") if (ROOT / d).is_dir()]
    project_files = [f for f in ("pyproject.toml", "uv.lock", "poetry.lock", "requirements.txt", "setup.cfg",
                                 "pytest.ini", "tox.ini", "conftest.py") if (ROOT / f).is_file()]
    code = [f"{d}/**/*" for d in source_dirs if d != "."] + (["*.py"] if root_py else [])
    if tests:
        # Everything the tests may read: their own folder (fixtures too), the code (the import closure of the test
        # files adds the modules they import), config files and, if the tests mention it, the README.
        inputs = [f"{tests[0]}/**/*"] + code + [f"{d}/**/*" for d in ("config", "conf") if (ROOT / d).is_dir()]
        inputs += project_files
        test_text = " ".join(p.read_text(encoding="utf-8", errors="replace") for p in walk(ROOT / tests[0], (".py",)))
        if "README" in test_text or ".md" in test_text:
            inputs.append("*.md")
        inputs = list(dict.fromkeys(inputs))  # a config/ folder can also be a source folder
        cfg["targets"]["tests"] = {"cmd": f"{py} -m pytest -q", "inputs": inputs, "success": r"\d+ passed",
                                   "timeout": 1800}
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8", errors="replace") if (ROOT / "pyproject.toml").is_file() else ""
    if re.search(r"(?m)^\s*\[tool\.ruff|[\"']ruff\b", pyproject):
        ruff = "uv run ruff" if py.startswith("uv ") else "poetry run ruff" if py.startswith("poetry ") else "ruff"
        lint_in = [f"{d}/**/*.py" for d in source_dirs if d != "."] + [f"{t}/**/*.py" for t in tests]
        lint_in += (["*.py"] if root_py else []) + [f for f in ("pyproject.toml", "ruff.toml", ".ruff.toml") if (ROOT / f).is_file()]
        cfg["targets"]["lint"] = {"cmd": f"{ruff} check", "inputs": list(dict.fromkeys(lint_in)), "success": "All checks passed",
                                  "timeout": 300}
    for plug in plugins_for(profiles):
        fn = getattr(plug, "detect", None)
        if fn:
            extra, more_notes = fn(ROOT, py, cfg["project"]["source_dirs"])
            cfg = _merge(cfg, extra)
            notes += more_notes
    if not cfg["targets"]:
        notes.append("no targets detected: add [targets.NAME] with cmd = ... (or run /tkit-tune in Claude Code)")
    return cfg, notes


def plugins_for(profiles: list[str]) -> list:
    global _CFG, _PLUGINS
    saved = (_CFG, _PLUGINS)
    _CFG = dict(config(), profiles=profiles)
    _PLUGINS = None
    try:
        return plugins()
    finally:
        _CFG, _PLUGINS = saved


def render_toml(cfg: dict, notes: list[str]) -> str:
    out = ["# tkit configuration (kleinnconrad-token-toolkit). Generated by `tkit init`; edit freely.",
           "# Every key is optional; defaults and all options: README of kleinnconrad-token-toolkit.",
           f"profiles = {_toml_value(cfg.get('profiles', []))}", "", "[project]"]
    for k, v in cfg.get("project", {}).items():
        out.append(f"{k} = {_toml_value(v)}")
    out += ["", "[guards]", "# large_file_lines = 300", "# duplicate_reads = true", "# artifacts = true",
            "# direct_target_commands = true", "# weigh_refusals = true", "# expected_requests = 20",
            "", "[handover]", "# hint = true", "# next_task_requests = 20", "# min_gain_usd = 0.10",
            "# hint_step = 50000", "# max_age_hours = 12"]
    for name, t in cfg.get("targets", {}).items():
        out += ["", f"[targets.{_toml_key(name)}]"]
        pub = t.pop("publish", None)
        for k, v in t.items():
            out.append(f"{k} = {_toml_value(v)}")
        if pub:
            out.append(f"[targets.{_toml_key(name)}.publish]")
            out += [f"{_toml_key(k)} = {_toml_value(v)}" for k, v in pub.items()]
    if notes:
        out += [""] + [f"# NOTE: {n}" for n in notes]
    return "\n".join(out) + "\n"


def cmd_init(args):
    profiles = [a.split("=", 1)[1] for a in args if a.startswith("--profile=")]
    profiles = [p for x in profiles for p in x.split(",") if p]
    cfg, notes = detect_config(profiles)
    text = render_toml(cfg, notes)
    if "--write" in args:
        if CONFIG.exists() and "--force" not in args:
            return print(f"{rel(CONFIG)} exists - not overwritten (--force)")
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        CONFIG.write_text(text, encoding="utf-8")
        print(f"wrote {rel(CONFIG)}")
        for n in notes:
            print(f"  note: {n}")
    else:
        print(text)


# ===================================================================================================== 6. hooks
LEDGER_TTL = 15 * 60  # seconds a "repeat once" pass stays valid


class Ledger:
    """What one agent (main conversation or a subagent) has read in this session, to refuse redundant re-reads."""

    def __init__(self, sid: str, agent: str, transcript: str | None = None):
        safe = re.sub(r"[^\w.-]", "_", f"{sid}-{agent}")[:150]
        self.path = CACHE / "ledger" / f"{safe}.json"
        self.agent, self.transcript = agent, transcript
        d = read_json(self.path, {}) or {}
        self.reads: dict = d.get("reads", {})
        self.passes: dict = d.get("passes", {})

    def save(self):
        write_json(self.path, {"reads": self.reads, "passes": self.passes})

    def take_pass(self, key: str) -> bool:
        t = self.passes.pop(key, None)
        return bool(t and time.time() - t < LEDGER_TTL)

    def give_pass(self, key: str):
        self.passes[key] = time.time()


def _deny(reason: str) -> dict:
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                   "permissionDecisionReason": reason}}


# $ per million tokens: input, output, cache read, by model id prefix (the longest one wins). A cache write costs the
# input price x 1.25 (5-minute cache) or x 2 (1-hour cache). Prices of 2026-11; `[savings.prices]` in tkit.toml
# overrides or adds models, e.g. "claude-opus-5-5" = [4, 20, 0.2].
PRICES = {
    "claude-fable-5-2": (8, 40, 0.2), "claude-mythos-5-2": (8, 40, 0.2), "claude-fable-5": (10, 50, 1.0),
    "claude-mythos-5": (10, 50, 1.0), "claude-opus-5-5": (4, 20, 0.2), "claude-opus-5": (5, 25, 0.5),
    "claude-opus-4-5": (5, 25, 0.5), "claude-opus-4-6": (5, 25, 0.5), "claude-opus-4-7": (5, 25, 0.5),
    "claude-opus-4-8": (5, 25, 0.5), "claude-opus-4": (15, 75, 1.5), "claude-sonnet-5-5": (2, 10, 0.1),
    "claude-sonnet-5": (2, 10, 0.2), "claude-sonnet-4": (3, 15, 0.3), "claude-haiku-5-5": (0.1, 0.5, 0.01),
    "claude-haiku-4": (1, 5, 0.1),
}
READ_MAX_TOKENS = 25_000                                              # Claude Code's Read returns at most this
try:
    BASH_MAX_TOKENS = int(os.environ.get("BASH_MAX_OUTPUT_LENGTH") or 30_000) / 3.5  # Bash output is cut there
except ValueError:
    BASH_MAX_TOKENS = 30_000 / 3.5


def model_price(model: str) -> tuple | None:
    """(input, output, cache read) $ per million tokens; entries of `[savings.prices]` that are not three numbers
    with a positive input price are ignored."""
    table = dict(PRICES)
    extra = (config().get("savings") or {}).get("prices")
    for k, v in (extra.items() if isinstance(extra, dict) else ()):
        try:
            v = tuple(float(x) for x in v)
        except (TypeError, ValueError):
            continue
        if len(v) == 3 and v[0] > 0:
            table[str(k)] = v
    best = max((k for k in table if model and model.startswith(k)), key=len, default=None)
    return tuple(float(x) for x in table[best]) if best else None


def cache_ratios(model: str, usage: dict | None = None) -> tuple[float, float]:
    """(cache write, cache read) price of the model as multiples of its input price; 1-hour cache unless the
    request's usage shows only 5-minute writes."""
    p = model_price(model or "")
    cc = (usage or {}).get("cache_creation") or {}
    write = 1.25 if cc.get("ephemeral_5m_input_tokens") and not cc.get("ephemeral_1h_input_tokens") else 2.0
    return write, (p[2] / p[0] if p else 0.1)


def last_request(led: Ledger) -> tuple[int, str, dict] | None:
    """(context tokens, model, usage) of the agent's last request, from the session transcript that Claude Code
    passes to hooks; a subagent's transcript lies in <session>/subagents/. None if unknown."""
    if not led.transcript:
        return None
    path = Path(led.transcript)
    if led.agent != "main" and not path.name.startswith("agent-"):
        path = path.with_suffix("") / "subagents" / f"agent-{led.agent}.jsonl"
    try:
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            f.seek(max(0, f.tell() - 262_144))
            lines = f.read().split(b"\n")
    except OSError:
        return None
    for line in reversed(lines):
        if b'"usage"' not in line:
            continue
        try:
            m = json.loads(line).get("message") or {}
        except ValueError:
            continue
        u = m.get("usage") or {}
        n = sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens",
                                         "output_tokens"))
        if n:
            return n, m.get("model") or "", u
    return None


def worth_refusing(led: Ledger, saving: float, refusal: str) -> bool:
    """A refusal makes the agent send one more request, which re-reads its whole context from the cache. Refuse only
    if the tokens kept out of the context (written to the cache once, then re-read with every later request) are worth
    more than that request plus the refusal's own text, at the cache prices of the agent's model."""
    g = config()["guards"]
    last = last_request(led) if g["weigh_refusals"] else None
    if not last:
        return True
    ctx, model, usage = last
    write, read = cache_ratios(model, usage)
    k = write + read * g["expected_requests"]
    return saving * k > read * ctx + len(refusal.encode()) / 3.5 * k


def native_path(s: str) -> str:
    """A Git Bash path on Windows (/c/Users/x) as a Windows path (C:/Users/x); unchanged elsewhere."""
    if os.name == "nt":
        m = re.match(r"^/([a-zA-Z])(/|$)", s)
        if m:
            return f"{m.group(1).upper()}:/{s[3:]}"
    return s


def _in_project(path_str: str, base: str | None = None) -> tuple[Path, str] | None:
    """(path, project-relative path) of a tool argument inside this project; relative paths count from `base`
    (the shell's working directory) and else from the project root."""
    if not path_str:
        return None
    p = Path(native_path(path_str))
    if not p.is_absolute():
        p = Path(base) / p if base and (Path(base) / p).exists() else ROOT / p
    try:
        r = p.resolve().relative_to(ROOT).as_posix()
    except (ValueError, OSError):
        return None
    if r.startswith(".claude/cache/"):
        return None
    return p, r


def small_text(p: Path, limit: int) -> bool:
    """True for a small text file: reading it raw costs less than a summary and a second call."""
    try:
        if p.stat().st_size > limit:
            return False
        data = p.read_bytes()
    except OSError:
        return False
    if b"\0" in data:
        return False
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return True


def guard_read(ti: dict, led: Ledger) -> dict | None:
    g = config()["guards"]
    hit = _in_project(ti.get("file_path", ""))
    if not hit or not hit[0].is_file():
        return None
    p, r = hit
    offset, limit, allow_large = ti.get("offset"), ti.get("limit"), ti.get("allow_large")
    if (g["artifacts"] and is_artifact(r) and not (limit and limit <= g["small_read_lines"])
            and not small_text(p, g["small_artifact_bytes"])):
        return _deny(f"{r} is a generated artifact or data file ({p.stat().st_size / 1024:.0f} KB). Reading it raw "
                     f"costs many tokens and says little. Run `tkit info {r}` for a summary (`tkit show {r} key.path` "
                     f"for one JSON value); for a peek, Read with limit <= {g['small_read_lines']}.")
    data = p.read_bytes()
    h = sha1(data)
    key = f"{r}|{offset or ''}|{limit or ''}"
    whole = f"{r}||"
    if g["duplicate_reads"]:
        # a whole read covers later range reads - unless the file was too big for one Read (~25k tokens)
        prev = led.reads.get(key) or (led.reads.get(whole) if len(data) < 80_000 else None)
        if prev and prev["h"] == h:
            if led.take_pass(key):
                led.reads[key] = {"h": h, "t": time.time()}
                led.save()
                return None
            what = "this range of " if key != whole and led.reads.get(key) else ""
            reason = (f"You already read {what}{r} {ago(prev['t'])} and it has not changed since - it is still in "
                      f"your context. If it really is not (for example after a long session), repeat the same Read "
                      f"and it will go through.")
            lines = data.count(b"\n") + 1
            shown = min(lines, limit or 2000, max(0, lines - (offset or 1) + 1))
            if worth_refusing(led, len(data) * shown / lines / 3.5, reason):
                led.give_pass(key)
                led.save()
                return _deny(reason)
    is_text = b"\0" not in data[:8192]
    if is_text and offset is None and limit is None and not allow_large:
        n = data.count(b"\n")
        if n > g["large_file_lines"] and not led.take_pass(key):
            idx = Index()
            e = idx.get(r)
            idx.save()
            reason = (f"{r} has {n} lines (~{tok(len(data))} tokens). Read only the part you need: Read with "
                      f"offset/limit using the outline below, `tkit show {r} SYMBOL`, or `tkit find NAME`. "
                      f"If you need the whole file, repeat the same Read and it will go through.\n"
                      + "\n".join(outline_lines(r, e, limit=60)))
            # the part Claude then reads is on average about half the file
            if worth_refusing(led, min(len(data) / 3.5, READ_MAX_TOKENS) / 2, reason):
                led.give_pass(key)
                led.save()
                return _deny(reason)
    led.reads[key] = {"h": h, "t": time.time()}
    led.save()
    return None


def _probe_names(glob: str, ftype: str) -> list[str]:
    """File names a Grep `glob` / `type` filter would select, as examples (`*.{json,csv}` -> x.json, x.csv)."""
    if glob:
        last = glob.rsplit("/", 1)[-1]
        m = re.match(r"(.*)\{(.*)\}(.*)", last)
        alts = [m.group(1) + a + m.group(3) for a in m.group(2).split(",")] if m else [last]
        return [re.sub(r"[*?]", "x", a) for a in alts]
    if ftype:
        return [f"x.{ftype}"]
    return []


def guard_grep(ti: dict, led: Ledger, cwd: str | None = None) -> dict | None:
    g = config()["guards"]
    if ti.get("output_mode", "files_with_matches") != "content" or not g["artifacts"]:
        return None
    hl = ti.get("head_limit")
    if isinstance(hl, int) and 0 < hl <= g["small_grep_lines"]:
        return None
    glob, ftype = ti.get("glob") or "", ti.get("type") or ""
    probes = _probe_names(glob, ftype)
    # 1. explicitly aimed at artifacts: a file, or a glob/type that selects them (e.g. glob *.step)
    hit = _in_project(ti.get("path", ""), cwd) if ti.get("path") else (_in_project(cwd) if cwd else (ROOT, ""))
    if not hit:
        return None
    p, r = hit
    if p.is_file() and is_artifact(r) and small_text(p, g["small_artifact_bytes"]):
        return None
    if (p.is_file() and is_artifact(r)) or any(is_artifact(x) for x in probes):
        return _deny(f"That search returns lines of artifacts or data files (each line can be a whole record or "
                     f"mesh; little meaning, many tokens). Use `tkit info FILE`, output_mode files_with_matches or "
                     f"count, or head_limit <= {g['small_grep_lines']} for a few lines.")
    # 2. a content search over a folder that holds data/artifact folders (e.g. the whole repo with data/ in it)
    if p.is_dir() and not glob.startswith("!"):
        scope = "" if r in (".", "") else r
        hits = []
        for d in artifact_dirs():
            if not (ROOT / d).is_dir():
                continue
            if scope and not (scope == d or scope.startswith(d + "/") or d.startswith(scope + "/")):
                continue
            base = d if len(d) >= len(scope) else scope
            if not probes or any(is_artifact(f"{base}/{x}") or is_artifact(f"{base}/x/{x}") for x in probes):
                hits.append(d)
        if hits:
            key = "grep|" + json.dumps(ti, sort_keys=True)
            if led.take_pass(key):
                led.save()
                return None
            led.give_pass(key)
            led.save()
            where = ", ".join(f"{d}/" for d in hits)
            return _deny(f"That content search also covers {where} (data or artifact files: one match can be a whole "
                         f"record, and there are many). Narrow it to the code: path (e.g. src, tests) or glob '*.py', "
                         f"or exclude with glob '!{hits[0]}/**'. For the data itself: output_mode count / "
                         f"files_with_matches, head_limit <= {g['small_grep_lines']}, `tkit info FILE`. To run it "
                         f"anyway, repeat the same search.")
    return None


VIEWERS = {"cat", "less", "more", "bat", "nl", "tac", "head", "tail", "type", "get-content", "gc", "xxd", "od", "strings"}
HEREDOC_RE = re.compile(r"(?<!<)<<(?!<)(-?)[ \t]*\\?(['\"]?)([A-Za-z_][\w.-]*)\2")
REDIRECT_RE = re.compile(r"^(\d*|&)(>>|>\||>|<<<|<<|<>|<)(.*)$")


def _shell_statements(cmd: str) -> str:
    """The command without the bodies of its here-documents (text fed to a program, never files it shows), with
    every unquoted newline turned into `;` (a newline ends a statement in the shell, but shlex reads it as a space)."""
    out, pending = [], []
    for line in cmd.split("\n"):
        if pending:                                   # inside a here-document: skip to its delimiter line
            dash, word = pending[0]
            if (line.lstrip("\t") if dash else line).rstrip() == word:
                pending.pop(0)
            continue
        pending = [(m.group(1) == "-", m.group(3)) for m in HEREDOC_RE.finditer(line)]
        out.append(HEREDOC_RE.sub(" ", line))
    chars, quote, esc = [], None, False
    for ch in "\n".join(out):
        if esc:
            esc = False
            if ch == "\n":                            # backslash-newline continues the line
                chars.pop()
                ch = " "
        elif ch == "\\" and quote != "'":
            esc = True
        elif quote:
            quote = None if ch == quote else quote
        elif ch in "'\"":
            quote = ch
        elif ch == "\n":
            ch = " ; "
        chars.append(ch)
    return "".join(chars)


def _viewed_files(argv: list[str]) -> tuple[list[str], bool]:
    """(the file arguments a command shows, whether its output goes into a file instead of the terminal)."""
    files, to_file, i = [], False, 1
    while i < len(argv):
        a = argv[i]
        i += 1
        m = REDIRECT_RE.match(a)
        if not m:
            files.append(a)
            continue
        fd, op, target = m.groups()
        if not target and i < len(argv):              # `> file`: the target is the next word
            target = argv[i]
            i += 1
        if op in (">", ">>", ">|") and fd in ("", "1", "&") and target and not target.startswith("&"):
            to_file = True                            # stdout into a file (2>, >&2 and 2>&1 still print)
        elif op == "<" and target:
            files.append(target)                      # `cat < file` shows the file
    return files, to_file


def _norm_cmd(cmd: str) -> str:
    """A command as the target would run it: no `cd X &&` prefix, no output plumbing, one python launcher spelling."""
    c = " ".join(cmd.split())
    c = re.sub(r"^cd \S+ && ", "", c)
    c = re.sub(r"\s*\|\s*(tail|head|grep|tee|less|more)\b.*$", "", c)
    c = re.sub(r"\s*2>&1", "", c)
    c = re.sub(r"^(uv run |poetry run |pipenv run )?(\S*/)?python(3(\.\d+)?)?(\.exe)? ", "python ", c)
    return c.strip()


def guard_bash(ti: dict, led: Ledger, cwd: str | None = None) -> dict | None:
    cmd = ti.get("command", "")
    g = config()["guards"]
    if not cmd or re.search(r"(^|[\s/])tkit(\.py)?\b", cmd):
        return None
    if g["direct_target_commands"]:
        norm = _norm_cmd(cmd)
        for name, t in config()["targets"].items():
            if t.get("cmd") and norm == _norm_cmd(t["cmd"]):
                key = f"bash-target|{name}"
                if led.take_pass(key):
                    led.save()
                    return None
                led.give_pass(key)
                led.save()
                return _deny(f"That is target `{name}`. Use `tkit run {name}` (same command; summarised output, full log "
                             f"kept, skipped when its inputs are unchanged) - or hand it to the task-runner subagent. "
                             f"To run it raw anyway (for example to debug its output), repeat the command.")
    try:
        tokens = shlex.split(_shell_statements(cmd), posix=True)
    except ValueError:
        return None
    stages, cur = [], []
    for t in tokens:
        if t in ("|", "||", "&&", ";", "|&", "&"):
            stages.append((cur, t))
            cur = []
        else:
            cur.append(t)
    stages.append((cur, None))
    for i, (argv, sep) in enumerate(stages):
        if len(argv) == 2 and argv[0] in ("cd", "pushd") and sep in (None, "&&", ";"):  # later paths count from there
            d = Path(native_path(argv[1]))
            cwd = str(d if d.is_absolute() else Path(cwd or ROOT) / d)
            continue
        if not argv or Path(argv[0]).name.lower() not in VIEWERS:
            continue
        prog = Path(argv[0]).name.lower()
        files, to_file = _viewed_files(argv)
        if to_file:                                   # `cat x > y`, `cat > y <<EOF`: nothing reaches the context
            continue
        n_given = any(a.startswith(("-n", "-c", "--lines", "--bytes")) or re.fullmatch(r"-\d+", a) for a in argv[1:])
        last = sep is None or sep in ("&&", ";", "||", "&")
        for a in files:
            if a.startswith("-"):
                continue
            hit = _in_project(a, cwd)
            if not hit or not hit[0].is_file():
                continue
            p, r = hit
            if (g["artifacts"] and is_artifact(r) and not (prog in ("head", "tail") and n_given)
                    and not small_text(p, g["small_artifact_bytes"])):
                return _deny(f"{r} is a generated artifact or data file - dumping it costs many tokens. "
                             f"`tkit info {r}` summarises it; `head -n 20` shows a few lines.")
            if prog in ("cat", "bat", "nl", "tac", "less", "more", "type", "get-content", "gc") and last:
                n = p.read_bytes().count(b"\n")
                if n > g["large_file_lines"]:
                    key = f"bash-cat|{r}"
                    if led.take_pass(key):
                        led.save()
                        return None
                    idx = Index()
                    e = idx.get(r)
                    idx.save()
                    reason = (f"{r} has {n} lines (~{tok(p.stat().st_size)} tokens). Read the part you need (Read "
                              f"with offset/limit, `tkit show {r} SYMBOL`); repeat the command to print it all anyway.\n"
                              + "\n".join(outline_lines(r, e, limit=40)))
                    if not worth_refusing(led, min(p.stat().st_size / 3.5, BASH_MAX_TOKENS) / 2, reason):
                        return None
                    led.give_pass(key)
                    led.save()
                    return _deny(reason)
    return None


def hook_pre_tool(data: dict) -> dict | None:
    tool = data.get("tool_name")
    if tool not in ("Read", "Grep", "Bash"):
        return None
    ti = data.get("tool_input") or {}
    led = Ledger(data.get("session_id") or "nosession", data.get("agent_id") or "main", data.get("transcript_path"))
    cwd = data.get("cwd") or None
    if tool == "Read":
        return guard_read(ti, led)
    if tool == "Grep":
        return guard_grep(ti, led, cwd)
    return guard_bash(ti, led, cwd)


def _posix_path_for_shell(p: Path) -> str:
    s = p.as_posix()
    m = re.match(r"^([A-Za-z]):/(.*)", s)  # Git Bash on Windows: C:/x -> /c/x
    return f"/{m.group(1).lower()}/{m.group(2)}" if m else s


def hook_session_start(data: dict) -> dict | None:
    sid = data.get("session_id") or "nosession"
    source = data.get("source", "startup")
    bindir = KIT / "bin"
    if os.name == "posix":
        for f in ("tkit", "hook"):
            try:
                (bindir / f).chmod(0o755)
            except OSError:
                pass
    envf = os.environ.get("CLAUDE_ENV_FILE")
    if envf:
        with open(envf, "a", encoding="utf-8") as f:
            f.write(f'export PATH="{_posix_path_for_shell(bindir)}:$PATH"\n')
    ledger = CACHE / "ledger"
    if source in ("compact", "clear"):
        Ledger(sid, "main").path.unlink(missing_ok=True)
    if ledger.is_dir():
        for f in ledger.glob("*.json"):
            if time.time() - f.stat().st_mtime > 3 * 86400:
                f.unlink(missing_ok=True)
    if source == "resume":
        return None
    parts = []
    if config()["map"].get("inject", True):
        idx = Index()
        parts.append(build_map(idx))
        idx.save()
    try:  # a broken handover must not cost the map
        hand = handover_context(source)
    except Exception as exc:  # noqa: BLE001
        hand = None
        _log_hook_error("session-start handover", exc)
    if hand:
        parts.append(hand)
    if not parts:
        return None
    return {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "\n\n".join(parts)}}


# A conversation that grew large re-reads all of it with every request, mostly details of finished tasks. The
# handover skill writes what the next task needs to HANDOVER; the user types /clear; the SessionStart hook loads the
# file once. Claude cannot start a new conversation itself, so the hint below only makes it offer the handover.
HANDOVER = CACHE / "handover.md"
HANDOVER_USED = CACHE / "handover-used.md"
HANDOVER_MAX_CHARS = 16_000


HANDOVER_TOKENS = 1_000   # the handover file and the note around it, in the new conversation
HANDOVER_OUTPUT = 1_500   # output of the two extra requests: Claude's question and the handover


def _money(v: float) -> str:
    return f"${v:.3f}" if v < 0.1 else f"${v:.2f}"


def _num(v, default: float = 0.0) -> float:
    try:
        return float(v) if not isinstance(v, bool) else default
    except (TypeError, ValueError):
        return default


def handover_cfg(key: str) -> float:
    """A number of [handover] in tkit.toml; the default if it is missing or not a number."""
    h = config().get("handover")
    return _num((h if isinstance(h, dict) else {}).get(key, DEFAULTS["handover"][key]), DEFAULTS["handover"][key])


def handover_on() -> bool:
    h = config().get("handover")
    return (h if isinstance(h, dict) else {}).get("hint", True) is not False


def _session_key(sid, transcript) -> str | None:
    """File name stem for per-session state: the session id, else the transcript's name, else None (no state)."""
    key = sid or (Path(transcript).stem if isinstance(transcript, str) and transcript else "")
    return re.sub(r"[^\w.-]", "_", str(key))[:150] or None


def handover_context(source: str) -> str | None:
    """The handover of the previous conversation, after /clear or at a new start, if not older than
    handover.max_age_hours. The file is renamed first, so it is loaded once."""
    if source not in ("clear", "startup") or not HANDOVER.is_file():
        return None
    written = HANDOVER.stat().st_mtime
    if time.time() - written > handover_cfg("max_age_hours") * 3600:
        return None
    try:
        HANDOVER.replace(HANDOVER_USED)
        text = HANDOVER_USED.read_text(encoding="utf-8", errors="replace").strip()
    except OSError:
        return None
    if not text:
        return None
    if len(text) > HANDOVER_MAX_CHARS:
        text = text[:HANDOVER_MAX_CHARS] + f"\n[cut: the full text is in {rel(HANDOVER_USED)}]"
    return (f"Handover from the previous conversation (written {ago(written)} by Claude at the user's request; "
            f"file {rel(HANDOVER_USED)}). Continue from it; the user's next message says what to do.\n\n{text}")


def fresh_start(sid: str | None, transcript: str | None) -> tuple[int, int] | None:
    """(context tokens, tokens not read from the cache) of the first request of the session: what a fresh
    conversation starts with, and the part of it that has to be written to the cache again (the system prompt and
    the tool definitions usually stay cached). Read once from the head of the transcript, then kept in the cache."""
    key = _session_key(sid, transcript)
    if not key or not transcript:
        return None
    path = CACHE / "ledger" / f"{key}-start.json"
    got = read_json(path)
    if isinstance(got, list) and len(got) == 2 and all(isinstance(x, int) for x in got):
        return got[0], got[1]
    try:
        with open(transcript, "rb") as f:
            size = 0
            for line in f:
                size += len(line)
                if size > 16_000_000:
                    return None
                if b'"usage"' not in line:
                    continue
                try:
                    u = (json.loads(line).get("message") or {}).get("usage") or {}
                    fresh = int(u.get("input_tokens") or 0) + int(u.get("cache_creation_input_tokens") or 0)
                    n = fresh + int(u.get("cache_read_input_tokens") or 0)
                except (ValueError, TypeError, AttributeError):
                    continue
                if n:
                    write_json(path, [n, fresh])
                    return n, fresh
    except OSError:
        return None
    return None


def handover_value(sid: str | None, transcript: str | None, ctx: int, model: str, write: float) -> dict | None:
    """What a handover to a fresh conversation would save over the next task, against what it costs once ($).
    Saving: each of the next task's requests reads (ctx - fresh start - handover) tokens less from the cache. Cost:
    two extra requests on the current context (Claude asks, Claude writes the handover), their output, and the
    cache write of the new conversation's start. None if the model's price or the fresh start is unknown."""
    p = model_price(model)
    start = fresh_start(sid, transcript)
    if not p or not start:
        return None
    base, fresh = start
    n = max(1, int(handover_cfg("next_task_requests")))
    saving = n * max(0, ctx - base - HANDOVER_TOKENS) * p[2] / 1e6
    once = (2 * ctx * p[2] + HANDOVER_OUTPUT * p[1] + (fresh + HANDOVER_TOKENS) * p[0] * write) / 1e6
    return {"saving": saving, "once": once, "gain": saving - once, "requests": n, "base": base,
            "worth": saving - once >= handover_cfg("min_gain_usd")}


def hook_user_prompt(data: dict) -> dict | None:
    """When a handover would pay (handover_value), tell Claude to offer it if the user's message starts a new task;
    once, and again after hint_step tokens more."""
    sid, transcript = data.get("session_id"), data.get("transcript_path")
    key = _session_key(sid, transcript)
    if not handover_on() or not key:
        return None
    last = last_request(Ledger(key, "main", transcript))
    if not last:
        return None
    ctx, model, usage = last
    v = handover_value(sid, transcript, ctx, model, cache_ratios(model, usage)[0])
    if not v or not v["worth"]:
        return None
    path = CACHE / "ledger" / f"{key}-hint.json"
    at = (read_json(path, {}) or {}).get("at")
    if isinstance(at, (int, float)) and at <= ctx < at + max(1.0, handover_cfg("hint_step")):
        return None
    write_json(path, {"at": ctx})
    return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": (
        f"tkit: this conversation holds {ctx // 1000}k tokens; a fresh one would start with about "
        f"{(v['base'] + HANDOVER_TOKENS) // 1000}k. Over the next {v['requests']} requests a handover saves about "
        f"{_money(v['saving'])} against {_money(v['once'])} once (net {_money(v['gain'])}). If the user's message "
        "starts a new task that does not need the details of this conversation, first ask in one sentence whether "
        "to hand over to a fresh conversation, with these figures (skill handover: you write a handover file, the "
        "user types /clear, the next conversation starts with it). Otherwise ignore this note.")}}


def statusline_text(d: dict) -> str:
    """One status line from the JSON Claude Code passes to the statusLine command: model, session cost, context
    size, what the next request costs (cache read, or the rewrite of a cold cache) and, when a handover would pay,
    its net saving."""
    def obj(x) -> dict:
        return x if isinstance(x, dict) else {}

    model = obj(d.get("model"))
    mid = str(model.get("id") or "")
    parts = [str(model.get("display_name") or mid or "Claude")]
    cost = obj(d.get("cost")).get("total_cost_usd")
    if isinstance(cost, (int, float)) and not isinstance(cost, bool):
        parts.append(f"${cost:.2f}")
    cw = obj(d.get("context_window"))
    cu = obj(cw.get("current_usage"))
    ctx = int(sum(_num(cu.get(k)) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens",
                                            "output_tokens")) or _num(cw.get("total_input_tokens")))
    if ctx <= 0:
        return " · ".join(parts)
    size = cw.get("context_window_size")
    parts.append(f"ctx {ctx / 1000:.0f}k" + (f" ({ctx * 100 / size:.0f}%)" if isinstance(size, (int, float))
                                             and size > 0 else ""))
    p = model_price(mid)
    pc = obj(d.get("prompt_cache"))
    write = 1.25 if pc.get("ttl") == "5m" else 2.0
    if p and pc.get("caching_observed") and pc.get("warm") is False:
        parts.append(f"cache cold: next request {_money((_num(pc.get('recache_tokens_if_cold')) or ctx) * p[0] * write / 1e6)}")
    elif p:
        parts.append(f"{_money(ctx * p[2] / 1e6)}/request")
    try:
        tr = d.get("transcript_path")
        v = handover_value(d.get("session_id"), tr if isinstance(tr, str) else None, ctx, mid, write) \
            if handover_on() else None
    except Exception:  # noqa: BLE001 - the rest of the line still shows
        v = None
    if v and v["worth"]:
        parts.append(f"/handover saves {_money(v['gain'])}")
    return " · ".join(parts)


def cmd_statusline(args):
    try:
        raw = sys.stdin.read()
        d = json.loads(raw) if raw.strip() else {}
        print(statusline_text(d if isinstance(d, dict) else {}))
    except Exception:  # noqa: BLE001 - the status line stays quiet instead of showing a traceback
        print("")
    return 0


def cmd_hook(args):
    event = args[0] if args else ""
    try:
        raw = sys.stdin.read()
        data = json.loads(raw) if raw.strip() else {}
    except ValueError:
        data = {}
    try:
        fn = {"session-start": hook_session_start, "pre-tool": hook_pre_tool, "user-prompt": hook_user_prompt}.get(event)
        out = fn(data) if fn else None
        if out:
            sys.stdout.write(json.dumps(out, ensure_ascii=False))
    except Exception as exc:  # a broken hook must never block Claude
        _log_hook_error(event, exc)
    return 0


def _log_hook_error(what: str, exc: Exception) -> None:
    try:
        CACHE.mkdir(parents=True, exist_ok=True)
        with open(CACHE / "hook-errors.log", "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%F %T')} {what}: {type(exc).__name__}: {exc}\n")
    except OSError:
        pass


# ===================================================================================================== 7. workspace
# Claude Code loads hooks only from the .claude/ folder of the directory a session starts in. A session that starts
# in a folder holding several repositories (Claude Code on the web with several repos, a local parent folder) would
# never run the hooks of the repositories. `tkit workspace install DIR` gives that folder its own hooks and `tkit`
# launcher, which hand each call to the tkit of the repository it concerns.
WS = ".claude/tkit-workspace"
WS_SETTINGS = {
    "hooks": {
        "SessionStart": [{"matcher": "startup|resume|clear|compact", "hooks": [{
            "type": "command", "command": f'sh "${{CLAUDE_PROJECT_DIR}}/{WS}/bin/hook" session-start', "timeout": 30}]}],
        "PreToolUse": [{"matcher": "Read|Grep|Bash", "hooks": [{
            "type": "command", "command": f'sh "${{CLAUDE_PROJECT_DIR}}/{WS}/bin/hook" pre-tool', "timeout": 15}]}],
    },
    "permissions": {"allow": [f"Bash(tkit {s})" for s in ("map*", "outline *", "find *", "show *", "impact *",
                                                           "info *", "status*", "log *", "wait*", "doctor*", "help*")],
                    "ask": ["Edit(**/.claude/tkit.toml)", "Edit(**/.claude/tkit/**)", f"Edit(**/{WS}/**)"]},
    "env": {"CLAUDE_CODE_SUBAGENT_MODEL": "sonnet"},
}
WS_TKIT = """#!/bin/sh
# tkit in a folder with several repositories: runs the tkit of the repository that holds the current directory,
# if that repository was there when the workspace was installed (repos.txt).
here=$(cd "$(dirname "$0")/.." && pwd)
d=$(pwd -P)
while [ -n "$d" ]; do
  if [ -f "$d/.claude/tkit/tkit.py" ] && grep -qxF "$d" "$here/repos.txt" 2>/dev/null; then
    exec sh "$d/.claude/tkit/bin/tkit" "$@"
  fi
  [ "$d" = "/" ] && break
  d=$(dirname "$d")
done
for py in "${TKIT_PYTHON:-}" python3 python; do
  [ -n "$py" ] || continue
  exe=$(command -v "$py" 2>/dev/null) || continue
  # on Windows python3 can be a placeholder that only points to the Microsoft Store
  case $exe in *WindowsApps*) "$py" -c "" >/dev/null 2>&1 || continue ;; esac
  exec "$py" "$here/tkit.py" workspace list
done
echo "tkit: no python3 or python on PATH (set TKIT_PYTHON)" >&2
exit 127
"""
WS_HOOK = """#!/bin/sh
# Claude Code hook entry point of a folder with several repositories; it never fails a tool call.
here=$(cd "$(dirname "$0")/.." && pwd)
for py in "${TKIT_PYTHON:-}" python3 python; do
  [ -n "$py" ] || continue
  exe=$(command -v "$py" 2>/dev/null) || continue
  # on Windows python3 can be a placeholder that only points to the Microsoft Store
  case $exe in *WindowsApps*) "$py" -c "" >/dev/null 2>&1 || continue ;; esac
  "$py" "$here/tkit.py" workspace hook "$@"
  exit 0
done
exit 0
"""


def _ws_root() -> Path:
    here = Path(__file__).resolve()
    return here.parents[2] if here.parent.name == "tkit-workspace" else ROOT.parent


def ws_repos(base: Path) -> list[Path]:
    """Repositories with an installed tkit, one or two levels below `base`."""
    found = []
    for pat in ("*/.claude/tkit/tkit.py", "*/*/.claude/tkit/tkit.py"):
        found += [p.parents[2] for p in sorted(base.glob(pat)) if p.is_file()]
    return found


def trusted_repos(base: Path) -> list[Path]:
    """The repositories recorded by `workspace install` (repos.txt): only their tkit.py is ever run by the hooks."""
    try:
        lines = (base / WS / "repos.txt").read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    return [Path(x) for x in lines if x.strip() and (Path(x) / ".claude" / "tkit" / "tkit.py").is_file()]


def repo_of(path: Path, trusted: list[Path]) -> Path | None:
    """The trusted repository that holds `path`."""
    for d in (path, *path.parents):
        if d in trusted:
            return d
    return None


def _ws_target(data: dict, trusted: list[Path]) -> tuple[Path | None, str | None]:
    """(repository, working directory to pass on) of a tool call: the file it reads, its search path, the folder a
    command `cd`s into or a path in the command, and only then the session's working directory."""
    ti = data.get("tool_input") or {}
    cwd = native_path(data.get("cwd") or os.getcwd())
    cands: list[str] = []
    tool = data.get("tool_name")
    if tool == "Read":
        cands.append(ti.get("file_path") or "")
    elif tool == "Grep":
        cands.append(ti.get("path") or cwd)
    elif tool == "Bash":
        cmd = ti.get("command") or ""
        m = re.match(r"\s*cd\s+(\"[^\"]+\"|'[^']+'|[^\s;&|]+)\s*(&&|;)", cmd)
        if m:
            target = Path(native_path(m.group(1).strip("'\""))).expanduser()
            cwd = str(target if target.is_absolute() else Path(cwd) / target)
        try:
            cands += [t for t in shlex.split(cmd, posix=True) if "/" in t and not t.startswith("-")]
        except ValueError:
            pass
        cands.append(cwd)
    for c in cands:
        if not c:
            continue
        p = Path(native_path(c)).expanduser()
        if not p.is_absolute():
            p = Path(cwd) / p
        try:
            p = p.resolve()
        except (OSError, RuntimeError):
            continue
        root = repo_of(p, trusted)
        if root:
            return root, cwd
    return None, cwd


def _ws_grep_guard(data: dict, base: Path, trusted: list[Path]) -> dict | None:
    """A content Grep over several repositories at once (e.g. the whole workspace): refused once."""
    ti = data.get("tool_input") or {}
    if ti.get("output_mode") != "content":
        return None
    hl = ti.get("head_limit")
    if isinstance(hl, int) and 0 < hl <= 20:
        return None
    try:
        scope = Path(native_path(ti.get("path") or data.get("cwd") or str(base))).expanduser().resolve()
    except (OSError, RuntimeError):
        return None
    covered = [r for r in trusted if scope == r.parent or scope in r.parents]
    if len(covered) < 2:
        return None
    sid = re.sub(r"[^\w.-]", "_", data.get("session_id") or "nosession")[:150]
    led_path = base / ".claude" / "cache" / "tkit-workspace" / f"{sid}.json"
    passes = read_json(led_path, []) or []
    key = json.dumps(ti, sort_keys=True)
    if key in passes:
        passes.remove(key)
        write_json(led_path, passes)
        return None
    write_json(led_path, (passes + [key])[-50:])
    return _deny(f"That content search covers {len(covered)} repositories (their data folders and artifacts too). "
                 "Narrow it to one repository and its code: path (e.g. REPO/src) or glob '*.py'. Repeat the call "
                 "unchanged if you need all of it.")


def _repo_module(root: Path):
    """The tkit.py of a repository, loaded as a module (its ROOT is that repository)."""
    path = root / ".claude" / "tkit" / "tkit.py"
    spec = importlib.util.spec_from_file_location(f"tkit_repo_{sha1(str(root).encode())[:10]}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def ws_hook(event: str, data: dict) -> dict | None:
    base = _ws_root()
    trusted = trusted_repos(base)
    if event == "pre-tool":
        root, cwd = _ws_target(data, trusted)
        if not root:
            return _ws_grep_guard(data, base, trusted) if data.get("tool_name") == "Grep" else None
        return _repo_module(root).hook_pre_tool({**data, "cwd": cwd})
    if event != "session-start":
        return None
    sid, source = data.get("session_id") or "nosession", data.get("source", "startup")
    envf = os.environ.get("CLAUDE_ENV_FILE")
    if envf:
        with open(envf, "a", encoding="utf-8") as f:
            f.write(f'export PATH="{_posix_path_for_shell(base / WS / "bin")}:$PATH"\n')
    repos = trusted
    if source in ("compact", "clear"):  # the main conversation forgot what it read: reset its ledgers
        safe = re.sub(r"[^\w.-]", "_", f"{sid}-main")[:150]
        for r in repos:
            (r / ".claude" / "cache" / "tkit" / "ledger" / f"{safe}.json").unlink(missing_ok=True)
    if source == "resume" or not repos:
        return None
    lines = [f"tkit workspace · {base} · {len(repos)} repositories use tkit (kleinnconrad-token-toolkit):"]
    for r in repos:
        cfg = _read_toml(r / ".claude" / "tkit.toml")
        prof = ", ".join(cfg.get("profiles", [])) or "core"
        lines.append(f"  {r.relative_to(base).as_posix()} (profiles: {prof}; targets: {', '.join(cfg.get('targets', {})) or '-'})")
    lines.append("Work in one repository at a time: `cd` into it first. `tkit` runs that repository's copy: `tkit map` "
                 "prints its project map (files and their purpose) - use it instead of exploring the tree; then "
                 "`tkit find NAME`, `tkit outline FILE`, `tkit run NAME`. Each repository's CLAUDE.md rules and read "
                 "guards apply to its files.")
    return {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "\n".join(lines)}}


def _merge_ws_settings(path: Path, remove: bool) -> None:
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    except ValueError as exc:
        raise SystemExit(f"{path} is not valid JSON ({exc}); fix it and run again")
    # empty entries the user wrote themselves stay; the ones this function empties go
    kept_empty = {k for k in ("hooks", "env", "permissions") if k in data and not data[k]}
    kept_empty |= {f"permissions.{k}" for k in ("allow", "ask") if k in data.get("permissions", {})
                   and not data["permissions"][k]}
    hooks = data.get("hooks", {})
    for event in list(hooks):
        groups = [{**g, "hooks": [h for h in g.get("hooks", []) if WS not in h.get("command", "")]} for g in hooks[event]]
        hooks[event] = [g for g in groups if g["hooks"]]
        if not hooks[event]:
            del hooks[event]
    perms = data.get("permissions", {})
    for kind in ("allow", "ask"):
        perms[kind] = [r for r in perms.get(kind, []) if r not in WS_SETTINGS["permissions"][kind]]
    env = data.get("env", {})
    if not remove:
        for event, groups in WS_SETTINGS["hooks"].items():
            hooks.setdefault(event, []).extend(groups)
        for kind in ("allow", "ask"):
            perms[kind] += WS_SETTINGS["permissions"][kind]
        for k, v in WS_SETTINGS["env"].items():
            env.setdefault(k, v)
    else:
        for k, v in WS_SETTINGS["env"].items():
            if env.get(k) == v:
                del env[k]
    data["hooks"], data["env"], data["permissions"] = hooks, env, perms
    for kind in ("allow", "ask"):
        if not perms[kind] and f"permissions.{kind}" not in kept_empty:
            del perms[kind]
    for key in ("hooks", "env", "permissions"):
        if not data[key] and key not in kept_empty:
            del data[key]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def cmd_workspace(args):
    sub = args[0] if args else "list"
    rest = [a for a in args[1:] if not a.startswith("--")]
    if sub == "hook":
        try:
            raw = sys.stdin.read()
            data = json.loads(raw) if raw.strip() else {}
        except ValueError:
            data = {}
        try:
            out = ws_hook(rest[0] if rest else "", data)
            if out:
                sys.stdout.write(json.dumps(out, ensure_ascii=False))
        except Exception as exc:  # noqa: BLE001 - a broken hook must never block Claude
            try:
                log = _ws_root() / ".claude" / "cache" / "tkit-workspace-errors.log"
                log.parent.mkdir(parents=True, exist_ok=True)
                with open(log, "a", encoding="utf-8") as f:
                    f.write(f"{time.strftime('%F %T')} {rest}: {type(exc).__name__}: {exc}\n")
            except OSError:
                pass
        return 0
    base = Path(rest[0]).resolve() if rest else _ws_root()
    if sub == "list":
        repos = ws_repos(base)
        print(f"tkit workspace {base}: " + (", ".join(r.relative_to(base).as_posix() for r in repos) or "no repositories with tkit")
              + ("\ncd into one of them; `tkit` then runs that repository's copy" if repos else ""))
        return 0
    if sub not in ("install", "uninstall"):
        print("usage: tkit workspace install|uninstall|list [DIR]")
        return 2
    ws = base / WS
    settings = base / ".claude" / "settings.json"
    if sub == "uninstall":
        if settings.is_file():
            _merge_ws_settings(settings, remove=True)
        shutil.rmtree(ws, ignore_errors=True)
        print(f"tkit workspace removed from {base}")
        return 0
    (ws / "bin").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path(__file__).resolve(), ws / "tkit.py")
    for name, text in (("tkit", WS_TKIT), ("hook", WS_HOOK)):
        (ws / "bin" / name).write_text(text, encoding="utf-8", newline="\n")
        if os.name == "posix":
            (ws / "bin" / name).chmod(0o755)
    _merge_ws_settings(settings, remove=False)
    repos = ws_repos(base)  # the repositories there now are the trusted ones; run install again after adding one
    (ws / "repos.txt").write_text("".join(f"{r.resolve()}\n" for r in repos), encoding="utf-8")
    print(f"tkit workspace installed in {base}: hooks in {settings}, launcher {ws / 'bin' / 'tkit'}; "
          f"repositories with tkit: {', '.join(r.name for r in repos) or 'none yet'}")
    return 0


# ===================================================================================================== CLI
# ===================================================================================================== 7. savings
# What a session cost and what the toolkit saved, read afterwards from Claude Code's transcripts (no hook, no model
# tokens). Spent and toolkit cost are measured; savings are estimates by the rules in the README.
TKIT_CALL_RE = re.compile(r"(?:^|[\s;&|(/])tkit(?:\.py)?\s+(show|outline|info|find|run)\b([^\n;&|]*)")
REFUSAL_RES = [
    ("large file", re.compile(r"error: (\S+) has \d+ lines \(~([\d.]+)(k?) tokens\)")),
    ("duplicate read", re.compile(r"error: You already read (?:this range of )?(\S+) ")),
    ("artifact", re.compile(r"error: (\S+) is a generated artifact or data file(?: \((\d+) KB\))?")),
]


def _image_tokens(b64: str) -> float:
    """Tokens of an image block: Claude scales it to <= 1568 px and <= 1.15 MP, then ~750 px per token."""
    import base64
    try:
        raw = base64.b64decode(str(b64 or "")[:4000] + "==", validate=False)
    except (ValueError, TypeError):
        return 1500
    wh = None
    if raw[:8] == b"\x89PNG\r\n\x1a\n" and len(raw) >= 24:
        wh = struct.unpack(">II", raw[16:24])
    elif raw[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(raw):
            if raw[i] != 0xFF:
                i += 1
                continue
            marker, size = raw[i + 1], struct.unpack(">H", raw[i + 2:i + 4])[0]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", raw[i + 5:i + 9])
                wh = (w, h)
                break
            i += 2 + size
    if not wh or not wh[0] or not wh[1]:
        return 1500
    w, h = wh
    s = min(1.0, 1568 / max(w, h), math.sqrt(1.15e6 / (w * h)))
    return w * s * h * s / 750


def _result_text(content) -> tuple[str, float]:
    """(text, tokens) of a tool result: text at bytes / 3.5, images by Claude's formula."""
    if isinstance(content, str):
        return content, len(content.encode()) / 3.5
    text, n = [], 0.0
    for x in content or []:
        if not isinstance(x, dict):
            continue
        if x.get("type") == "text":
            t = str(x.get("text") or "")
            text.append(t)
            n += len(t.encode()) / 3.5
        elif x.get("type") == "image":
            n += _image_tokens((x.get("source") or {}).get("data", ""))
    return "\n".join(text), n


class Thread:
    """One transcript of a session: the main conversation or one subagent."""

    def __init__(self, path: Path, meta: dict | None = None):
        self.path, self.meta = path, meta or {}
        self.reqs: list[dict] = []    # one per API request: model, in, w5, w1, cr, out
        self.calls: dict = {}         # tool_use id -> (tool, input, request index, call number)
        self.results: dict = {}       # tool_use id -> {at: request that first carries it, tok, text, refused}
        self.order: list[str] = []    # tool_use ids in call order
        self.maps: list = []          # (request index, tokens) of each injected tkit map
        self.bounds: list[int] = []   # request indices where a compaction dropped the context
        self.first = self.last = ""
        seen = set()
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(d, dict):
                    continue
                ts = d.get("timestamp") or ""
                if ts:
                    self.first, self.last = self.first or ts, ts
                m = d.get("message") if isinstance(d.get("message"), dict) else {}
                if d.get("type") == "assistant":
                    u, rid = m.get("usage"), m.get("id") or d.get("requestId")
                    if isinstance(u, dict) and (rid is None or rid not in seen) and m.get("model") != "<synthetic>":
                        seen.add(rid)
                        cc, w = u.get("cache_creation") or {}, u.get("cache_creation_input_tokens") or 0
                        w1 = cc.get("ephemeral_1h_input_tokens") if cc else w
                        self.reqs.append({"model": m.get("model") or "", "in": u.get("input_tokens") or 0,
                                          "w5": cc.get("ephemeral_5m_input_tokens") or 0, "w1": w1 or 0,
                                          "cr": u.get("cache_read_input_tokens") or 0,
                                          "out": u.get("output_tokens") or 0})
                    for c in m.get("content") or []:
                        if (isinstance(c, dict) and c.get("type") == "tool_use" and c.get("id")
                                and c["id"] not in self.calls):
                            self.calls[c["id"]] = (c.get("name"), c.get("input") or {}, len(self.reqs) - 1,
                                                   len(self.order))
                            self.order.append(c["id"])
                elif d.get("type") == "user" and isinstance(m.get("content"), list):
                    for c in m["content"]:
                        if isinstance(c, dict) and c.get("type") == "tool_result":
                            text, n = _result_text(c.get("content"))
                            refused = text.startswith("PreToolUse:") and "hook error" in text[:60] and (
                                "tkit" in text or "repeat the" in text)
                            self.results[c.get("tool_use_id")] = {"at": len(self.reqs), "tok": n,
                                                                  "text": text[:4000], "refused": refused}
                elif d.get("type") == "system" and d.get("subtype") == "compact_boundary":
                    self.bounds.append(len(self.reqs))
                att = d.get("attachment") if isinstance(d.get("attachment"), dict) else {}
                if att.get("type") == "hook_additional_context":
                    t = "\n".join(x for x in att.get("content") or [] if isinstance(x, str))
                    if t.startswith("tkit map"):
                        self.maps.append((len(self.reqs), len(t.encode()) / 3.5))
        models = [r["model"] for r in self.reqs if r["model"]]
        self.model = max(set(models), key=models.count) if models else ""
        self.price = model_price(self.model) or PRICES["claude-opus-5-5"]
        w1, w5 = sum(r["w1"] for r in self.reqs), sum(r["w5"] for r in self.reqs)
        self.write = 2.0 if w1 >= w5 else 1.25

    def cost(self, r: dict) -> float:
        i, o, cr = model_price(r["model"]) or self.price
        return (r["in"] * i + r["w5"] * i * 1.25 + r["w1"] * i * 2 + r["cr"] * cr + r["out"] * o) / 1e6

    def total(self) -> float:
        return sum(self.cost(r) for r in self.reqs)

    def context(self, k: int) -> int:
        r = self.reqs[min(k, len(self.reqs) - 1)] if self.reqs and k >= 0 else {}   # -1: before the first request
        return sum(r.get(x, 0) for x in ("in", "w5", "w1", "cr"))

    def carry(self, at: int, tokens: float, keep: bool = False) -> float:
        """$ of `tokens` that enter the context at request `at`: written to the cache once, then read by every later
        request until the end or the next compaction (`keep`: the system prompt, which a compaction keeps)."""
        end = min([b for b in self.bounds if b > at and not keep] + [len(self.reqs)])
        if tokens <= 0 or at >= end:
            return 0.0
        i, _, cr = self.price
        return tokens * (i * self.write + cr * (end - at - 1)) / 1e6

    def sum_tokens(self, key: str) -> int:
        return sum(r[key] for r in self.reqs)


def _session_dir(arg: str | None = None) -> Path | None:
    """Claude Code keeps a project's transcripts in ~/.claude/projects/<project path, non-alphanumerics as ->/."""
    if arg:
        return Path(arg).expanduser()
    base = Path(os.environ.get("CLAUDE_CONFIG_DIR") or (Path.home() / ".claude")).expanduser() / "projects"
    d = base / re.sub(r"[^A-Za-z0-9]", "-", str(ROOT))
    if d.is_dir():
        return d
    want = json.dumps(str(ROOT))[1:-1]
    for x in sorted(base.glob("*"))[:500]:                 # a long path is shortened: look for a session run here
        newest = max(x.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, default=None) if x.is_dir() else None
        if newest:
            with open(newest, encoding="utf-8", errors="replace") as f:
                if any(f'"cwd":"{want}"' in ln.replace('": "', '":"') for _, ln in zip(range(40), f)):
                    return x
    return None


def _grep_tokens(name: str, cache: dict) -> float:
    """Tokens of a Grep content search for `name` over the code and docs (path:line:text, at most 250 lines)."""
    if name not in cache:
        pat, n, lines = re.compile(rf"\b{re.escape(name)}\b"), 0, 0
        for r in source_files() + doc_files():
            try:
                for no, ln in enumerate((ROOT / r).read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                    if lines < 250 and pat.search(ln):
                        n += len(f"{r}:{no}:{ln}\n".encode())
                        lines += 1
            except OSError:
                continue
        cache[name] = n / 3.5
    return cache[name]


def _file_tokens(path_str: str, limit: float) -> float:
    hit = _in_project(path_str)
    if not hit or not hit[0].is_file():
        return 0.0
    return min(hit[0].stat().st_size / 3.5, limit)


def _kit_block_tokens() -> float:
    """Tokens the kit puts into every request: its CLAUDE.md block and the descriptions of its subagents."""
    n = 0
    md = ROOT / "CLAUDE.md"
    if md.is_file():
        t = md.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"<!-- tkit:start.*?<!-- tkit:end -->", t, re.S)
        n += len(m.group(0).encode()) if m else 0
    for a in _kit_agents():
        f = ROOT / ".claude" / "agents" / f"{a}.md"
        m = re.search(r"(?m)^description:\s*(.+)$", f.read_text(encoding="utf-8", errors="replace")) if f.is_file() else None
        n += len(m.group(1).encode()) + 40 if m else 0
    return n / 3.5


def _names_file(path: str, inp: dict) -> bool:
    """Does a call name this file? On Windows its path has backslashes, which JSON doubles."""
    return path in json.dumps(inp).replace("\\\\", "/")


def _kit_agents() -> set[str]:
    files = (read_json(KIT / "manifest.json", {}) or {}).get("files") or {}
    return {Path(k).stem for k in files if k.startswith(".claude/agents/")}


def _thread_items(th: Thread, grep_cache: dict) -> tuple[list, list]:
    """(cost items, saving items) of one transcript: refusals and tkit look-ups. Item: (kind, label, tokens, $)."""
    costs, saves = [], []
    whole_reads = {(_in_project(str(inp.get("file_path") or "")) or (None, ""))[1]
                   for tid, (tool, inp, _, _) in th.calls.items()
                   if tool == "Read" and inp.get("offset") is None and inp.get("limit") is None
                   and tid in th.results and not th.results[tid]["refused"]}
    i_out = th.price[1]
    for tid in th.order:
        tool, inp, _, num = th.calls[tid]
        res = th.results.get(tid)
        if not res:
            continue
        at = res["at"]
        if res["refused"]:
            nxt = th.reqs[at] if at < len(th.reqs) else None
            extra = (nxt["cr"] * th.price[2] + nxt["out"] * i_out) / 1e6 if nxt else 0.0
            costs.append(("refusal", f"{tool}: {res['text'][len('PreToolUse:'):90].split('error: ', 1)[-1]}",
                          res["tok"], extra + th.carry(at, res["tok"])))
            kind, path, raw = "", "", 0.0
            for k, rx in REFUSAL_RES:
                m = rx.search(res["text"])
                if m:
                    kind, path = k, m.group(1)
                    cap = READ_MAX_TOKENS if tool == "Read" else BASH_MAX_TOKENS
                    if k == "large file":
                        raw = min(float(m.group(2)) * (1000 if m.group(3) else 1), cap)
                    elif k == "artifact":
                        raw = min(int(m.group(2)) * 1024 / 3.5, cap) if m.group(2) else _file_tokens(path, cap)
                    else:
                        prev = [th.results[p]["tok"] for p in th.order[:num] if p in th.results
                                and not th.results[p]["refused"] and _names_file(path, th.calls[p][1])]
                        raw = prev[-1] if prev else 0.0
                    break
            if not kind:
                saves.append(("refusal", f"{tool} refusal: saving not estimated", 0, 0.0))
                continue
            later = [p for p in th.order[num + 1:num + 9] if p in th.results and not th.results[p]["refused"]]
            if tool == "Bash" and path not in _shell_statements(str(inp.get("command", ""))):
                saves.append(("refusal", f"{kind} {path}: false refusal (named only in a here-document)", 0, 0.0))
                continue                                            # an older guard misread the command
            if any(th.calls[p][:2] == (tool, inp) for p in later):
                kept = 0.0                                          # Claude repeated the call: nothing kept out
            else:
                kept = max(0.0, raw - sum(th.results[p]["tok"] for p in later
                                          if _names_file(path, th.calls[p][1])))
            saves.append(("refusal", f"{kind} {path}: kept out {kept / 1000:.1f}k of {raw / 1000:.1f}k tok",
                          kept, th.carry(at, kept)))
            continue
        if tool != "Bash":
            continue
        m = TKIT_CALL_RE.search(str(inp.get("command", "")))
        if not m:
            continue
        sub = m.group(1)
        try:
            args = [a for a in shlex.split(m.group(2)) if not a.startswith("-")]
        except ValueError:
            args = m.group(2).split()
        raw = 0.0
        if sub in ("show", "outline", "info"):
            for a in args[:1] if sub == "show" else args:
                if (_in_project(a) or (None, ""))[1] not in whole_reads:   # read whole anyway: nothing saved
                    raw += _file_tokens(a, READ_MAX_TOKENS)
            label = f"{sub} {' '.join(args)[:50]}: instead of reading the file"
        elif sub == "find" and args:
            raw = _grep_tokens(args[0], grep_cache)
            label = f"find {args[0]}: instead of a Grep content search"
        elif sub == "run":
            for name, t in config()["targets"].items():
                if re.search(rf"(?m)^\W*{re.escape(name)}\b", res["text"]):
                    log = ROOT / ((state(name) or {}).get("log") or "-")
                    raw += min(log.stat().st_size / 3.5, BASH_MAX_TOKENS) if log.is_file() else 0.0
            label = f"run {' '.join(args)[:50]}: summary instead of the raw output"
        else:
            continue
        kept = max(0.0, raw - res["tok"])
        saves.append((sub if sub in ("run", "find") else "look-up", label, kept, th.carry(at, kept)))
    return costs, saves


_GREP_CACHE: dict = {}


def analyse_session(path: Path) -> dict:
    main = Thread(path)
    subs = []
    for f in sorted((path.with_suffix("") / "subagents").glob("agent-*.jsonl")):
        meta = read_json(f.with_name(f.name[:-len(".jsonl")] + ".meta.json"), {})
        subs.append(Thread(f, meta if isinstance(meta, dict) else {}))
    grep_cache = _GREP_CACHE
    costs, saves = _thread_items(main, grep_cache)
    if main.reqs:
        costs.insert(0, ("fixed", "CLAUDE.md block and subagent list in every request", _kit_block_tokens(),
                         main.carry(0, _kit_block_tokens(), keep=True)))
    for at, n in main.maps:
        costs.insert(1, ("fixed", "session-start map", n, main.carry(at, n)))
    kit = _kit_agents()
    for s in subs:
        c, sv = _thread_items(s, grep_cache)
        costs += c
        saves += sv
        kind = s.meta.get("agentType") or "?"
        call = main.calls.get(s.meta.get("toolUseId"))
        res = main.results.get(s.meta.get("toolUseId"))
        if kind not in kit or not call or not res:
            continue
        # the same work in the main conversation: its requests on the main context, its tool results kept there
        i, o, cr = main.price
        results = sum(r["tok"] for r in s.results.values())
        would = (len(s.reqs) * main.context(call[2]) * cr + s.sum_tokens("out") * o) / 1e6 + main.carry(res["at"], results)
        did = s.total() + main.carry(res["at"], res["tok"])
        saves.append(("subagent", f"{kind} ({s.model}, {len(s.reqs)} req): instead of the main conversation",
                      results - res["tok"], would - did))
    spent = main.total() + sum(s.total() for s in subs)
    cost, saved = sum(x[3] for x in costs), sum(x[3] for x in saves)
    return {"session": path.stem, "start": main.first, "end": main.last,
            "threads": [{"name": t.meta.get("agentType") or "main", "model": t.model, "requests": len(t.reqs),
                         "input": t.sum_tokens("in"), "cache_write": t.sum_tokens("w5") + t.sum_tokens("w1"),
                         "cache_read": t.sum_tokens("cr"), "output": t.sum_tokens("out"), "usd": round(t.total(), 4)}
                        for t in [main] + subs],
            "spent_usd": round(spent, 4), "toolkit_cost_usd": round(cost, 4), "saved_usd": round(saved, 4),
            "net_usd": round(saved - cost, 4), "compactions": len(main.bounds),
            "cost_items": [dict(zip(("kind", "label", "tokens", "usd"), (k, lb, round(t), round(u, 4))))
                           for k, lb, t, u in costs],
            "saving_items": [dict(zip(("kind", "label", "tokens", "usd"), (k, lb, round(t), round(u, 4))))
                             for k, lb, t, u in saves]}


def _m(n: float) -> str:
    return f"{n / 1e6:.2f}M" if n >= 1e6 else f"{n / 1e3:.1f}k" if n >= 1e3 else f"{n:.0f}"


def _usd(x: float) -> str:
    return f"-${-x:.2f}" if x < 0 else f"${x:.2f}"


def _grouped(items: list) -> list[tuple[str, int, float, float]]:
    g: dict = {}
    for it in items:
        n, t, u = g.get(it["kind"], (0, 0, 0.0))
        g[it["kind"]] = (n + 1, t + it["tokens"], u + it["usd"])
    return [(k, n, t, u) for k, (n, t, u) in g.items()]


def cmd_savings(args):
    opt = {a.split("=", 1)[0]: (a.split("=", 1)[1] if "=" in a else "") for a in args if a.startswith("-")}
    pos = [a for a in args if not a.startswith("-")]
    d = _session_dir(opt.get("--dir"))
    if pos and pos[0].endswith(".jsonl") and Path(pos[0]).is_file():
        files = [Path(pos[0])]
    else:
        files = sorted(d.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True) if d and d.is_dir() else []
        if pos:
            files = [f for f in files if f.stem.startswith(pos[0])]
    if not files:
        return print(f"no Claude Code transcripts found{f' for {pos[0]}' if pos else ''} in "
                     f"{d or '~/.claude/projects'} (--dir=PATH names the folder)") or 1
    if "--list" in opt:
        n = int(opt["--list"] or 10)
        print(f"{'session':<10}{'start':<18}{'req':>5}{'spent':>10}{'tkit cost':>11}{'saved (est.)':>14}{'net':>10}")
        for f in files[:n]:
            r = analyse_session(f)
            print(f"{r['session'][:8]:<10}{r['start'][:16].replace('T', ' '):<18}{r['threads'][0]['requests']:>5}"
                  f"{_usd(r['spent_usd']):>10}{_usd(r['toolkit_cost_usd']):>11}{_usd(r['saved_usd']):>14}"
                  f"{_usd(r['net_usd']):>10}")
        return 0
    r = analyse_session(files[0])
    if "--json" in opt:
        return print(json.dumps(r, indent=1))
    print(f"tkit savings · {config()['name']} · session {r['session'][:8]} · "
          f"{r['start'][:16].replace('T', ' ')} - {r['end'][11:16]}"
          + (f" · {r['compactions']} compaction(s)" if r["compactions"] else ""))
    print(f"Spent (measured, API prices): {_usd(r['spent_usd'])}")
    for t in r["threads"]:
        print(f"  {t['name']:<16} {t['model']:<20} {t['requests']:>4} req  cache read {_m(t['cache_read']):>6}  "
              f"cache write {_m(t['cache_write']):>6}  output {_m(t['output']):>6}  {_usd(t['usd']):>8}")
    verbose = "-v" in opt
    for title, items in ((f"Toolkit cost (measured): {_usd(r['toolkit_cost_usd'])}", r["cost_items"]),
                         (f"Toolkit savings (estimated by rule): {_usd(r['saved_usd'])}", r["saving_items"])):
        print(title)
        if verbose:
            for it in items:
                print(f"  {it['kind']:<10} {short(it['label'], 78):<78} {_m(it['tokens']):>6} tok {_usd(it['usd']):>8}")
        else:
            for k, n, t, u in _grouped(items):
                print(f"  {k:<10} {n:>3} x  {_m(t):>6} tok  {_usd(u):>8}")
    pct = f" ({r['net_usd'] / r['spent_usd'] * 100:+.1f}% of spent)" if r["spent_usd"] else ""
    print(f"Net: {_usd(r['net_usd'])}{pct}. Savings are estimates (README: tkit savings); -v lists every item.")
    return 0


HELP = """tkit - token-saving helpers for Claude Code (kleinnconrad-token-toolkit)

look-up (instead of reading whole files)
  map [--all]                     project map: files + purpose, docs, targets, recent commits
  outline FILE... [--all]         symbols / sections / headings with line ranges
  find NAME [--all]               where NAME is defined (+ its line) and used
  show FILE [SYMBOL|L10-40|heading|key.path]   just that piece, numbered
  impact FILE...                  which modules import it, which targets it feeds
  info FILE...                    summary of a file (artifacts, images, csv, notebooks, ...)
targets (builds, tests, renders, exports: .claude/tkit.toml [targets.NAME])
  run NAME...|affected|all [--force] [--no-deps] [--detach] [--timeout=S]
  status [-v]                     last result per target, what is stale and why
  log NAME [--tail=N|--head=N|--grep=RE]
  wait [JOB] [--max=S]            wait for a --detach run (<= 9 min per call)
  publish [NAME...] [--dry-run] [--prune] [--force]   copy outputs into the repo, only changed files
upkeep
  doctor                          what loads into every session, large files, hooks, agents
  coverage OLD NEW...             every sentence of OLD still present in NEW (CLAUDE.md splits)
  savings [SESSION] [-v] [--list[=N]] [--json] [--dir=PATH]   what a session cost and what tkit saved
                                  (reads Claude Code's transcripts; run it yourself: `! tkit savings`)
  init [--profile=cad] [--write] [--force]   guess a .claude/tkit.toml
  hook session-start|pre-tool|user-prompt     (called by Claude Code)
  statusline                      the status line: model, cost, context, $ per request (called by Claude Code)
workspace (a folder that holds several repositories with tkit, e.g. a Claude Code session with several repos)
  workspace install|uninstall [DIR]   hooks + `tkit` launcher in DIR that hand each call to the right repository
  workspace list [DIR]            the repositories with tkit in DIR
"""

COMMANDS = {"map": cmd_map, "outline": cmd_outline, "find": cmd_find, "show": cmd_show, "impact": cmd_impact,
            "info": cmd_info, "run": cmd_run, "status": cmd_status, "log": cmd_log, "wait": cmd_wait,
            "publish": cmd_publish, "doctor": cmd_doctor, "coverage": cmd_coverage, "init": cmd_init, "hook": cmd_hook,
            "workspace": cmd_workspace, "savings": cmd_savings, "statusline": cmd_statusline}


def main(argv: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(HELP)
        return 0
    if (argv[0] in ("hook", "statusline") or argv[:2] == ["workspace", "hook"]) and tomllib is None:
        return 0
    if tomllib is None:
        print("tkit needs Python 3.11 or newer (tomllib). Set TKIT_PYTHON to a newer interpreter.", file=sys.stderr)
        return 2
    if argv[0] == "--version":
        print(VERSION)
        return 0
    fn = COMMANDS.get(argv[0])
    if not fn:
        print(f"tkit: unknown command '{argv[0]}'\n\n{HELP}", file=sys.stderr)
        return 2
    try:
        rc = fn(argv[1:])
    except BrokenPipeError:
        return 0
    except KeyboardInterrupt:
        return 130
    return rc if isinstance(rc, int) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
