#!/usr/bin/env python3
"""Build the freelance-contracts skill's copies of Common Paper standard terms.

Reads the Markdown standard terms from local clones of Common Paper's
repositories (CC BY 4.0) and writes clean Markdown to
skills/freelance-contracts/references/standard-terms/:

  https://github.com/CommonPaper/PSA          psa.md         -> psa-1.1.md
  https://github.com/CommonPaper/Mutual-NDA   Mutual-NDA.md  -> mutual-nda-1.0.md
  https://github.com/CommonPaper/DPA          DPA.md         -> dpa-1.1.md

What changes, and nothing else:
- the HTML span markup that links defined terms is removed (its words stay);
- clause numbers are written out (1.1, 5.2(a)) instead of Markdown list
  numbers, and clause titles are bold;
- invisible formatting characters (such as a left-to-right mark) are
  removed, because Comis's importer flags hidden Unicode;
- a header names the source, version, license and these changes;
- the Mutual NDA's section 2 reads as the posted Version 1.0 at
  commonpaper.com/standards/mutual-nda/1.0 does: the repository copy adds
  "of the Disclosing Party" after "no less protective", which the posted
  version does not have. A cover page incorporates the posted version, so
  the copy must match it.

The tool checks that the words of each output equal the words of its
source, apart from clause labels and that one correction, and stops if not.

    tools/build-freelance-contracts-data.py --psa <clone> --nda <clone> --dpa <clone>

This tool reads no network, is not part of the skill and is not imported
into Comis.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "skills" / "freelance-contracts" / "references" / "standard-terms"
LICENSE = "https://creativecommons.org/licenses/by/4.0/"

SOURCES = {
    "psa": {"file": "psa.md", "out": "psa-1.1.md", "repo": "https://github.com/CommonPaper/PSA",
            "title": "Common Paper Professional Services Agreement Standard Terms", "version": "1.1",
            "posted": "https://commonpaper.com/standards/professional-services-agreement/1.1"},
    "nda": {"file": "Mutual-NDA.md", "out": "mutual-nda-1.0.md", "repo": "https://github.com/CommonPaper/Mutual-NDA",
            "title": "Common Paper Mutual Non-Disclosure Agreement Standard Terms", "version": "1.0",
            "posted": "https://commonpaper.com/standards/mutual-nda/1.0"},
    "dpa": {"file": "DPA.md", "out": "dpa-1.1.md", "repo": "https://github.com/CommonPaper/DPA",
            "title": "Common Paper Data Processing Agreement Standard Terms", "version": "1.1",
            "posted": "https://commonpaper.com/standards/data-processing-agreement/1.1"},
}
NDA_FIX = ("no less protective of the Disclosing Party than", "no less protective than")

ITEM = re.compile(r"^( *)(\d+|[a-z]|[ivx]+)\.\s+(.*)$")
INVISIBLE = re.compile("[\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff]")


def plain(text: str) -> str:
    """Drop span markup, keeping its words; header spans become bold."""
    text = re.sub(r'<span class="header_[23]"[^>]*>(.*?)</span>', r"**\1**", text)
    text = re.sub(r"<span[^>]*>(.*?)</span>", r"\1", text)
    return re.sub(r"</?span[^>]*>", "", text)


def convert(source: str) -> str:
    lines, labels = [], ["", "", "", ""]
    for raw in source.splitlines():
        if not raw.strip():
            continue
        if raw.startswith("# "):
            lines += [raw.strip(), ""]
            continue
        match = ITEM.match(raw)
        if not match:
            lines += [plain(raw.strip()), ""]
            continue
        depth = min(len(match.group(1)) // 4, 3)
        labels[depth] = match.group(2)
        labels[depth + 1:] = [""] * (3 - depth)
        body = plain(match.group(3)).strip()
        if depth == 0:
            title = re.fullmatch(r"\*\*(.+?)\*\*", body)
            if title:
                lines += [f"## {labels[0]}. {title.group(1)}", ""]
            else:
                lines += [f"{labels[0]}. {body}", ""]
        elif depth == 1:
            lines += [f"{labels[0]}.{labels[1]} {body}".rstrip(), ""]
        else:
            lines += [f"({labels[depth]}) {body}", ""]
    return "\n".join(lines).rstrip() + "\n"


def words(text: str) -> list[str]:
    text = re.sub(r"<[^>]+>", " ", text)
    return re.findall(r"[A-Za-z][A-Za-z'’]*", text)


def commit_of(clone: Path) -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=clone, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def build(key: str, clone: Path) -> None:
    spec = SOURCES[key]
    source = (clone / spec["file"]).read_text(encoding="utf-8")
    invisible = len(INVISIBLE.findall(source))
    source = INVISIBLE.sub("", source)
    if key == "nda":
        if NDA_FIX[0] not in source:
            sys.exit("The Mutual NDA no longer holds the wording this tool corrects; read it again.")
        source = source.replace(NDA_FIX[0], NDA_FIX[1])
        # The repository's closing credit line is written by this tool instead.
        source = "\n".join(line for line in source.splitlines() if not line.startswith("Common Paper Mutual"))
    body = convert(source)
    label = re.compile(r"^(?:## )?\d+(?:\.\d+)?\.?\s|^\([a-z]+\)\s", re.M)
    if words(label.sub("", body)) != words(label.sub("", "\n".join(
            ITEM.sub(lambda m: m.group(3), line) for line in source.splitlines()))):
        sys.exit(f"{spec['file']}: the converted words differ from the source; stopping.")
    commit = commit_of(clone)
    header = (f"<!--\n{spec['title']}, Version {spec['version']}.\n"
              f"Posted at {spec['posted']}.\n"
              f"Source: {spec['repo']}, file {spec['file']}, commit {commit}.\n"
              f"Created by Common Paper, Inc. (commonpaper.com). License: CC BY 4.0, {LICENSE}.\n"
              "Changed by comis-expertise: HTML span markup removed, clause numbers written out and\n"
              "clause titles set in bold" + (f"; {invisible} invisible formatting character"
                                              f"{'s' if invisible > 1 else ''} removed" if invisible else "")
              + ". No words were changed"
              + (", except that section 2 follows the posted Version 1.0 (the repository copy adds\n"
                 "\"of the Disclosing Party\" after \"no less protective\")" if key == "nda" else "")
              + ".\n-->\n\n")
    footer = (f"\n{spec['title'].replace(' Standard Terms', '')} (Version {spec['version']}) "
              f"free to use under [CC BY 4.0]({LICENSE}).\n")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / spec["out"]).write_text(header + body + footer, encoding="utf-8")
    print(f"wrote {(OUT / spec['out']).relative_to(ROOT)} from {spec['repo']} at {commit[:10]}")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--psa", required=True, type=Path, help="a clone of github.com/CommonPaper/PSA")
    parser.add_argument("--nda", required=True, type=Path, help="a clone of github.com/CommonPaper/Mutual-NDA")
    parser.add_argument("--dpa", required=True, type=Path, help="a clone of github.com/CommonPaper/DPA")
    args = parser.parse_args(argv)
    for key in ("psa", "nda", "dpa"):
        build(key, getattr(args, key))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
