#!/usr/bin/env python3
"""Generate the engine reference (docs/reference/) from its JSON data (docs/reference/data/).

    python3 tools/gen_reference.py            # write the pages
    python3 tools/gen_reference.py --check    # report missing / dangling data, exit 1 on problems

Data layout and fields: docs/reference/SCHEMA.md. The pages are generated: edit the JSON.
Every page starts with a YAML front matter (title, kind, generated) so the folder can be fed to MkDocs, Docusaurus,
a wiki import or pandoc as is; docs/reference/index.json and access.csv hold the same data for other tools.
"""

import argparse
import csv
import io
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "docs" / "reference"
DATA = REF / "data"
SCENES = ROOT / "resources" / "scenes"

ACCESS_LABEL = {"read": "R", "write": "W", "readwrite": "RW"}


# ---------------------------------------------------------------- loading

def load_dir(sub):
    out = {}
    for f in sorted((DATA / sub).glob("*.json")):
        with open(f, encoding="utf-8") as fh:
            try:
                d = json.load(fh)
            except json.JSONDecodeError as e:
                sys.exit(f"{f}: {e}")
        d["_file"] = f.name
        out[d.get("name") or d.get("path") or f.stem] = d
    return out


def system_page(name):
    if name.startswith("pass:"):
        return "pass_" + name[5:]
    if name.startswith("renderer:"):
        return "renderer_" + name[9:]
    return name


def folder_page(path):
    return path.replace("/", "__")


def norm_access(a):
    a = (a or "").strip().lower().replace("-", "").replace("/", "").replace(" ", "")
    if a in ("rw", "readwrite"):
        return "readwrite"
    if a in ("w", "write"):
        return "write"
    return "read"


def merge_access(a, b):
    if a == b:
        return a
    return "readwrite"


# ---------------------------------------------------------------- scenes

def scene_usage():
    """name -> list of (scene file, lane, phase). Lanes: host.pre, host.post, world (template fixed lists)."""
    usage = defaultdict(list)
    includes = {}
    files = sorted(SCENES.rglob("*.json")) if SCENES.exists() else []
    for f in files:
        rel = f.relative_to(SCENES).as_posix()
        try:
            j = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        includes[rel] = [i if isinstance(i, str) else "" for i in j.get("include", [])] if isinstance(j, dict) else []

        def walk(node, lane):
            if isinstance(node, dict):
                for k, v in node.items():
                    nl = lane
                    if k == "pre":
                        nl = "host.pre"
                    elif k == "post":
                        nl = "host.post"
                    elif k in ("fixed", "replace", "add", "insert_after", "insert_before"):
                        nl = "world"
                    walk(v, nl)
            elif isinstance(node, list):
                for e in node:
                    nm = None
                    if isinstance(e, str):
                        nm = e
                    elif isinstance(e, dict) and isinstance(e.get("name"), str) and lane:
                        nm = e["name"]
                    if nm and lane and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(@[a-z]+)?", nm):
                        base, _, phase = nm.partition("@")
                        usage[base].append((rel, lane, phase or "every"))
                    walk(e, lane)

        walk(j, None)

    # scenes that include a common file, transitively
    def closure(rel, seen=None):
        seen = seen or set()
        for inc in includes.get(rel, []):
            if inc and inc not in seen:
                seen.add(inc)
                closure(inc, seen)
        return seen

    included_by = defaultdict(set)
    for rel in includes:
        if rel.endswith(".scene.json"):
            for inc in closure(rel):
                included_by[inc].add(rel)
    return usage, included_by


def scenes_of(name, usage, included_by):
    out = {}
    for rel, lane, phase in usage.get(name, []):
        targets = [rel] if rel.endswith(".scene.json") else sorted(included_by.get(rel, [])) or [rel]
        for t in targets:
            key = t.replace(".scene.json", "")
            out.setdefault(key, set()).add(lane + ("" if phase == "every" else "@" + phase))
    return out


# ---------------------------------------------------------------- markdown helpers

def esc(s):
    return str(s if s is not None else "").replace("|", "\\|").replace("\n", " ").strip()


def front(title, kind, extra=None):
    lines = ["---", f"title: \"{title}\"", f"kind: {kind}", "generated: tools/gen_reference.py"]
    for k, v in (extra or {}).items():
        lines.append(f"{k}: {json.dumps(v)}")
    lines.append("---\n")
    return "\n".join(lines)


def src_link(ref, up):
    """'src/a/b.cpp:12' -> markdown link relative to the page (up = path to the repo root)."""
    path, _, line = str(ref).partition(":")
    target = up + path + (f"#L{line}" if line.isdigit() else "")
    return f"[`{ref}`]({target})"


def doc_link(ref, up):
    """'docs/a.md', 'CLAUDE.md (Terrain)' or 'docs/a.md#part' -> link to the file, the whole reference as label."""
    path = str(ref).split(" ")[0]
    if path.startswith("docs/") and up.startswith("../"):  # stay inside docs/ (MkDocs resolves links there)
        return f"[{ref}]({up[3:]}{path[5:]})"
    return f"[{ref}]({up}{path})"


def bullets(items):
    return "".join(f"- {i}\n" for i in items) if items else "_None._\n"


# ---------------------------------------------------------------- pages

def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    old = path.read_text(encoding="utf-8") if path.exists() else None
    if old != text:
        path.write_text(text, encoding="utf-8")


def render_system(s, comps, usage, included_by):
    up = "../../../"
    name = s["name"]
    out = [front(name, s.get("kind", "system"), {"class": s.get("class", ""), "scope": s.get("scope", "")})]
    out.append(f"# {name}\n\n")
    out.append(f"{s.get('summary', '')}\n\n")
    meta = [("Kind", s.get("kind", "system")), ("Class", f"`{s.get('class', '')}`" if s.get("class") else ""),
            ("Scope", s.get("scope", "")), ("Needs renderer", "yes" if s.get("needs_renderer") else "no"),
            ("Sources", ", ".join(src_link(x, up) for x in s.get("sources", [])))]
    out.append("| | |\n|---|---|\n" + "".join(f"| {k} | {v} |\n" for k, v in meta if v) + "\n")

    if s.get("params"):
        out.append("## Parameters\n\nRead from the scene's `params` of the system.\n\n| Name | Type | Default | Description |\n|---|---|---|---|\n")
        for p in s["params"]:
            out.append(f"| `{esc(p.get('name'))}` | {esc(p.get('type'))} | {esc(p.get('default'))} | {esc(p.get('description'))} |\n")
        out.append("\n")

    out.append("## Functionality\n\n" + (s.get("functionality") or "_Not documented._") + "\n\n")
    lc = s.get("lifecycle") or {}
    if lc:
        out.append("## Lifecycle\n\n")
        for stage in ("constructor", "preinit", "init", "tick", "update", "record", "finish"):
            if lc.get(stage):
                out.append(f"### `{stage}`\n\n{lc[stage]}\n\n")
        for stage, txt in lc.items():
            if stage not in ("constructor", "preinit", "init", "tick", "update", "record", "finish") and txt:
                out.append(f"### `{stage}`\n\n{txt}\n\n")
    out.append("## Expected behaviour\n\n" + bullets(s.get("expected_behavior")) + "\n")
    if s.get("ordering"):
        out.append("## Ordering\n\n" + s["ordering"] + "\n\n")

    def table(rows, title):
        out.append(f"## {title}\n\n")
        if not rows:
            out.append("_None._\n\n")
            return
        out.append("| Type | Access | Operations | Notes |\n|---|---|---|---|\n")
        for c in rows:
            cn = c.get("name", "")
            link = f"[`{cn}`](../components/{cn}.md)" if cn in comps else f"`{cn}`"
            acc = norm_access(c.get("access"))
            out.append(f"| {link} | **{ACCESS_LABEL[acc]}** ({acc}) | {esc(', '.join(c.get('ops', [])))} | {esc(c.get('notes'))} |\n")
        out.append("\n")

    table(s.get("components"), "Components (read / write)")
    table(s.get("context"), "Context variables (read / write)")
    out.append("## Side effects\n\n" + bullets(s.get("side_effects")) + "\n")

    sc = scenes_of(name, usage, included_by)
    if sc:
        out.append("## Scenes\n\n| Scene | Lane |\n|---|---|\n")
        for k in sorted(sc):
            out.append(f"| `{k}` | {', '.join(sorted(sc[k]))} |\n")
        out.append("\n")
    if s.get("tests"):
        out.append("## Tests\n\n" + bullets(s["tests"]) + "\n")
    if s.get("docs"):
        out.append("## See also\n\n" + bullets([doc_link(d, up) for d in s["docs"]]) + "\n")
    return "".join(out)


def render_component(c, touches, systems):
    up = "../../../"
    name = c["name"]
    out = [front(name, c.get("kind", "component"), {"header": c.get("header", ""), "registered_as": c.get("registered_as", "")})]
    out.append(f"# {name}\n\n{c.get('summary', '')}\n\n")
    meta = [("Kind", c.get("kind", "component")), ("Header", src_link(c["header"], up) if c.get("header") else ""),
            ("Scene name", f"`{c['registered_as']}`" if c.get("registered_as") else "")]
    out.append("| | |\n|---|---|\n" + "".join(f"| {k} | {v} |\n" for k, v in meta if v) + "\n")
    if c.get("description"):
        out.append("## Description\n\n" + c["description"] + "\n\n")
    if c.get("fields"):
        out.append("## Fields\n\n| Field | Type | Default | Description |\n|---|---|---|---|\n")
        for f in c["fields"]:
            out.append(f"| `{esc(f.get('name'))}` | `{esc(f.get('type'))}` | {esc(f.get('default'))} | {esc(f.get('description'))} |\n")
        out.append("\n")
    if c.get("lifecycle"):
        out.append("## Lifecycle\n\n" + c["lifecycle"] + "\n\n")

    rows = touches.get(name, [])
    out.append("## Systems that touch it\n\n")
    if rows:
        summary = defaultdict(list)
        for sysname, ent in rows:
            summary[norm_access(ent.get("access"))].append(sysname)
        out.append("| | Systems |\n|---|---|\n")
        for acc in ("read", "write", "readwrite"):
            if summary[acc]:
                out.append(f"| **{ACCESS_LABEL[acc]}** {acc} | " + ", ".join(f"[{n}](../systems/{system_page(n)}.md)" for n in sorted(set(summary[acc]))) + " |\n")
        out.append("\n| System | Kind | Scope | Access | Operations | What it does with it |\n|---|---|---|---|---|---|\n")
        for sysname, ent in sorted(rows, key=lambda r: r[0]):
            s = systems[sysname]
            acc = norm_access(ent.get("access"))
            out.append(f"| [{sysname}](../systems/{system_page(sysname)}.md) | {s.get('kind', 'system')} | {esc(s.get('scope'))} | **{ACCESS_LABEL[acc]}** | "
                       f"{esc(', '.join(ent.get('ops', [])))} | {esc(ent.get('notes'))} |\n")
        out.append("\n## Side effects of those systems\n\n")
        for sysname in sorted({r[0] for r in rows}):
            fx = systems[sysname].get("side_effects") or []
            out.append(f"### [{sysname}](../systems/{system_page(sysname)}.md)\n\n" + bullets(fx) + "\n")
    else:
        out.append("_No system touches it directly._\n\n")
    if c.get("other_accessors"):
        out.append("## Other code that touches it\n\n| Where | Access | Notes |\n|---|---|---|\n")
        for o in c["other_accessors"]:
            acc = norm_access(o.get("access"))
            out.append(f"| {src_link(o.get('where', ''), up)} | **{ACCESS_LABEL[acc]}** | {esc(o.get('notes'))} |\n")
        out.append("\n")
    return "".join(out)


def render_folder(f, systems, comps, all_folders):
    path = f["path"]
    up = "../../../"
    out = [front(path, "folder")]
    out.append(f"# `{path}/`\n\n{f.get('summary', '')}\n\n")
    if f.get("details"):
        out.append("## How it fits together\n\n" + f["details"] + "\n\n")
    roles = {x.get("file"): x.get("role", "") for x in f.get("files", [])}
    disk = ROOT / path
    on_disk = sorted(p.name for p in disk.iterdir() if p.is_file()) if disk.is_dir() else []
    subdirs = sorted(p.name for p in disk.iterdir() if p.is_dir()) if disk.is_dir() else []
    out.append("## Files\n\n| File | Role |\n|---|---|\n")
    for name in on_disk or sorted(roles):
        out.append(f"| [`{name}`]({up}{path}/{name}) | {esc(roles.get(name, '_(not described)_'))} |\n")
    for name in sorted(set(roles) - set(on_disk)) if on_disk else []:
        out.append(f"| `{name}` | {esc(roles[name])} _(not on disk any more)_ |\n")
    out.append("\n")
    if subdirs:
        out.append("## Subfolders\n\n")
        for d in subdirs:
            sub = f"{path}/{d}"
            if sub in all_folders:
                out.append(f"- [`{d}/`]({folder_page(sub)}.md): {esc(all_folders[sub].get('summary', ''))[:200]}\n")
            else:
                out.append(f"- `{d}/`\n")
        out.append("\n")
    in_dir = lambda ref: str(ref).rsplit("/", 1)[0] == path if "/" in str(ref) else False
    sy = sorted(n for n, s in systems.items() if any(in_dir(str(x).partition(":")[0]) for x in s.get("sources", [])))
    if sy:
        out.append("## Systems implemented here\n\n" + "".join(f"- [{n}](../systems/{system_page(n)}.md): {esc(systems[n].get('summary'))}\n" for n in sy) + "\n")
    co = sorted(n for n, c in comps.items() if in_dir(str(c.get("header", "")).partition(":")[0]))
    if co:
        out.append("## Components and context types defined here\n\n" + "".join(f"- [`{n}`](../components/{n}.md) ({comps[n].get('kind', 'component')}): {esc(comps[n].get('summary'))}\n" for n in co) + "\n")
    return "".join(out)


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    systems = load_dir("systems")
    comps = load_dir("components")
    folders = load_dir("folders")
    usage, included_by = scene_usage()

    # inversion: type -> [(system, entry)], merging duplicate entries of one system
    touches = defaultdict(list)
    for sname, s in systems.items():
        for key in ("components", "context"):
            merged = {}
            for e in s.get(key) or []:
                n = e.get("name")
                if not n:
                    continue
                if n in merged:
                    m = merged[n]
                    m["access"] = merge_access(norm_access(m.get("access")), norm_access(e.get("access")))
                    m["ops"] = sorted(set(m.get("ops", [])) | set(e.get("ops", [])))
                    m["notes"] = "; ".join(x for x in (m.get("notes"), e.get("notes")) if x)
                else:
                    merged[n] = dict(e)
            s[key] = list(merged.values())
            for n, e in merged.items():
                touches[n].append((sname, e))

    problems = []
    registered = set()
    for f in (ROOT / "src").rglob("*.cpp"):
        registered |= set(re.findall(r'registerSystem\("([A-Za-z]+)"', f.read_text(encoding="utf-8", errors="ignore")))
    for n in sorted(registered - set(systems)):
        problems.append(f"system without data: {n}")
    for n in sorted(n for n in systems if systems[n].get("kind", "system") == "system" and n not in registered):
        problems.append(f"system data for an unregistered name: {n}")
    for n in sorted(set(touches) - set(comps)):
        problems.append(f"type touched by {', '.join(sorted({r[0] for r in touches[n]}))} without component data: {n}")
    src_dirs = sorted(p.relative_to(ROOT).as_posix() for p in [ROOT / "src", *(ROOT / "src").rglob("*")] if p.is_dir())
    for d in src_dirs:
        if d not in folders:
            problems.append(f"folder without data: {d}")

    if args.check:
        print("\n".join(problems) or "reference data complete")
        sys.exit(1 if problems else 0)

    # pages
    for sub in ("systems", "components", "folders"):
        (REF / sub).mkdir(parents=True, exist_ok=True)
    keep = set()
    for s in systems.values():
        p = REF / "systems" / f"{system_page(s['name'])}.md"
        write(p, render_system(s, comps, usage, included_by)); keep.add(p)
    for c in comps.values():
        p = REF / "components" / f"{c['name']}.md"
        write(p, render_component(c, touches, systems)); keep.add(p)
    for f in folders.values():
        p = REF / "folders" / f"{folder_page(f['path'])}.md"
        write(p, render_folder(f, systems, comps, folders)); keep.add(p)
    for sub in ("systems", "components", "folders"):
        for p in (REF / sub).glob("*.md"):
            if p not in keep:
                p.unlink()

    # access.csv
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["system", "system_kind", "scope", "type", "type_kind", "access", "ops", "notes"])
    for sname in sorted(systems):
        s = systems[sname]
        for key in ("components", "context"):
            for e in s.get(key) or []:
                w.writerow([sname, s.get("kind", "system"), s.get("scope", ""), e["name"], comps.get(e["name"], {}).get("kind", "context" if key == "context" else "component"),
                            norm_access(e.get("access")), " ".join(e.get("ops", [])), (e.get("notes") or "").replace("\n", " ")])
    write(REF / "access.csv", buf.getvalue())

    # index.json
    meta = json.loads((DATA / "meta.json").read_text()) if (DATA / "meta.json").exists() else {}
    strip = lambda d: {k: v for k, v in d.items() if not k.startswith("_")}
    index = {"meta": meta,
             "systems": {n: {**strip(s), "scenes": {k: sorted(v) for k, v in scenes_of(n, usage, included_by).items()}} for n, s in sorted(systems.items())},
             "components": {n: {**strip(c), "touched_by": [{"system": sn, "access": norm_access(e.get("access")), "ops": e.get("ops", [])} for sn, e in sorted(touches.get(n, []), key=lambda r: r[0])]}
                            for n, c in sorted(comps.items())},
             "folders": {n: strip(f) for n, f in sorted(folders.items())}}
    write(REF / "index.json", json.dumps(index, indent=1, ensure_ascii=False) + "\n")

    # README
    out = [front("Engine reference", "index")]
    out.append("# Engine reference\n\n"
               "Generated documentation of every system, render pass, component, context variable and source folder of the engine: "
               "what each does, and for every system the components and context variables it reads and writes, and its side effects. "
               "Each component page lists every system that touches it.\n\n"
               f"Checked against commit `{meta.get('commit', '?')}` ({meta.get('date', '?')}).\n\n"
               "- Pages: `systems/`, `components/`, `folders/` (Markdown with YAML front matter: MkDocs, Docusaurus, pandoc or a wiki import take them as they are)\n"
               "- [`index.json`](index.json): all of it as one JSON document; [`access.csv`](access.csv): the read / write table (system, type, access, operations)\n"
               "- Source of truth: `data/` (format in [SCHEMA.md](SCHEMA.md)). Regenerate with `python3 tools/gen_reference.py`, check coverage with `--check`\n"
               "- Export: `mkdocs build --strict` (site of all of `docs/` in `build/site`, `mkdocs.yml`; links out of `docs/` go to GitHub), "
               "`python3 tools/export_reference_docs.py` (this reference as one document: `build/docs/dynamical-reference.{md,html,docx}`, Pandoc)\n\n"
               "**Access**: **R** read, **W** write (creates, assigns, removes, destroys), **RW** both.\n\n"
               "## How systems run\n\n"
               "A scene (`resources/scenes/<name>.scene.json`) lists the systems by registry name in three lanes: `host.pre` (every frame after "
               "`renderer->prepare()`, in order), `host.post` (after them, before `renderer->render()`), and the `fixed` list of each world template, run at the world's fixed rate "
               "in its own registry (`Phase`: `Name@act` runs on the first tick of a decision window, `Name@observe` on the last). "
               "Scope `Host` systems may only be in the host lanes, `World` ones only in worlds, `Both` anywhere. "
               "Every system has `preinit`, `init` (once, in list order), `tick(dt)` and `finish`.\n\n")
    groups = defaultdict(list)
    for n, s in systems.items():
        groups[s.get("kind", "system")].append(n)
    titles = {"system": "Systems", "pass": "Render passes", "renderer": "Renderer code reading the registry"}
    for kind in ("system", "pass", "renderer"):
        if not groups[kind]:
            continue
        out.append(f"## {titles[kind]}\n\n| Name | Scope | Reads | Writes | Summary |\n|---|---|---|---|---|\n")
        for n in sorted(groups[kind], key=str.lower):
            s = systems[n]
            ents = (s.get("components") or []) + (s.get("context") or [])
            rd = sum(1 for e in ents if norm_access(e.get("access")) in ("read", "readwrite"))
            wr = sum(1 for e in ents if norm_access(e.get("access")) in ("write", "readwrite"))
            out.append(f"| [{n}](systems/{system_page(n)}.md) | {esc(s.get('scope'))} | {rd} | {wr} | {esc(s.get('summary'))} |\n")
        out.append("\n")
    ckinds = defaultdict(list)
    for n, c in comps.items():
        ckinds[c.get("kind", "component")].append(n)
    ctitles = {"component": "Components", "tag": "Tags", "context": "Context variables (`reg.ctx()`)", "event": "Events"}
    for kind in list(ctitles) + sorted(set(ckinds) - set(ctitles)):
        if not ckinds[kind]:
            continue
        out.append(f"## {ctitles.get(kind, kind)}\n\n| Type | Touched by (R / W / RW) | Summary |\n|---|---|---|\n")
        for n in sorted(ckinds[kind], key=str.lower):
            accs = [norm_access(e.get("access")) for _, e in touches.get(n, [])]
            cnt = f"{accs.count('read')} / {accs.count('write')} / {accs.count('readwrite')}"
            out.append(f"| [`{n}`](components/{n}.md) | {cnt} | {esc(comps[n].get('summary'))} |\n")
        out.append("\n")
    out.append("## Folders\n\n| Folder | Summary |\n|---|---|\n")
    for n in sorted(folders):
        out.append(f"| [`{n}/`](folders/{folder_page(n)}.md) | {esc(folders[n].get('summary'))} |\n")
    out.append("\n")
    if problems:
        out.append("## Gaps\n\nWhat the data does not cover yet (`--check`):\n\n" + bullets(f"`{p}`" for p in problems) + "\n")
    write(REF / "README.md", "".join(out))
    print(f"{len(systems)} systems, {len(comps)} types, {len(folders)} folders; {len(problems)} gaps")
    for p in problems:
        print("  " + p)


if __name__ == "__main__":
    main()
