#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Mert Torun
# SPDX-License-Identifier: MIT
"""Check the links of this repository to doi.org, nbn-resolving.org and itself.

Only these hosts are requested: the DOI and URN resolvers, which carry the
citable addresses of the thesis, and this repository's own pages on
github.com. Other hosts are not requested, because publishers and many other
sites answer scripts with 403, and a check that fails for that reason says
nothing about the link.

The URLs are taken from the Markdown files outside fenced code blocks, from
CITATION.cff and from codemeta.json; Markdown files under artifacts/, .git/
and .tmp.nosync/ are not read. The workflow runs this check on push and
by hand, never as a required check.

    check_links.py              request every URL in scope
    check_links.py --list       name the URLs in scope and request nothing
    check_links.py --selftest   show offline which answers turn the check red

Return values: 0 no link is gone; 1 a host answers 404 or 410, so its link is
gone; 2 no URL in scope was found, or no host answered (a check over nothing is
not a pass). A host that refuses the request or does not answer says nothing
about the link: the link is skipped, and the count of these stands in a warning.
"""

import contextlib
import http.client
import io
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Build output, git's own folder and the folder for local state and linked
# worktrees, which can hold other copies of the Markdown files.
SKIP = {"artifacts", ".git", ".tmp.nosync"}
URL = re.compile(r"https?://[^\s<>()\"'`\]\[|]+")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
OWN = "/mtorun0x7cd/raven-one-simulink"
AGENT = "raven-one-simulink link check"


def in_scope(url):
    host_path = url.split("://", 1)[1]
    host, _, path = host_path.partition("/")
    path = "/" + path
    if host in ("doi.org", "nbn-resolving.org"):
        return True
    return host == "github.com" and (path == OWN or path.startswith((OWN + "/", OWN + "#")))


def urls_of(path):
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".md":
        kept, fenced = [], False
        for line in text.splitlines():
            if FENCE.match(line):
                fenced = not fenced
                continue
            if not fenced:
                kept.append(line)
        text = "\n".join(kept)
    return [match.group(0).rstrip(".,;:") for match in URL.finditer(text)]


def collect():
    files = sorted(p for p in ROOT.rglob("*.md") if not SKIP.intersection(p.relative_to(ROOT).parts))
    files += [ROOT / "CITATION.cff", ROOT / "codemeta.json"]
    found = {}
    for path in files:
        if path.is_file():
            for url in urls_of(path):
                if in_scope(url):
                    found.setdefault(url, path.relative_to(ROOT).as_posix())
    return found


def request(url):
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url.split("#", 1)[0], method=method, headers={"User-Agent": AGENT})
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                return response.status, response.geturl()
        except urllib.error.HTTPError as exc:
            if method == "HEAD" and exc.code in (403, 405, 501):
                continue
            return exc.code, url
        except (OSError, http.client.HTTPException) as exc:
            return str(exc), url
    return "no answer", url


# What a host answers when the page is gone. Any other refusal, a 403, a 429 or a
# 5xx, and a host that does not answer say nothing about the link.
GONE = (404, 410)


def verdict(status):
    """PASS when the link answers, FAIL when its page is gone, else SKIP."""
    if isinstance(status, int) and 200 <= status < 400:
        return "PASS"
    return "FAIL" if status in GONE else "SKIP"


def selftest():
    """Show offline, with the answers of the hosts replaced, which of them turn the check red."""
    names = globals()
    saved = names["collect"], names["request"]
    failed = 0
    try:
        for answers, expected in (
            ((200, 301), 0), ((200, 404), 1), ((200, 410), 1),
            ((200, 403), 0), ((200, 503), 0), ((200, "timed out"), 0),
            ((404, "timed out"), 1), ((403, "timed out"), 2), ((), 2),
        ):
            table = {f"https://doi.org/10.1000/{n}": answer for n, answer in enumerate(answers)}
            names["collect"] = lambda table=table: dict.fromkeys(table, "README.md")
            names["request"] = lambda url, table=table: (table[url], url)
            with contextlib.redirect_stdout(io.StringIO()):
                got = main(["check_links.py"])
            failed += got != expected
            print(f"{'PASS' if got == expected else 'FAIL'} answers {answers}: exit {got}, expected {expected}")
    finally:
        names["collect"], names["request"] = saved
    return 1 if failed else 0


def main(argv):
    if argv[1:] == ["--selftest"]:
        return selftest()
    found = collect()
    if not found:
        print("ERROR no URL in scope was found; nothing was checked")
        return 2
    if len(argv) > 1 and argv[1] == "--list":
        for url, source in sorted(found.items()):
            print("%s  (%s)" % (url, source))
        return 0
    counts = {"PASS": 0, "FAIL": 0, "SKIP": 0}
    for url, source in sorted(found.items()):
        status, final = request(url)
        result = verdict(status)
        counts[result] += 1
        print("{} {} ({}): {}{}".format(result, url, source, status,
                                        "" if final == url.split("#", 1)[0] else ", reached " + final))
    if counts["SKIP"]:
        # GitHub shows a line that begins with ::warning:: beside the run.
        print(f"::warning::{counts['SKIP']} of {len(found)} link(s) skipped: "
              "the host refused the request or did not answer")
    if counts["SKIP"] == len(found):
        print("ERROR no host answered; nothing was checked")
        return 2
    print(f"{'FAIL' if counts['FAIL'] else 'OK'}: {counts['FAIL']} of {len(found)} link(s) are gone")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
