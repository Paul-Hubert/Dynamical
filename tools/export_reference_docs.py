#!/usr/bin/env python3
"""Exports docs/reference as one document: Markdown, standalone HTML and DOCX (through Pandoc).

    python tools/export_reference_docs.py                 # build/docs/dynamical-reference.{md,html,docx}
    python tools/export_reference_docs.py --formats md    # only the Markdown (no Pandoc needed)

Order: README (the index), folders, systems, components. Every page becomes a section
whose id is `<part>-<page>`; links between pages become links to those sections, links out of docs/
point to the file on GitHub (--repo, --branch).
"""
import argparse, glob, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
REF = os.path.join(DOCS, "reference")
PARTS = [("folders", "Folders"), ("systems", "Systems, render passes and services"), ("components", "Components and context variables")]
LINK = re.compile(r"\]\(([^)\s#]+)(#[^)\s]*)?\)")
HEADING = re.compile(r"^(#{1,5}) ", re.M)


def section_id(path):
    rel = os.path.relpath(path, REF).replace(os.sep, "/")
    return re.sub(r"[^A-Za-z0-9_-]+", "-", rel[:-3] if rel.endswith(".md") else rel).strip("-").lower()


def pages(part):
    files = sorted(glob.glob(os.path.join(REF, part, "*.md")))
    index = os.path.join(REF, part, "index.md")
    return ([index] if index in files else []) + [f for f in files if f != index]


def convert(path, repo, branch, known):
    text = open(path, encoding="utf-8").read()
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)  # YAML front matter of the generated pages
    text = re.sub(r"<!--.*?-->\n?", "", text, flags=re.S)
    here = os.path.dirname(path)

    def fix(m):
        target, anchor = m.group(1), m.group(2) or ""
        if "://" in target or target.startswith("mailto:"):
            return m.group(0)
        full = os.path.normpath(os.path.join(here, target))
        if full in known:
            return f"](#{section_id(full)})"
        kind = "tree" if os.path.isdir(full) else "blob"
        return f"]({repo}/{kind}/{branch}/{os.path.relpath(full, ROOT).replace(os.sep, '/')}{anchor})"

    text = LINK.sub(fix, text)
    text = re.sub(r"\]\(#[^)\s]*\)", f"](#{section_id(path)})", text)  # in-page anchors: the page
    text = HEADING.sub(lambda m: "#" + m.group(1) + " ", text)  # a page is a level 2 section
    lines = text.strip().split("\n")
    for i, line in enumerate(lines):  # the page's title gets its id
        if line.startswith("## "):
            lines[i] = f"{line} {{#{section_id(path)}}}"
            break
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "build", "docs"))
    ap.add_argument("--formats", default="md,html,docx")
    ap.add_argument("--repo", default="https://github.com/Paul-Hubert/Dynamical")
    ap.add_argument("--branch", default="master")
    a = ap.parse_args()

    order = [os.path.join(REF, "README.md")] + [p for part, _ in PARTS for p in pages(part)]
    known = set(order)
    chunks = ["---\ntitle: Dynamical reference\nsubtitle: systems, components and folders\n---\n"]
    chunks.append(convert(order[0], a.repo, a.branch, known))
    for part, title in PARTS:
        chunks.append(f"# {title} {{#part-{part}}}")
        chunks += [convert(p, a.repo, a.branch, known) for p in pages(part)]
    os.makedirs(a.out, exist_ok=True)
    md = os.path.join(a.out, "dynamical-reference.md")
    open(md, "w", encoding="utf-8").write("\n\n".join(chunks) + "\n")
    print(md, f"({len(order)} pages)")

    formats = [f for f in a.formats.split(",") if f and f != "md"]
    if formats and not shutil.which("pandoc"):
        sys.exit("pandoc not found: only the Markdown was written")
    for f in formats:
        out = os.path.join(a.out, f"dynamical-reference.{f}")
        args = ["pandoc", md, "-f", "markdown", "-o", out, "--toc", "--toc-depth=2"]
        if f == "html":
            args += ["-s", "--embed-resources", "--metadata", "lang=en"]
        subprocess.run(args, check=True)
        print(out)


if __name__ == "__main__":
    main()
