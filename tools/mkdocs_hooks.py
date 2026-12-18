"""MkDocs hook (mkdocs.yml `hooks:`): links that leave docs/ (to src/, tests/, resources/, ...) point
to the file on GitHub in the built site, so that `mkdocs build --strict` passes and the pages read
the same on GitHub (relative links) and in the site (absolute ones)."""
import os
import re

LINK = re.compile(r"\]\(([^)\s#]+)(#[^)\s]*)?\)")


def on_page_markdown(markdown, page, config, files):
    docs = os.path.abspath(config["docs_dir"])
    root = os.path.dirname(docs)
    base = (config.get("repo_url") or "").rstrip("/")
    branch = os.environ.get("DOCS_BRANCH", "master")
    here = os.path.dirname(page.file.abs_src_path)

    def fix(m):
        target, anchor = m.group(1), m.group(2) or ""
        if "://" in target or target.startswith("mailto:") or not base:
            return m.group(0)
        path = os.path.normpath(os.path.join(here, target))
        if path == docs or path.startswith(docs + os.sep) or not path.startswith(root + os.sep):
            return m.group(0)
        kind = "tree" if os.path.isdir(path) else "blob"
        return f"]({base}/{kind}/{branch}/{os.path.relpath(path, root).replace(os.sep, '/')}{anchor})"

    return LINK.sub(fix, markdown)
