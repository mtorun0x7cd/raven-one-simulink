# Changelog

All notable changes to this repository are listed here. The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/). The first entry is the record tag `epub-3598`; from 1.1.0 on, the versions of the code follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).

This repository was recreated with a new history on 2026-10-01; the earlier release, v1.0.0 of 2026-08-01, was not the version of record and is withdrawn. Its program archive opened an empty window.

## [Unreleased]

### Added

- `CITATION.cff` and `codemeta.json`: the Software Heritage identifier of the release `epub-3598`, the repository at the version of record, `swh:1:rel:0752922c9f06de5e5314bd2dd3bd99964420f135`.
- `README.md`: the section Citing the code under Citation, with that identifier and the badge of the Software Heritage archive.
- `ERRATA.md`: an index before the first entry, with the number of entries per class and one row per entry; `verification/check_metadata.py` holds it against the entries.
- `Makefile`, with one target per local check and `make verify` for all of them.
- `codemeta.json`: the addresses of the README, the changelog and the build instructions, and the software requirements.
- `verification/check_metadata.py --selftest`: changes one value at a time in memory (a version in each of the four files, the licence, the DOI, the ORCID iD, the quoting of `date-released`, the BibTeX title and three changes of the errata index) and fails unless the comparison finds each; `make metadata` runs it.

### Changed

- `verification/check_metadata.py` compares the version with the first released section of `CHANGELOG.md` and passes over `[Unreleased]`.
- `README.md`: the identity line names the language of the program and its algorithms; the Contents table names every path at the root; every cited erratum links to its entry; the heading Licence is spelled as in the rest of the repository; Reproducing names `make verify` and what the checks need; two long paragraphs are split, their words unchanged; Corrections says that the repository is archived and read-only, and no longer that an error affecting a result is reported to the library.
- `CITATION.cff` and `codemeta.json`: the keywords are the keywords the thesis prints, followed by the subject terms of the program.
- `CONTRIBUTING.md`: the repository takes no pull requests.
- `.gitattributes`: the checks and the hook are left out of GitHub's language statistics.
- `slides/colloquium-handout-2021-07-05.de.pdf`: its document information gives title, author, subject and language, and opens with the title; pages and text are unchanged, and `NOTICE` declares the edit.
- `ERRATA.md`: the wording of the introduction, of the entries E-006, E-008 and E-014 and of the part on the catalogue record is corrected; no erratum, quotation, location, class or status changes.
- `NOTICE`: section 2 says that all rights in the material of third parties remain with their holders. It spoke of the holders named there or in the list of figures, and for some figures the thesis names no source (E-025).
- `NOTICE`: section 6 names passages of `src/cMD5.cs` and `src/cRSA.cs` that closely match published examples, with their sources. The MIT License and CC BY 4.0 do not extend to them, and the GPL notice printed in the thesis grants no rights in the examples; `gcd` is given under CC BY-SA 4.0, whose text is added to `LICENSES/`. Section 1 says that sections 2 and 6 do not claim to be a complete list of third-party material in the thesis. The introduction says that the licences given in `REUSE.toml` and the SPDX tags are subject to the exceptions of sections 2 and 6. The heads of the three appendix files, `README.md`, `publication/README.md`, `REUSE.toml`, `ERRATA.md` and the entry for 1.1.0 below agree with it. The code is unchanged.
- `NOTICE`: section 7 names passages of the text of the thesis that closely follow other sources, with page, source and licence. CC BY 4.0 does not extend to them; the passages from Wikipedia and Security Stack Exchange are given under the licence of their source, CC BY-SA 3.0 or 4.0. The introduction and section 1 of `NOTICE`, `README.md`, `publication/README.md`, `REUSE.toml` and `ERRATA.md` agree with it.
- `SECURITY.md`: receipt of a report is confirmed as soon as it has been read; the file said that a reply is not guaranteed.
- `README.md`, `CONTRIBUTING.md` and `ERRATA.md` name the Contact page of the author's website in place of the e-mail address; `SECURITY.md` keeps the address for a private report.

### Fixed

- `README.md`: the labels of the two diagrams keep their ends on GitHub at every zoom. Each label breaks its own lines, and the diagram raises Mermaid's wrapping width to 400 px, so that Mermaid wraps none of them; in Safari, a label that Mermaid wrapped could be measured too narrow at some page zooms and lose its end. The wording is unchanged.
- `publication/README.md`: the command that fetches a second copy of the deposited PDF takes it from the author's website and compares its SHA-256. The earlier command used an address where the library's server answers `curl` with a bot check page instead of the file, so that the checksum did not match; the library's copy is downloaded in a browser.
- `publication/README.md`: the notes behind two commands stand in the text above them; an interactive zsh hands such a note to the command as arguments, and the command fails.
- `verification/check_metadata.py` and `verification/check_appendix.py`: a file that is not UTF-8 ends in a tool error (exit 2) with one ERROR line, not in a Python traceback with exit 1, the code of a difference; `verification/check_appendix.py` and `verification/check_reading_copy.py` end in a tool error when pdftotext, pdfinfo, pdftoppm, qpdf or git does not finish within 120 seconds, where they waited without end.
- `verification/check_links.py` reads no Markdown file under `.tmp.nosync/`, where a linked worktree may stand, and judges `artifacts` and `.git` by the path inside the repository, so that a checkout in a folder named `artifacts` keeps its Markdown links.
- `verification/check_links.py`: only a link whose host answers 404 or 410 fails the check; a host that refuses the request or does not answer is skipped with a warning, where it turned the check red. `--selftest` shows each exit status offline, and CI runs it.

## [1.1.0] - 2026-10-09

### Changed

- The author's own code in the three appendix files is relicensed from GPL-3.0-or-later to the MIT License; copies received under the GPL keep that grant. The code is unchanged.
- The program targets .NET 10 (`net10.0-windows`) instead of .NET 8.

### Added

- `verification/`: a claim check that runs the printed MD5 and RSA code on any operating system, a check of the appendix files against the printed listing, a check of the reading copy against the deposited file, and checks of the metadata and the links.
- Figures 32 to 36 of the thesis under `docs/figures/`, and the colloquium handout of 2021-07-05 under `slides/`.
- `ERRATA.md`, errors of the deposited thesis.
- `README.md`, `SECURITY.md`, `CONTRIBUTING.md`, the social card and the workflows.
- The author's ORCID iD in `CITATION.cff` and `codemeta.json`.

### Fixed

Statements in files that the record tag `epub-3598` holds, corrected here; the tag keeps them as they were:

- `NOTICE` and `REUSE.toml`: the marks of TH Köln and of the partner company stand in the headers of pages 1 to 71, and page 72, the back cover, carries only the mark of TH Köln; at the tag, `NOTICE` says that every page carries both, and `REUSE.toml` names only the page headers.
- `REUSE.toml`: `CITATION.cff` quotes the abstract of the thesis, as the README does, and `codemeta.json` does not; the tag says that `codemeta.json` quotes it.
- `publication/README.md`: Ghostscript's `/printer` settings downsample only the images of more than 450 ppi, not every image to 300 dpi; and the digest that the REST API reports for an asset carries the prefix `sha256:`, which the comparison with `SHA256SUMS` now strips.
- `codemeta.json`: the reference publication is typed `schema:Thesis` and its language is given as `schema:inLanguage`, because the CodeMeta 3.0 context defines neither `Thesis` nor `inLanguage`.

## [epub-3598] - 2026-10-01

### Added

- `publication/Torun_Password_Keyless_Authentication.pdf`, the deposited thesis, byte-identical with the file behind <https://doi.org/10.57683/EPUB-3598>: 7,035,230 bytes, SHA-256 `467ef888c8e499db7985edfd43b86148c564345b2479410f6e1a39ee2b4039ee`.
- `publication/Torun_Password_Keyless_Authentication_reading-copy.pdf`, a reading copy with downsampled images; not the version of record.
- `src/cMD5.cs`, `src/cRSA.cs` and `src/Raven One.cs`, Appendix I to III of the thesis, with their headers as printed and under GPL-3.0-or-later, as printed.
- `src/Program.cs` and the build files for .NET 8, written in 2026 under the MIT License so that the printed files compile.
- `CITATION.cff`, `codemeta.json`, `NOTICE`, `REUSE.toml` and the licence texts.

[Unreleased]: https://github.com/mtorun0x7cd/raven-one-simulink/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/mtorun0x7cd/raven-one-simulink/compare/epub-3598...v1.1.0
[epub-3598]: https://github.com/mtorun0x7cd/raven-one-simulink/releases/tag/epub-3598
