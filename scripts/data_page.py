"""Prepare the site for building, with the data page once it opens.

Copies mkdocs.yml, its theme and docs/ into a folder of their own (--out), where MkDocs builds them. Until the data
page opens (--reveal-at, by default data_opens in mkdocs.yml), docs/data.md is the countdown written in the
repository. From then on, the copy's docs/data.md is the README that comes with the data instead. Before then, the
copy is the site as it is, whatever README is given.

The README comes from --readme, or from the DATA_README environment variable, which holds it gzipped and in base64,
as GitHub Actions passes it from the repository's secret of that name. It must match data_readme.sha256. The README
is never printed, only its size and whether its SHA-256 matches. Its lists are made valid for Python-Markdown, which
MkDocs uses: it needs a blank line before a list, and nested items indented by four spaces where GitHub accepts two.

    python scripts/data_page.py --out build
    mkdocs build --strict -f build/mkdocs.yml
"""

import argparse
import base64
import binascii
import gzip
import hashlib
import logging
import os
import re
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path

import yaml

log = logging.getLogger("data_page")

ROOT = Path(__file__).resolve().parent.parent
COPIED = ("docs", "theme")
NOTE = (
    "The README that comes with the data, in your project's `data` folder. Every team has the same data. It now "
    "comes from Google Drive, without a password, as the [starter's page](starter.md) explains: what the README "
    "says about getting it from SURFdrive no longer applies."
)

LIST_ITEM = re.compile(r"^( *)([-*+]|\d+[.)]) ")
FENCE = re.compile(r"^ *(```|~~~)")
CODE_SPAN = re.compile(r"`[^`]*`")


class DataPageError(Exception):
    """A README that can't be published: missing, unreadable, or not the one data_readme.sha256 names."""


def read_secret(value: str) -> str:
    """The README from DATA_README's value: gzipped, then base64."""
    try:
        return gzip.decompress(base64.b64decode(value)).decode("utf-8")
    except (binascii.Error, OSError, EOFError, UnicodeDecodeError) as error:
        raise DataPageError(f"DATA_README isn't a gzipped README in base64 ({type(error).__name__})") from None


def check_hash(text: str, expected: str) -> None:
    """Refuse a README whose SHA-256 isn't the expected one."""
    found = hashlib.sha256(text.encode("utf-8")).hexdigest()
    if found != expected:
        raise DataPageError(f"the README's SHA-256 is {found}, not {expected} as data_readme.sha256 says")


def fix_lists(lines: list[str]) -> list[str]:
    """Lists as Python-Markdown reads them: a blank line before a list that follows a paragraph, nested items
    indented by four spaces rather than two, and a code block inside an item indented by four."""
    out: list[str] = []
    in_fence = False
    in_list = False
    fence_shift = 0
    for line in lines:
        fence = FENCE.match(line)
        if fence and not in_fence:
            in_fence = True
            indent = len(line) - len(line.lstrip(" "))
            fence_shift = 4 - indent if in_list and 0 < indent < 4 else 0
        elif fence:
            in_fence = False
            out.append(" " * fence_shift + line)
            continue
        if in_fence:
            out.append(" " * fence_shift + line if line.strip() else line)
            continue
        item = LIST_ITEM.match(line)
        if not line.strip():
            in_list = False
        elif item:
            indent = len(item.group(1))
            if indent == 0 and not in_list and out and out[-1].strip():
                out.append("")
            if in_list and indent % 4 == 2:
                line = " " * indent + line
            in_list = True
        elif not line.startswith(" "):
            in_list = False
        out.append(line)
    return out


def unescape_table_code(lines: list[str]) -> list[str]:
    """A pipe escaped inside a table's code span (`a \\| b`) as a plain pipe: Python-Markdown splits cells around
    code spans, and would show the backslash."""
    out: list[str] = []
    in_fence = False
    for line in lines:
        if FENCE.match(line):
            in_fence = not in_fence
        if not in_fence and line.lstrip().startswith("|"):
            line = CODE_SPAN.sub(lambda m: m.group(0).replace("\\|", "|"), line)
        out.append(line)
    return out


def insert_after_title(lines: list[str], block: str) -> list[str]:
    """The block right after the first level-one heading, or on top if there is none."""
    new = ["", *block.strip("\n").splitlines()]
    for i, line in enumerate(lines):
        if line.startswith("# "):
            rest = lines[i + 1 :]
            return lines[: i + 1] + new + ([] if rest and not rest[0].strip() else [""]) + rest
    return new[1:] + [""] + lines


def data_page(readme: str) -> str:
    """The data page's Markdown: the README, with the note on where to find it after its title."""
    lines = insert_after_title(unescape_table_code(fix_lists(readme.splitlines())), NOTE)
    return "\n".join(lines).rstrip("\n") + "\n"


def prepare(
    out: Path,
    readme: str | None,
    expected_hash: str,
    now: datetime,
    reveal_at: datetime,
    ignore_time: bool = False,
    root: Path = ROOT,
) -> bool:
    """The site's copy in out, with the data page when it is time and a README is given. True if it has one."""
    if out.resolve() == root.resolve():
        raise DataPageError("--out must be a folder of its own, not the repository")
    if out.exists() and not ((out / "mkdocs.yml").is_file() and (out / "docs").is_dir()):
        raise DataPageError(f"{out} exists and isn't a copy of the site: choose another --out")
    shutil.rmtree(out, ignore_errors=True)
    for folder in COPIED:
        shutil.copytree(root / folder, out / folder)
    shutil.copy2(root / "mkdocs.yml", out / "mkdocs.yml")
    if readme is not None:
        check_hash(readme, expected_hash)
        log.info("the README: %d bytes, SHA-256 matches", len(readme.encode("utf-8")))
    if now < reveal_at and not ignore_time:
        log.info("before %s: the countdown, no data page", reveal_at.isoformat())
    elif readme is None:
        log.info("no README given: the countdown, no data page")
    else:
        (out / "docs" / "data.md").write_text(data_page(readme), encoding="utf-8")
        log.info("data page written")
        return True
    return False


def parse_time(text: str) -> datetime:
    """An ISO 8601 time with its zone, e.g. 2026-12-16T07:00:00Z."""
    moment = datetime.fromisoformat(text)
    if moment.tzinfo is None:
        raise argparse.ArgumentTypeError(f"{text} has no time zone")
    return moment


def data_opens(root: Path = ROOT) -> datetime:
    """When the data page opens, as mkdocs.yml says (extra: data_opens)."""
    config = yaml.safe_load((root / "mkdocs.yml").read_text(encoding="utf-8"))
    return parse_time(config["extra"]["data_opens"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, required=True, help="the folder for the site's copy, e.g. build")
    parser.add_argument("--reveal-at", type=parse_time, help="when the data page opens (default: mkdocs.yml's)")
    parser.add_argument("--readme", type=Path, help="the README, instead of DATA_README")
    parser.add_argument("--now", type=parse_time, help="the time to take as now (default: the clock's)")
    parser.add_argument("--ignore-time", action="store_true", help="add the data page whatever the time")
    parser.add_argument("--require", action="store_true", help="fail if the data page isn't added")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    now = args.now or datetime.now(UTC)
    reveal_at = args.reveal_at or data_opens(ROOT)
    expected = (ROOT / "data_readme.sha256").read_text(encoding="utf-8").split()[0]
    try:
        if args.readme:
            readme = args.readme.read_text(encoding="utf-8")
        elif os.environ.get("DATA_README"):
            readme = read_secret(os.environ["DATA_README"])
        else:
            readme = None
        added = prepare(args.out, readme, expected, now, reveal_at, args.ignore_time, ROOT)
    except DataPageError as error:
        log.error("%s", error)
        return 1
    if args.require and not added:
        log.error("no data page, and --require asks for one")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
