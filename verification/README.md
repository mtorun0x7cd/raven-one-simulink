# Verification

The checks in this folder test what the repository states about the thesis and its program. Each prints one line per check, PASS or FAIL. The Python scripts return 0 when everything holds, 1 on a finding and 2 when they could not run. The claim check returns 0 or 1; if it stops on an error, the .NET runtime ends it with another code, and if it cannot be built, the build step fails before it runs. The workflows `claims.yml` and `checks.yml` run them on every push.

| Check | What it tests | Needs |
| --- | --- | --- |
| `ClaimCheck/` | Each claim of the table under Reproducing in `README.md`, about the MD5 and RSA code: it compiles `src/cMD5.cs` and `src/cRSA.cs` unchanged and runs them; the MD5 of the .NET class library is the reference | .NET SDK 10.0.401 or a later 10.0.4xx patch (`global.json`), any operating system |
| `check_appendix.py` | The three appendix files against the listing printed on pp. 53-62 of the deposited thesis | Python 3, `pdftotext` (poppler-utils) |
| `check_reading_copy.py` | The reading copy against the deposited file | Python 3, poppler-utils, `qpdf` |
| `check_metadata.py` | `CITATION.cff`, `codemeta.json`, the project file, `CHANGELOG.md` and the BibTeX entry in `README.md` against each other, and the index of `ERRATA.md` against its entries; `--selftest` changes one value at a time in memory and must find each | Python 3, PyYAML |
| `check_links.py` | The links to doi.org, nbn-resolving.org and this repository in the Markdown files, `CITATION.cff` and `codemeta.json`; other hosts are not requested. A link fails when its host answers 404 or 410; a host that refuses or does not answer is skipped with a warning. `--list` names these links and requests nothing, and `--selftest` shows each return value offline. It returns 2 when it finds no link in scope or no host answers. `checks.yml` runs it on push and by hand, never as a required check | Python 3, network access |

## The claim check

```sh
dotnet build verification/ClaimCheck -c Release
dotnet run --project verification/ClaimCheck -c Release --no-build > claims.txt
diff verification/expected-output.txt claims.txt
```

The build is a step of its own, as in `claims.yml`, so that no message of the .NET SDK reaches the output that is compared. `expected-output.txt` is the output of a run in which all 18 checks hold. The MD5 and RSA classes are compiled as they stand in `src/`. They carry the directive `using System.Windows.Forms;` without using anything from that namespace, and Windows Forms exists only on Windows, so `ClaimCheck/CrossPlatformShim.cs` declares an empty namespace of that name. Nothing else is added to them.

`figure-32-ciphertext.txt` holds the 344 characters that the Ciphertext field of Figure 32 shows (thesis, p. 42; image object 127 of the deposited PDF). They are transcribed from the list "Ciphertext as ASCII Codes" in the detail panel of the same figure, whose digits leave no doubt, unlike glyphs such as I and l. The transcription is confirmed by its MD5, which equals the cipher digest the figure shows.

## The appendix check

```sh
python3 verification/check_appendix.py                                     # the files as they stand
python3 verification/check_appendix.py --rev epub-3598 --printed-headers   # the record tag
python3 verification/check_appendix.py --selftest                          # one changed token must fail
```

The script cuts the listing at the section marks "I.", "II." and "III." of the appendix and compares each file line by line with all whitespace removed, because the PDF text keeps no indentation. At the record tag the whole header must be as printed; afterwards the header lines above the SPDX tags must be. The code below the header must be as printed in both states.
