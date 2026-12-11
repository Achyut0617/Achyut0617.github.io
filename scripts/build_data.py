#!/usr/bin/env python3
"""Build the website's data from GitHub.

Reads config/site-config.json, collects every repository it allows, and writes:
  data/projects.json        one record per project card
  data/docs/<repo>.md       an AETHER-format document per project
  data/cache/<repo>.json    LLM output keyed by a hash of the repo's evidence

Sources
  --source github (default)  GitHub REST API. Uses GITHUB_TOKEN if set.
  --source local:<dir>       Local clones in <dir>/<repo>, for offline testing.

LLM
  If GEMINI_API_KEY is set, Gemini writes the specs and the AETHER doc.
  Otherwise a README mapper fills the same fields from the README alone.
  The LLM is called again for a repo only when its evidence hash changes.

Standard library only, so the GitHub Action needs no installs.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "site-config.json"
PROMPT = ROOT / "scripts" / "prompts" / "project_spec.md"
DATA = ROOT / "data"
DOCS = DATA / "docs"
CACHE = DATA / "cache"
PROMPT_VERSION = "aether-v1"

MANIFESTS = ["requirements.txt", "pyproject.toml", "package.json", "Cargo.toml",
             "pom.xml", "environment.yml", "setup.py", "go.mod", "Makefile",
             "app/src-tauri/Cargo.toml", "app/package.json", "engine/requirements.txt"]

EXT_LANG = {".py": "Python", ".ipynb": "Jupyter Notebook", ".js": "JavaScript", ".jsx": "JavaScript",
            ".ts": "TypeScript", ".tsx": "TypeScript", ".rs": "Rust", ".java": "Java", ".cu": "Cuda",
            ".cuh": "Cuda", ".cpp": "C++", ".c": "C", ".h": "C", ".html": "HTML", ".css": "CSS",
            ".sh": "Shell", ".go": "Go", ".kt": "Kotlin", ".dart": "Dart"}


def log(*a):
    print(*a, file=sys.stderr, flush=True)


# ---------------------------------------------------------------- sources

class GitHub:
    API = "https://api.github.com"
    TRANSIENT = (500, 502, 503, 504)
    RETRIES = 3
    BACKOFF = 2  # seconds; doubles each retry (2, 4, 8)

    def __init__(self, user: str):
        self.user = user
        self.token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

    def _req(self, path: str, accept: str = "application/vnd.github+json", raw: bool = False):
        url = path if path.startswith("http") else self.API + path
        req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "portfolio-builder",
                                                   "X-GitHub-Api-Version": "2022-11-28"})
        if self.token:
            req.add_header("Authorization", f"Bearer {self.token}")
        # GitHub's API sometimes answers 502/503/504 or drops the connection for a
        # moment; one such blip used to fail the whole refresh. Retry those a few
        # times with a short backoff before giving up.
        for attempt in range(self.RETRIES + 1):
            try:
                with urllib.request.urlopen(req, timeout=40) as r:
                    body = r.read()
                    return (body.decode("utf-8", "replace") if raw else json.loads(body)), dict(r.headers)
            except urllib.error.HTTPError as e:
                if e.code in (404, 409):  # missing file / empty repo
                    return None, {}
                if e.code not in self.TRANSIENT or attempt == self.RETRIES:
                    raise
                log(f"GitHub {e.code} on {url}, retrying ({attempt + 1}/{self.RETRIES})")
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                if attempt == self.RETRIES:
                    raise
                log(f"GitHub request failed on {url} ({e}), retrying ({attempt + 1}/{self.RETRIES})")
            time.sleep(self.BACKOFF * (2 ** attempt))

    def list_repos(self):
        repos, page = [], 1
        while True:
            data, _ = self._req(f"/users/{self.user}/repos?per_page=100&type=owner&page={page}")
            if not data:
                break
            repos += data
            if len(data) < 100:
                break
            page += 1
        return repos

    def details(self, repo: dict, cfg: dict) -> dict:
        name, branch = repo["name"], repo.get("default_branch") or "main"
        base = f"/repos/{self.user}/{name}"
        langs, _ = self._req(base + "/languages")
        readme, _ = self._req(base + "/readme", accept="application/vnd.github.raw", raw=True)
        tree, _ = self._req(f"{base}/git/trees/{branch}?recursive=1")
        paths = [t["path"] for t in (tree or {}).get("tree", []) if t.get("type") == "blob"]
        release, _ = self._req(base + "/releases/latest")
        commits, headers = self._req(base + "/commits?per_page=1")
        count = 0
        m = re.search(r'page=(\d+)>; rel="last"', headers.get("Link", "") or headers.get("link", ""))
        if m:
            count = int(m.group(1))
        elif commits:
            count = len(commits)
        recent, _ = self._req(base + f"/commits?per_page={cfg['card']['recent_commits']}")
        manifests = {}
        for mf in MANIFESTS:
            if mf in paths:
                txt, _ = self._req(f"{base}/contents/{mf}?ref={branch}",
                                   accept="application/vnd.github.raw", raw=True)
                if txt:
                    manifests[mf] = txt[:6000]
        return {
            "languages": langs or {},
            "readme": readme or "",
            "paths": paths,
            "manifests": manifests,
            "commit_count": count,
            "release": ({"tag": release.get("tag_name"), "name": release.get("name"),
                         "published_at": release.get("published_at"), "url": release.get("html_url")}
                        if release else None),
            "recent_commits": [{"message": (c["commit"]["message"] or "").splitlines()[0][:120],
                                "date": c["commit"]["author"]["date"], "url": c["html_url"],
                                "sha": c["sha"][:7]} for c in (recent or [])],
        }


class Local:
    """Read clones from a folder. Metadata the API would give is approximated."""

    def __init__(self, root: str, user: str):
        self.root, self.user = Path(root), user

    def list_repos(self):
        out = []
        for d in sorted(self.root.iterdir()):
            if (d / ".git").exists():
                out.append({"name": d.name, "fork": d.name in ("Resilio", "RTVAIN"), "description": "",
                            "html_url": f"https://github.com/{self.user}/{d.name}", "stargazers_count": 0,
                            "forks_count": 0, "topics": [], "homepage": "", "license": None,
                            "created_at": None, "pushed_at": None, "default_branch": "main"})
        return out

    def details(self, repo: dict, cfg: dict) -> dict:
        d = self.root / repo["name"]
        paths, langs = [], {}
        for p in d.rglob("*"):
            if ".git" in p.parts or not p.is_file():
                continue
            rel = p.relative_to(d).as_posix()
            paths.append(rel)
            lang = EXT_LANG.get(p.suffix.lower())
            if lang:
                try:
                    langs[lang] = langs.get(lang, 0) + p.stat().st_size
                except OSError:
                    pass
        readme = ""
        for cand in ("README.md", "readme.md", "README.MD", "README"):
            if (d / cand).exists():
                readme = (d / cand).read_text("utf-8", "replace")
                break
        manifests = {m: (d / m).read_text("utf-8", "replace")[:6000] for m in MANIFESTS if (d / m).is_file()}
        return {"languages": langs, "readme": readme, "paths": sorted(paths), "manifests": manifests,
                "commit_count": 0, "release": None, "recent_commits": []}


# ---------------------------------------------------------------- readme mapper (no LLM)

BADGE = re.compile(r"^\s*(<p[^>]*>|</p>|<img |\[!\[|!\[|<a |</a>|<br|<div|</div>|<details|</details|<summary|---\s*$)")
HEAD = re.compile(r"^(#{1,3})\s+(.*)$", re.M)

STAGES = [
    ("01 · Introduction", ["overview", "about", "introduction", "what it does", "what ", "description"]),
    ("02 · Motivation", ["problem", "why", "motivation"]),
    ("03 · First principles", ["concept", "principle", "background", "theory", "understanding"]),
    ("04 · Mechanism", ["how it works", "pipeline", "workflow", "flow", "core workflow", "execution"]),
    ("05 · Architecture", ["architecture", "structure", "design", "component", "layout"]),
    ("06 · Mathematics & key formulas", ["math", "formula", "metric", "algorithm", "cuda implementation", "scoring"]),
    ("07 · Diagram", []),
    ("08 · Implementation", ["implementation", "install", "setup", "quick start", "usage", "build", "run", "getting started", "technology", "tech stack"]),
    ("09 · Experiments & results", ["result", "evaluation", "benchmark", "test", "experiment", "output", "dataset"]),
    ("10 · Applications", ["application", "use case", "features", "capabilit"]),
    ("11 · Comparisons", ["comparison", " vs", "alternative"]),
    ("12 · Trade-offs & limitations", ["limitation", "known", "trade", "caveat", "scope", "security", "privacy"]),
    ("13 · Research & next steps", ["roadmap", "future", "next", "todo", "planned", "status"]),
    ("14 · Quick reference", []),
    ("15 · Checkpoint questions", []),
]


def clean_readme(md: str) -> str:
    lines = [ln for ln in md.splitlines() if not BADGE.match(ln)]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def sections(md: str):
    md = clean_readme(md)
    parts, last, title = [], 0, "_intro"
    for m in HEAD.finditer(md):
        parts.append((title, md[last:m.start()].strip()))
        title, last = m.group(2), m.end()
    parts.append((title, md[last:].strip()))
    return [(re.sub(r"[^\w\s&/().,'-]", "", t).strip(), body) for t, body in parts if body]


def first_paragraph(md: str) -> str:
    for title, body in sections(md):
        if re.search(r"table of contents|contents", title, re.I):
            continue
        for para in re.split(r"\n\s*\n", body):
            p = para.strip()
            if p and not p.startswith(("```", "|", "-", "*", ">", "<", "[")) and len(p) > 60:
                return re.sub(r"\s+", " ", re.sub(r"[*_`]", "", p))
    return ""


def sentences(text: str, n: int) -> str:
    s = re.split(r"(?<=[.!?])\s+", text)
    return " ".join(s[:n]).strip()


def find_pipeline(md: str):
    for line in md.splitlines():
        if line.count("→") >= 2 or line.count("->") >= 2:
            raw = re.split(r"\s*(?:→|->)\s*", re.sub(r"[`*]", "", line.strip()))
            steps = [s.strip(" .") for s in raw if 1 < len(s.strip()) < 40]
            if 3 <= len(steps) <= 11:
                return steps
    return []


def deps_from_manifests(manifests: dict) -> list:
    names = []
    for fname, txt in manifests.items():
        if fname.endswith("requirements.txt"):
            for ln in txt.splitlines():
                ln = ln.split("#")[0].strip()
                if ln and not ln.startswith("-"):
                    names.append(re.split(r"[<>=~!\[; ]", ln)[0])
        elif fname.endswith("package.json"):
            try:
                pj = json.loads(txt)
                names += list((pj.get("dependencies") or {}).keys())
            except json.JSONDecodeError:
                pass
        elif fname.endswith("pyproject.toml"):
            m = re.search(r"dependencies\s*=\s*\[(.*?)\]", txt, re.S)
            if m:
                names += [re.split(r"[<>=~!\[; ]", d.strip().strip("'\""))[0]
                          for d in m.group(1).split(",") if d.strip().strip("'\"")]
        elif fname.endswith("Cargo.toml"):
            m = re.search(r"\[dependencies\](.*?)(\n\[|$)", txt, re.S)
            if m:
                names += [ln.split("=")[0].strip() for ln in m.group(1).splitlines() if "=" in ln]
        elif fname == "pom.xml":
            names += re.findall(r"<artifactId>(spring-boot-starter-[\w-]+)</artifactId>", txt)
    seen, out = set(), []
    for n in names:
        if n and n.lower() not in seen:
            seen.add(n.lower())
            out.append(n)
    return out


def lang_split(langs: dict):
    total = sum(langs.values()) or 1
    return [{"name": k, "pct": round(100 * v / total, 1)} for k, v in
            sorted(langs.items(), key=lambda kv: -kv[1]) if 100 * v / total >= 0.5]


def mapper(repo: dict, det: dict, facts: list, cfg: dict) -> dict:
    md = det["readme"]
    intro = first_paragraph(md)
    desc = (repo.get("description") or "").strip()
    if desc.lower() in ("", "for personal uses", "for personal use"):
        desc = ""
    tagline = desc or sentences(intro, 1)
    if len(tagline) > 110:
        tagline = tagline[:107].rsplit(" ", 1)[0] + "…"
    pipeline = find_pipeline(md)[: cfg["card"]["max_pipeline_steps"]]
    deps = deps_from_manifests(det["manifests"])
    langs = lang_split(det["languages"])
    specs = []
    if langs:
        specs.append({"label": "Main language", "value": f"{langs[0]['name']} ({langs[0]['pct']}%)", "source": "metadata"})
    specs.append({"label": "Files", "value": str(len(det["paths"])), "source": "tree"})
    tests = [p for p in det["paths"] if re.search(r"(^|/)tests?/|test_.*\.py$|\.test\.[jt]sx?$", p)]
    if tests:
        specs.append({"label": "Test files", "value": str(len(tests)), "source": "tree"})
    if any(p.startswith(".github/workflows/") for p in det["paths"]):
        specs.append({"label": "CI", "value": "GitHub Actions", "source": "tree"})
    if any(p.lower().endswith(("dockerfile", "docker-compose.yml")) for p in det["paths"]):
        specs.append({"label": "Containers", "value": "Docker", "source": "tree"})
    if det["manifests"]:
        specs.append({"label": "Dependency files", "value": ", ".join(sorted(det["manifests"])), "source": "manifest"})
    if det.get("release"):
        specs.insert(0, {"label": "Latest release", "value": det["release"]["tag"], "source": "metadata"})
    metrics = []
    for f in facts:
        if re.search(r"\d", f):
            metrics.append({"label": "", "value": f})
    status = "shipped" if det.get("release") else "active"
    return {
        "tagline": tagline,
        "summary": sentences(intro, 3) or desc,
        "problem": "",
        "pipeline": pipeline,
        "specs": specs,
        "metrics": metrics,
        "stack": ([l["name"] for l in langs[:3]] + deps)[: cfg["card"]["max_stack"]],
        "hardware": None,
        "status": status,
        "aether_markdown": mapper_doc(repo, det, tagline, pipeline, deps, langs, facts),
        "generated_by": "readme-mapper",
    }


def mapper_doc(repo, det, tagline, pipeline, deps, langs, facts) -> str:
    secs = sections(det["readme"])
    used, buckets = set(), {s[0]: [] for s in STAGES}
    for i, (title, body) in enumerate(secs):
        if re.search(r"table of contents|^contents$|license|contributing|acknowledg|author|contact", title, re.I):
            used.add(i)
            continue
        t = (" " + title.lower()) if title != "_intro" else " overview"
        for stage, keys in STAGES:
            if any(k in t for k in keys):
                buckets[stage].append((title, body))
                used.add(i)
                break
    leftovers = [secs[i] for i in range(len(secs)) if i not in used]
    buckets["04 · Mechanism"] += leftovers

    out = [f"# {repo['name']}", f"*{tagline}*" if tagline else "",
           "> This document was assembled automatically from the repository README. "
           "It is rewritten in full AETHER depth on the next sync with the LLM.", ""]
    if facts:
        out += ["**Verified facts**", ""] + [f"- {f}" for f in facts] + [""]
    for stage, _ in STAGES:
        out.append(f"## {stage}")
        if stage == "07 · Diagram":
            nodes = pipeline or sorted({p.split("/")[0] for p in det["paths"] if "/" in p and not p.startswith(".")})[:8]
            if nodes:
                out.append("```mermaid\nflowchart LR")
                for i, n in enumerate(nodes):
                    label = re.sub(r'["\[\]{}()]', "", n)[:40]
                    out.append(f'  n{i}["{label}"]' + (f" --> n{i+1}" if i + 1 < len(nodes) and pipeline else ""))
                out.append("```")
                if not pipeline:
                    out.append("Top-level folders of the repository.")
            else:
                out.append("_No diagram yet._")
        elif stage == "14 · Quick reference":
            cmds = re.findall(r"```(?:bash|sh|shell|powershell)?\n(.*?)```", det["readme"], re.S)
            rows = [f"| Stack | {', '.join([l['name'] for l in langs[:4]] + deps[:8]) or '—'} |",
                    f"| Files | {len(det['paths'])} |"]
            if det.get("commit_count"):
                rows.append(f"| Commits | {det['commit_count']} |")
            out += ["| Item | Value |", "|---|---|"] + rows
            if cmds:
                out += ["", "Run:", "```bash", cmds[0].strip()[:600], "```"]
        elif stage == "15 · Checkpoint questions":
            out.append("_Generated with the full AETHER pass._")
        elif buckets[stage]:
            for title, body in buckets[stage]:
                if title != "_intro":
                    out.append(f"### {title}")
                out.append(body.strip())
        else:
            out.append("_Not covered in the README yet._")
        out.append("")
    return "\n".join(out)


# ---------------------------------------------------------------- gemini

RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "tagline": {"type": "STRING"},
        "category": {"type": "STRING"},
        "summary": {"type": "STRING"},
        "problem": {"type": "STRING"},
        "pipeline": {"type": "ARRAY", "items": {"type": "STRING"}},
        "specs": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
            "label": {"type": "STRING"}, "value": {"type": "STRING"}, "source": {"type": "STRING"}},
            "required": ["label", "value", "source"]}},
        "metrics": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
            "label": {"type": "STRING"}, "value": {"type": "STRING"}}, "required": ["label", "value"]}},
        "stack": {"type": "ARRAY", "items": {"type": "STRING"}},
        "hardware": {"type": "STRING", "nullable": True},
        "status": {"type": "STRING", "enum": ["shipped", "active", "prototype", "archived"]},
        "aether_markdown": {"type": "STRING"},
    },
    "required": ["tagline", "category", "summary", "pipeline", "specs", "metrics", "stack", "status", "aether_markdown"],
}


class Gemini:
    BASE = "https://generativelanguage.googleapis.com/v1beta"
    name = "gemini"

    def __init__(self, key: str, llm_cfg: dict):
        self.key, self.cfg = key, llm_cfg
        self.model = self._pick_model()
        log(f"[gemini] using model {self.model}")

    def _call(self, url, payload=None):
        req = urllib.request.Request(url, data=json.dumps(payload).encode() if payload else None,
                                     headers={"Content-Type": "application/json", "x-goog-api-key": self.key})
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.loads(r.read())

    def _pick_model(self) -> str:
        names, token = [], ""
        while True:
            data = self._call(f"{self.BASE}/models?pageSize=200" + (f"&pageToken={token}" if token else ""))
            for m in data.get("models", []):
                if "generateContent" in m.get("supportedGenerationMethods", []):
                    names.append(m["name"].split("/", 1)[1])
            token = data.get("nextPageToken")
            if not token:
                break
        for pref in self.cfg["preferred_models"]:
            if pref in names:
                return pref
        flash = sorted([n for n in names if "flash" in n and "image" not in n and "tts" not in n
                        and "audio" not in n and "live" not in n], reverse=True)
        if not flash:
            raise RuntimeError("No Gemini Flash model available to this key")
        return flash[0]

    def generate(self, prompt: str, evidence: str) -> dict:
        payload = {
            "systemInstruction": {"parts": [{"text": prompt}]},
            "contents": [{"role": "user", "parts": [{"text": evidence}]}],
            "generationConfig": {"temperature": self.cfg["temperature"],
                                 "responseMimeType": "application/json",
                                 "responseSchema": RESPONSE_SCHEMA,
                                 "maxOutputTokens": 16384},
        }
        url = f"{self.BASE}/models/{self.model}:generateContent"
        for attempt in range(4):
            try:
                res = self._call(url, payload)
                text = "".join(p.get("text", "") for p in res["candidates"][0]["content"]["parts"])
                return json.loads(text)
            except urllib.error.HTTPError as e:
                if e.code in (429, 500, 503) and attempt < 3:
                    wait = 30 * (attempt + 1)
                    log(f"[gemini] HTTP {e.code}, retrying in {wait}s")
                    time.sleep(wait)
                    continue
                raise
            except (KeyError, json.JSONDecodeError) as e:
                if attempt < 3:
                    log(f"[gemini] bad response ({e}), retrying")
                    time.sleep(10)
                    continue
                raise
        raise RuntimeError("unreachable")


AETHER_HEADINGS = [s for s, _ in STAGES]


def missing_stages(md: str) -> list:
    found = {re.sub(r"\s+", " ", h.strip()) for h in re.findall(r"^##\s+(.+)$", md or "", re.M)}
    return [h for h in AETHER_HEADINGS if h not in found]


def numbers_in(text: str) -> set:
    return {n.replace(",", "") for n in re.findall(r"\d[\d,]*\.?\d*", text or "")}


def drop_unsupported_numbers(info: dict, evidence: str) -> dict:
    """Remove metrics and specs whose numbers do not appear anywhere in the evidence."""
    known = numbers_in(evidence)

    def ok(item):
        nums = numbers_in(item.get("value", ""))
        return all(n.rstrip(".") in known or n.rstrip(".").rstrip("0").rstrip(".") in known for n in nums)

    for key in ("metrics", "specs"):
        kept = [m for m in info.get(key) or [] if ok(m)]
        if len(kept) != len(info.get(key) or []):
            log(f"[guard] dropped {len(info.get(key) or []) - len(kept)} unsupported {key}")
        info[key] = kept
    return info


def generate_checked(gem, prompt: str, evidence: str) -> dict:
    """Ask Gemini, and ask once more if the AETHER doc skips any of the 15 stages."""
    info = gem.generate(prompt, evidence)
    gaps = missing_stages(info.get("aether_markdown", ""))
    if gaps:
        log(f"[gemini] doc missing {len(gaps)} stage(s); asking again")
        info = gem.generate(prompt, evidence + "\n\nYOUR PREVIOUS ANSWER WAS MISSING THESE AETHER STAGES. "
                            "Include every one of the 15 level-2 headings exactly as written:\n" + "\n".join(gaps))
    return drop_unsupported_numbers(info, evidence)


def evidence_text(repo, det, facts, llm_cfg) -> str:
    meta = {k: repo.get(k) for k in ("name", "description", "stargazers_count", "forks_count",
                                     "created_at", "pushed_at", "topics", "homepage")}
    meta.update({"languages_bytes": det["languages"], "commit_count": det["commit_count"],
                 "latest_release": det["release"], "fork": repo.get("fork")})
    tree = det["paths"][: llm_cfg["max_tree_paths"]]
    mani = "\n\n".join(f"--- {k} ---\n{v}" for k, v in det["manifests"].items())
    return ("REPO METADATA:\n" + json.dumps(meta, indent=1) +
            "\n\nVERIFIED FACTS:\n" + ("\n".join(f"- {f}" for f in facts) or "(none)") +
            "\n\nFILE TREE (" + str(len(det["paths"])) + " files):\n" + "\n".join(tree) +
            "\n\nMANIFESTS:\n" + (mani or "(none)") +
            "\n\nREADME:\n" + det["readme"][: llm_cfg["max_readme_chars"]])


# ---------------------------------------------------------------- OpenAI-compatible providers (GitHub Models, Groq)

def split_prompt(prompt: str):
    """Split project_spec.md into shared rules, the AETHER section, and build two system prompts."""
    head, rest = prompt.split("## AETHER document", 1)
    aether = "## AETHER document" + rest.split("## Output", 1)[0]
    spec_system = head + """
## Output
Return only one JSON object with these keys and nothing else:
{"tagline": str, "category": str, "summary": str, "problem": str, "pipeline": [str],
 "specs": [{"label": str, "value": str, "source": str}], "metrics": [{"label": str, "value": str}],
 "stack": [str], "hardware": str or null, "status": "shipped|active|prototype|archived"}
"""
    doc_system = head + aether + "\nReturn only Markdown, no JSON and no code fence around the whole answer."
    return spec_system, doc_system


class ChatLLM:
    """Small client for OpenAI-style /chat/completions endpoints.

    Used for Groq's free plan. Free plans have small per-minute token limits, so each
    project uses three short requests instead of one long one: the card JSON,
    AETHER stages 01-08, and stages 09-15.
    """

    def __init__(self, name: str, url: str, token: str, models: list, cfg: dict, catalog: str | None = None):
        self.name, self.url, self.token, self.cfg = name, url, token, cfg
        self.models = self._available(models, catalog) if catalog else list(models)
        if not self.models:
            raise RuntimeError(f"no usable {name} model")
        self.model = self.models[0]
        self.calls = 0
        log(f"[{name}] using model {self.model} (fallbacks: {', '.join(self.models[1:]) or 'none'})")

    def _http(self, url, payload=None):
        headers = {"Content-Type": "application/json", "Accept": "application/json",
                   "Authorization": f"Bearer {self.token}", "User-Agent": "portfolio-builder"}
        req = urllib.request.Request(url, data=json.dumps(payload).encode() if payload is not None else None,
                                     headers=headers, method="POST" if payload is not None else "GET")
        with urllib.request.urlopen(req, timeout=180) as r:
            raw = r.read()
            if r.headers.get("Content-Encoding") == "gzip":
                import gzip
                raw = gzip.decompress(raw)
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                raise RuntimeError(f"HTTP {r.status} {r.headers.get('Content-Type')} non-JSON body: {raw[:200]!r}")

    def _available(self, preferred, catalog):
        try:
            data = self._http(catalog)
            ids = {m.get("id") for m in (data if isinstance(data, list) else data.get("data", []))}
            ok = [m for m in preferred if m in ids]
            return ok or list(preferred)
        except Exception as e:
            log(f"[{self.name}] catalog unavailable ({e}); trying preferred models directly")
            return list(preferred)

    def chat(self, system: str, user: str, want_json: bool, max_tokens: int) -> str:
        last = None
        for model in list(self.models):
            body = {"model": model, "temperature": self.cfg["temperature"], "max_tokens": max_tokens,
                    "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
            if want_json:
                body["response_format"] = {"type": "json_object"}
            for attempt in range(3):
                try:
                    if self.calls:
                        time.sleep(self.cfg["seconds_between_calls"])
                    self.calls += 1
                    res = self._http(self.url, body)
                    self.model = model
                    return res["choices"][0]["message"]["content"]
                except urllib.error.HTTPError as e:
                    detail = e.read().decode("utf-8", "replace")[:300]
                    last = f"HTTP {e.code} {detail}"
                    retry_after = int(e.headers.get("Retry-After") or 0)
                    if e.code == 429 and retry_after and retry_after <= 90:
                        log(f"[{self.name}] {model} rate limited, waiting {retry_after}s")
                        time.sleep(retry_after + 1)
                        continue
                    if e.code in (500, 502, 503) and attempt < 2:
                        time.sleep(20)
                        continue
                    log(f"[{self.name}] {model}: {last}; trying the next model")
                    break
        raise RuntimeError(last or "all models failed")

    def generate(self, prompt: str, evidence: str) -> dict:
        spec_system, doc_system = split_prompt(prompt)
        ev = evidence[: self.cfg.get("max_evidence_chars", 16000)]
        raw = self.chat(spec_system, ev, want_json=True, max_tokens=1800)
        raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()
        info = json.loads(raw)
        part1 = self.chat(doc_system, ev + "\n\nWRITE NOW: the level-1 title, the italic tagline line, "
                          "then AETHER stages 01 to 08 only.", want_json=False, max_tokens=self.cfg.get("max_output_tokens", 3800))
        part2 = self.chat(doc_system, ev + "\n\nWRITE NOW: AETHER stages 09 to 15 only. "
                          "No title, start directly with '## 09 · Experiments & results'.", want_json=False, max_tokens=self.cfg.get("max_output_tokens", 3800))
        strip = lambda t: re.sub(r"^```(?:markdown|md)?\s*\n|\n```\s*$", "", t.strip())
        info["aether_markdown"] = strip(part1) + "\n\n" + strip(part2)
        return info


def make_llm(cfg: dict):
    """Pick the first provider in llm.providers that has credentials and a usable model."""
    l = cfg["llm"]
    for prov in l.get("providers", ["gemini"]):
        try:
            if prov == "groq" and os.environ.get("GROQ_API_KEY", "").strip():
                g = {**l, **l.get("groq", {})}
                return ChatLLM("groq", "https://api.groq.com/openai/v1/chat/completions",
                               os.environ["GROQ_API_KEY"].strip(), g["models"], g)
            if prov == "gemini" and os.environ.get(l["api_key_secret"]):
                return Gemini(os.environ[l["api_key_secret"]].strip(), l)
        except Exception as e:  # never fail the whole build over the LLM
            log(f"[{prov}] disabled: {e}")
    return None


# ---------------------------------------------------------------- main

def pretty(name: str) -> str:
    words = re.sub(r"[-_]+", " ", re.sub(r"-v\d+$", "", name)).split()
    return " ".join(w if any(ch.isupper() for ch in w) else w.capitalize() for w in words)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="github")
    ap.add_argument("--force-llm", action="store_true", help="ignore the cache")
    args = ap.parse_args()

    cfg = json.loads(CONFIG.read_text())
    user = cfg["github_user"]
    src = Local(args.source.split(":", 1)[1], user) if args.source.startswith("local:") else GitHub(user)
    DOCS.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)

    gem = make_llm(cfg)
    key = gem is not None
    prompt = PROMPT.read_text().replace("{{CATEGORIES}}", ", ".join(cfg["categories"]))

    rc = cfg["repos"]
    excl = {x.lower() for x in rc["exclude"]}
    forks = {x.lower() for x in rc["include_forks"]}
    repos = [r for r in src.list_repos()
             if r["name"].lower() not in excl and (not r.get("fork") or r["name"].lower() in forks)
             and not r.get("archived") and not r.get("private")]

    featured = [f.lower() for f in cfg["featured"]]
    projects, llm_calls = [], 0
    for repo in repos:
        name = repo["name"]
        log(f"[repo] {name}")
        det = src.details(repo, cfg)
        facts = cfg["facts"].get(name, [])
        ev = evidence_text(repo, det, facts, cfg["llm"])
        ev_hash = hashlib.sha256((PROMPT_VERSION + prompt + ev).encode()).hexdigest()[:16]
        cache_file = CACHE / f"{name}.json"
        cached = json.loads(cache_file.read_text()) if cache_file.exists() else None

        info = None
        if cached and cached.get("hash") == ev_hash and not args.force_llm and \
                (cached.get("generated_by") != "readme-mapper" or not gem):
            info = cached["info"]
        elif gem and llm_calls >= getattr(gem, "cfg", cfg["llm"]).get("max_projects_per_run", 14):
            log(f"[llm] call budget reached; {name} keeps its previous doc until the next run")
            info = cached["info"] if cached else None
        elif gem:
            try:
                if llm_calls and not isinstance(gem, ChatLLM):
                    time.sleep(cfg["llm"]["seconds_between_calls"])
                info = generate_checked(gem, prompt, ev)
                info["generated_by"] = f"{getattr(gem, 'name', 'gemini')}:{gem.model}"
                llm_calls += 1
            except Exception as e:
                log(f"[llm] {name} failed: {e}; keeping previous or mapper output")
                info = cached["info"] if cached else None
        if info is None:
            info = mapper(repo, det, facts, cfg)
        info = dict(info)
        cache_file.write_text(json.dumps({"hash": ev_hash, "generated_by": info.get("generated_by"),
                                          "info": info}, indent=1, ensure_ascii=False))

        doc_md = info.pop("aether_markdown", "") or ""
        info = {**info, **{k: v for k, v in cfg.get("pinned", {}).get(name, {}).items()}}
        (DOCS / f"{name}.md").write_text(doc_md, encoding="utf-8")

        cat = cfg["category_overrides"].get(name) or info.get("category")
        if cat not in cfg["categories"]:
            cat = "ai"
        c = cfg["card"]
        projects.append({
            "name": name,
            "title": cfg.get("titles", {}).get(name) or pretty(name),
            "url": repo.get("html_url") or f"https://github.com/{user}/{name}",
            "homepage": repo.get("homepage") or None,
            "fork": bool(repo.get("fork")),
            "featured": name.lower() in featured,
            "category": cat,
            "tagline": info.get("tagline", ""),
            "summary": info.get("summary", ""),
            "problem": info.get("problem", ""),
            "pipeline": (info.get("pipeline") or [])[: c["max_pipeline_steps"]],
            "specs": (info.get("specs") or [])[: c["max_specs"]],
            "metrics": (info.get("metrics") or [])[: c["max_metrics"]],
            "stack": (info.get("stack") or [])[: c["max_stack"]],
            "hardware": info.get("hardware"),
            "status": info.get("status") or "active",
            "facts": facts,
            "languages": lang_split(det["languages"]),
            "stars": repo.get("stargazers_count", 0),
            "forks": repo.get("forks_count", 0),
            "commits": det["commit_count"],
            "files": len(det["paths"]),
            "release": det["release"],
            "created_at": repo.get("created_at"),
            "pushed_at": repo.get("pushed_at"),
            "recent_commits": det["recent_commits"],
            "doc": f"data/docs/{name}.md",
            "generated_by": info.get("generated_by", "readme-mapper"),
        })

    def sort_key(p):
        f = featured.index(p["name"].lower()) if p["featured"] else 999
        return (f, -(dt.datetime.fromisoformat(p["pushed_at"].replace("Z", "+00:00")).timestamp()
                     if p["pushed_at"] else 0))
    projects.sort(key=sort_key)

    activity = sorted(({"repo": p["name"], **c} for p in projects for c in p["recent_commits"]),
                      key=lambda x: x["date"], reverse=True)[:12]
    out = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "user": user,
        "categories": cfg["categories"],
        "card_fields": cfg["card"]["fields"],
        "show_new_repos_automatically": rc["show_new_repos_automatically"],
        "known_excluded": rc["exclude"],
        "included_forks": rc["include_forks"],
        "llm": f"{getattr(gem, 'name', 'gemini')}:{gem.model}" if gem else None,
        "totals": {"projects": len(projects), "commits": sum(p["commits"] for p in projects),
                   "stars": sum(p["stars"] for p in projects)},
        "activity": activity,
        "projects": projects,
    }
    (DATA / "projects.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    log(f"[done] {len(projects)} projects, {llm_calls} written by the LLM")
    write_summary(out, llm_calls, key_present=bool(key))
    write_sitemap(out)


def write_sitemap(out: dict):
    site = f"https://{out['user'].lower()}.github.io/"
    day = out["generated_at"][:10]
    urls = [site] + [f"{site}project.html?p={p['name']}" for p in out["projects"]]
    body = "".join(f"  <url><loc>{u}</loc><lastmod>{day}</lastmod></url>\n" for u in urls)
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      f"{body}</urlset>\n", encoding="utf-8")


def write_summary(out: dict, llm_calls: int, key_present: bool):
    """Write a table to the GitHub Actions run page, if running in Actions."""
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not path:
        return
    llm = out["llm"] or "off (add a free GROQ_API_KEY repository secret to turn it on)"
    lines = [f"### Portfolio data refresh", "",
             f"- Projects: **{out['totals']['projects']}** · commits: **{out['totals']['commits']}**",
             f"- LLM: **{llm}** · projects written this run: **{llm_calls}**", "",
             "| Project | Category | Commits | Last push | Doc written by |", "|---|---|---|---|---|"]
    for p in out["projects"]:
        lines.append(f"| [{p['title']}]({p['url']}) | {p['category']} | {p['commits']} | "
                     f"{(p['pushed_at'] or '')[:10]} | {p['generated_by']} |")
    with open(path, "a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
