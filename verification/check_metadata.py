#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Mert Torun
# SPDX-License-Identifier: MIT
"""Check that the metadata files of this repository agree with each other.

Compared:
  * CITATION.cff and codemeta.json: the name of the software, its version and
    licence, the DOI, title and publication date of the thesis, and the
    author's ORCID iD in both author lists of each file (orcid in
    CITATION.cff, @id in codemeta.json);
  * the version of RavenOneSimuLink.csproj (Version, or InformationalVersion
    at the record tag) and the first version heading of CHANGELOG.md, passing
    over [Unreleased];
  * the BibTeX entry in README.md: it must parse, be a @mastersthesis of type
    "Bachelor's thesis", and carry the DOI, title and year of CITATION.cff;
  * date-released and date-published must be quoted in CITATION.cff, so that a
    plain YAML loader reads them as strings, as the CFF schema demands;
  * the index of ERRATA.md against its entries: every entry under the heading
    Errata has exactly one row, whose location (the entry's Location up to its
    first comma), class and status are those of the entry, no row names an
    entry that does not exist, and the sentence before the table counts the
    entries per class as they are. A section without an entry is a finding,
    not a pass.

A file that does not exist yet (README.md, CHANGELOG.md) and an ORCID iD that
neither side names (as at the record tag) are reported as not compared; a
missing ERRATA.md and a file that is not UTF-8 are tool errors. Needs PyYAML.

    check_metadata.py             compare the files
    check_metadata.py --selftest  change one value at a time in memory and
                                  prove that the comparison finds it

The self-test first demands that the unchanged files agree, then changes, one
at a time, the version in CITATION.cff, codemeta.json, the project file and
CHANGELOG.md, the licence and the DOI in codemeta.json, the ORCID iD and the
quoting of date-released in CITATION.cff, the BibTeX title, and the errata
index (a row's location, a dropped row, the count). It writes no file.

Return values: 0 the files agree (with --selftest: every change was found),
1 a difference (a change went unnoticed), 2 a tool error (with --selftest also
a value it cannot change, because the file no longer has its form).
"""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPDX_URL = "https://spdx.org/licenses/"
DOI_URL = "https://doi.org/"


class ToolError(Exception):
    pass


def read(name):
    """The text of a file of the repository; a file that cannot be read or is not UTF-8 is a tool error."""
    try:
        return (ROOT / name).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ToolError("cannot read %s: %s" % (name, exc)) from None


def read_optional(name):
    """The text of a file that may not exist yet, or None."""
    return read(name) if (ROOT / name).is_file() else None


def load_texts():
    """The texts of the compared files by name; None for a file that does not exist yet."""
    texts = {name: read(name) for name in ("CITATION.cff", "codemeta.json", "RavenOneSimuLink.csproj", "ERRATA.md")}
    texts.update((name, read_optional(name)) for name in ("CHANGELOG.md", "README.md"))
    return texts


def load_cff(text):
    try:
        import yaml
    except ImportError:
        raise ToolError("PyYAML is not installed") from None
    try:
        return yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise ToolError("cannot read CITATION.cff: %s" % exc) from None


def load_codemeta(text):
    try:
        return json.loads(text)
    except ValueError as exc:
        raise ToolError("cannot read codemeta.json: %s" % exc) from None


def project_version(text):
    match = re.search(r"<(Version|InformationalVersion)>([^<]+)</\1>", text)
    return match.group(2).strip() if match else None


def first_person(people):
    """The first entry of an author list, or an empty dict."""
    if isinstance(people, list) and people and isinstance(people[0], dict):
        return people[0]
    return {}


def bibtex_entry(readme):
    """(entry type, {field: value}) of the one ```bibtex block in README.md."""
    blocks = re.findall(r"^```bibtex\n(.*?)^```", readme, re.DOTALL | re.MULTILINE)
    if len(blocks) != 1:
        return None, "README.md has %d ```bibtex block(s), not one" % len(blocks)
    text = blocks[0].strip()
    match = re.match(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text)
    if not match:
        return None, "the BibTeX block does not start with @type{key,"
    depth, end = 0, None
    for index, char in enumerate(text):
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                end = index
                break
    if end is None or text[end + 1:].strip():
        return None, "the braces of the BibTeX entry do not balance"
    fields = {}
    body = text[match.end():end]
    for field in re.finditer(r"(\w+)\s*=\s*\{((?:[^{}]|\{[^{}]*\})*)\}\s*,?", body):
        fields[field.group(1).lower()] = field.group(2)
    if not fields:
        return None, "the BibTeX entry has no field"
    return match.group(1).lower(), fields


def errata_index_findings(text):
    """The differences between the index under '## Errata' and the entries below it."""
    section = re.search(r"^## Errata\n(.*?)(?=^## |\Z)", text, re.DOTALL | re.MULTILINE)
    if not section:
        return ["ERRATA.md has no section Errata"]
    body = section.group(1)
    first = re.search(r"^### ", body, re.MULTILINE)
    head = body[:first.start()] if first else body
    found, entries = [], []
    for match in re.finditer(r"^### (\S+)\n(.*?)(?=^### |\Z)", body, re.DOTALL | re.MULTILINE):
        fields = dict(re.findall(r"^- \*\*(Location|Class|Status):\*\* (.*)$", match.group(2), re.MULTILINE))
        missing = [name for name in ("Location", "Class", "Status") if name not in fields]
        if missing:
            found.append("ERRATA.md %s has no %s field" % (match.group(1), " or ".join(missing)))
            continue
        location = fields["Location"].split(",")[0].strip().removesuffix(".")
        entries.append((match.group(1), location, fields["Class"].strip(), fields["Status"].strip()))
    if not entries and not found:
        return ["ERRATA.md has no entry under Errata, so its index was not compared"]
    rows = {}
    for line in head.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells[0] in ("Entry", "---"):
            continue
        link = re.fullmatch(r"\[([^\]]+)\]\(#([^)]+)\)", cells[0])
        if len(cells) != 4 or not link:
            found.append("ERRATA.md index: a row that is not entry, location, class and status: %r" % line)
            continue
        if link.group(2) != link.group(1).lower():
            found.append("ERRATA.md index: %s links to #%s, not to its anchor" % (link.group(1), link.group(2)))
        rows.setdefault(link.group(1), []).append(cells[1:])
    for ident, location, kind, status in entries:
        got = rows.pop(ident, [])
        if len(got) != 1:
            found.append("ERRATA.md index: %s has %d row(s), not one" % (ident, len(got)))
            continue
        for what, want, have in zip(("location", "class", "status"), (location, kind, status), got[0]):
            if want != have:
                found.append("ERRATA.md index: the %s of %s is %r, the entry says %r" % (what, ident, have, want))
    found.extend("ERRATA.md index: a row for %s, which has no entry" % ident for ident in rows)
    counted = re.search(r"^The (\d+) entries by class: (.+)\.$", head, re.MULTILINE)
    if not counted:
        found.append("ERRATA.md index: no sentence 'The N entries by class: ...' before the table")
    else:
        claimed, actual = {}, {}
        for item in counted.group(2).split("; "):
            pair = re.fullmatch(r'(\d+) "([^"]+)"', item)
            if not pair:
                found.append("ERRATA.md index: %r in the count sentence is not a number and a class" % item)
                continue
            claimed[pair.group(2)] = int(pair.group(1))
        for _, _, kind, _ in entries:
            actual[kind] = actual.get(kind, 0) + 1
        if int(counted.group(1)) != len(entries) or claimed != actual:
            found.append("ERRATA.md index: the sentence counts %s entries, %r; the entries are %d, %r"
                         % (counted.group(1), claimed, len(entries), actual))
    return found


def compare(texts, emit):
    """The names of the comparisons that fail; each result and note goes to emit."""
    findings, notes = [], []
    cff = load_cff(texts["CITATION.cff"])
    meta = load_codemeta(texts["codemeta.json"])
    csproj = project_version(texts["RavenOneSimuLink.csproj"])
    errata = texts["ERRATA.md"]
    changelog = texts["CHANGELOG.md"]
    readme = texts["README.md"]
    cite = cff.get("preferred-citation") or {}
    publication = meta.get("referencePublication") or {}

    def same(name, a, b):
        if a == b:
            emit("PASS %s: %r" % (name, a))
        else:
            findings.append(name)
            emit("FAIL %s: %r and %r" % (name, a, b))

    same("name", cff.get("title"), meta.get("name"))
    same("version", cff.get("version"), meta.get("version"))
    same("version-project", cff.get("version"), csproj)
    licence = meta.get("license", "")
    same("licence", cff.get("license"), licence[len(SPDX_URL):] if licence.startswith(SPDX_URL) else licence)
    same("doi", DOI_URL + str(cite.get("doi")), publication.get("@id"))
    same("thesis-title", cite.get("title"), publication.get("name"))
    same("date-published", cite.get("date-published"), publication.get("datePublished"))
    orcid = first_person(cff.get("authors")).get("orcid")
    for name, a, b in (
        ("orcid", orcid, first_person(meta.get("author")).get("@id")),
        ("orcid-thesis", first_person(cite.get("authors")).get("orcid"),
         first_person(publication.get("author")).get("@id")),
        ("orcid-citation", orcid, first_person(cite.get("authors")).get("orcid")),
    ):
        if a is None and b is None:
            notes.append("%s: neither side names an ORCID iD; not compared" % name)
        else:
            same(name, a, b)
    for key, value in (("date-released", cff.get("date-released")), ("date-published", cite.get("date-published"))):
        if not isinstance(value, str):
            findings.append(key + "-quoted")
            emit("FAIL %s-quoted: a plain YAML loader reads %r as %s; quote it" % (key, value, type(value).__name__))

    if changelog is not None:
        heading = re.search(r"^## \[(?!Unreleased\])([^\]]+)\]", changelog, re.MULTILINE)
        same("version-changelog", cff.get("version"), heading.group(1) if heading else None)
    else:
        notes.append("CHANGELOG.md does not exist; its version was not compared")

    if readme is not None:
        kind, fields = bibtex_entry(readme)
        if kind is None:
            findings.append("bibtex")
            emit("FAIL bibtex: " + fields)
        else:
            same("bibtex-type", kind, "mastersthesis")
            same("bibtex-thesis-type", fields.get("type"), "Bachelor's thesis")
            same("bibtex-doi", fields.get("doi"), cite.get("doi"))
            same("bibtex-url", fields.get("url"), cite.get("url"))
            same("bibtex-title", fields.get("title"), cite.get("title"))
            same("bibtex-year", fields.get("year"), str(cite.get("year")))
            if not fields.get("school"):
                findings.append("bibtex-school")
                emit("FAIL bibtex-school: the entry names no school")
    else:
        notes.append("README.md does not exist; its BibTeX entry was not compared")

    index = errata_index_findings(errata)
    if index:
        findings.append("errata-index")
        for line in index:
            emit("FAIL errata-index: " + line)
    else:
        emit("PASS errata-index: one row per entry, location, class and status as in the entries, classes counted")

    for note in notes:
        emit("NOTE " + note)
    return findings


# Each change: what it is, the file, a pattern matched once, its replacement,
# and the comparison that must then fail.
MUTATIONS = (
    ("a changed version in CITATION.cff", "CITATION.cff",
     r"^version: .*$", "version: 0.0.0-selftest", "version"),
    ("a changed version in codemeta.json", "codemeta.json",
     r'^  "version": "[^"]*"', '  "version": "0.0.0-selftest"', "version"),
    ("a changed version in the project file", "RavenOneSimuLink.csproj",
     r"<(Version|InformationalVersion)>[^<]*</\1>", r"<\1>0.0.0-selftest</\1>", "version-project"),
    ("a changed version heading in CHANGELOG.md", "CHANGELOG.md",
     r"^## \[(?!Unreleased\])[^\]]+\]", "## [0.0.0-selftest]", "version-changelog"),
    ("a changed licence in codemeta.json", "codemeta.json",
     r'^  "license": "[^"]*"', '  "license": "%sLicenseRef-selftest"' % SPDX_URL, "licence"),
    ("a changed DOI in codemeta.json", "codemeta.json",
     r'("@id": "%s[^"]*)"' % re.escape(DOI_URL), r'\1-selftest"', "doi"),
    ("a changed ORCID iD in the authors of CITATION.cff", "CITATION.cff",
     r'^(    orcid: "[^"]*)"', r'\1-selftest"', "orcid"),
    ("an unquoted date-released in CITATION.cff", "CITATION.cff",
     r'^date-released: "([^"]*)"', r"date-released: \1", "date-released-quoted"),
    ("a changed title in the BibTeX entry", "README.md",
     r"^(\s*title\s*=\s*\{)", r"\1Not ", "bibtex-title"),
    ("an index row whose location differs from its entry", "ERRATA.md",
     r"^(\| \[E-001\]\(#e-001\) \| [^|]*?)( \|)", r"\1, changed\2", "errata-index"),
    ("an entry without an index row", "ERRATA.md",
     r"^\| \[E-001\]\(#e-001\) \|.*\n", "", "errata-index"),
    ("a count that does not add up", "ERRATA.md",
     r"^The (\d+) entries", lambda m: "The %d entries" % (int(m.group(1)) + 1), "errata-index"),
)


def selftest(emit):
    """Prove the unchanged files agree, then that each change of MUTATIONS is found; the exit status."""
    texts = load_texts()
    clean = compare(texts, lambda _line: None)
    if clean:
        emit("FAIL self-test: the unchanged files do not agree (%s), so no change can be judged" % ", ".join(clean))
        return 1
    bad = 0
    for what, name, pattern, replacement, expected in MUTATIONS:
        if texts[name] is None:
            raise ToolError("the self-test cannot change %s, which does not exist" % name)
        changed, count = re.subn(pattern, replacement, texts[name], count=1, flags=re.MULTILINE)
        if count != 1 or changed == texts[name]:
            raise ToolError("the self-test cannot make %s: %s has no match for %r" % (what, name, pattern))
        found = compare(dict(texts, **{name: changed}), lambda _line: None)
        if expected in found:
            emit("PASS self-test: %s fails %s" % (what, expected))
        else:
            emit("FAIL self-test: %s does not fail %s (failed: %s)" % (what, expected, ", ".join(found) or "none"))
            bad += 1
    emit("%s: %d of %d change(s) not found" % ("FAIL" if bad else "OK", bad, len(MUTATIONS)))
    return 1 if bad else 0


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--selftest", action="store_true", help="prove that a changed value is found")
    args = parser.parse_args(argv[1:])
    try:
        if args.selftest:
            return selftest(print)
        findings = compare(load_texts(), print)
    except ToolError as exc:
        print("ERROR " + str(exc))
        return 2
    print("%s: %d difference(s)" % ("FAIL" if findings else "OK", len(findings)))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
