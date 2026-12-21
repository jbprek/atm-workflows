"""Writes a repository's Markdown docs into a clone of its wiki: wiki_pages.py <repo> <home file> <wiki>."""
import os
import pathlib
import re
import sys

repo, home, wiki = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3])

# file in the repository -> page name
pages = {home: "Home"}
for doc in sorted((repo / "docs").glob("*.md")):
    path = doc.relative_to(repo).as_posix()
    if path != home:
        pages[path] = "Home" if doc.name == "README.md" else doc.stem

# Pages written by an earlier run, but no longer in docs/, are removed
for old in wiki.glob("*.md"):
    old.unlink()

SOURCE = f"https://github.com/{os.environ.get('GITHUB_REPOSITORY', 'owner/repo')}/blob/main"
LINK = re.compile(r"\]\((?!https?:|#|mailto:)([^)#\s]+\.md)(#[^)]*)?\)")

for path, page in pages.items():
    base = pathlib.PurePosixPath(path).parent

    def to_wiki(match, base=base):
        target = (base / match.group(1)).as_posix()
        target = re.sub(r"(^|/)[^/]+/\.\./", r"\1", target)
        name = pages.get(target)
        if name is None:  # a file outside the docs, such as CLAUDE.md: link to it in the repository
            return f"]({SOURCE}/{target}{match.group(2) or ''})"
        return f"]({name}{match.group(2) or ''})"

    text = LINK.sub(to_wiki, (repo / path).read_text())
    (wiki / f"{page}.md").write_text(text)
    print(f"{path} -> {page}")

sidebar = ["**Pages**", ""] + [f"- [{p.replace('_', ' ')}]({p})" for p in dict.fromkeys(pages.values())]
(wiki / "_Sidebar.md").write_text("\n".join(sidebar) + "\n")
