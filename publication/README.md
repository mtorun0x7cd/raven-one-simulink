# Version of record

This folder holds the Bachelor's thesis "Password- / Keyless authentication" by Mert Torun (TH Köln; submitted and examined in 2021, published in 2026) as it was deposited, and a reading copy of it.

| File | Work | Record | Bytes | SHA-256 | Licence | Relation to the sources |
| --- | --- | --- | --- | --- | --- | --- |
| `Torun_Password_Keyless_Authentication.pdf` | Bachelor's thesis | ePublications TH Köln, document 3598, <https://doi.org/10.57683/EPUB-3598> | 7,035,230 | `467ef888c8e499db7985edfd43b86148c564345b2479410f6e1a39ee2b4039ee` | CC BY 4.0; material of third parties and the passages of [`NOTICE`](../NOTICE), sections 6 and 7, excepted | The version of record: byte-identical with the file the catalogue record serves |
| `Torun_Password_Keyless_Authentication_reading-copy.pdf` | Bachelor's thesis | not part of the record | 3,376,312 | `49f56da990b4a9d993c392e2c27df5439623df9d0e66edb76f7f4865c7461100` | as the version of record | Made from the version of record with downsampled images; not the version of record; do not cite it |

Sections 2, 6 and 7 of [`NOTICE`](../NOTICE) do not claim to be a complete list of third-party material in the thesis.

The deposited file differs from the thesis as submitted in 2021 in that the signature images on pages 70 and 71 and the author's matriculation number were removed; the restriction notice on page 2 and the blocking notice on page 71 remain, and the restriction they state ended on 2024-06-30.

## Verifying the files

### Without an account

1. In a clone of this repository, check both files against [`SHA256SUMS`](SHA256SUMS); on a Mac without `sha256sum`, the second command is `shasum -a 256 -c SHA256SUMS`:

   ```sh
   cd publication
   sha256sum -c SHA256SUMS
   ```

2. Check a copy from outside this repository. The author's website serves the same file; on a Mac without `sha256sum`, end the second command with `shasum -a 256 -c -`:

   ```sh
   curl -sSfL -o deposited.pdf https://mtorun0x7cd.com/mert-torun-thesis-password-keyless.pdf
   echo "467ef888c8e499db7985edfd43b86148c564345b2479410f6e1a39ee2b4039ee  deposited.pdf" | sha256sum -c -
   ```

   Download the library's own copy in a browser, from <https://epb.bibl.th-koeln.de/files/3598/Torun_Password_Keyless_Authentication.pdf>: at this address, the library's server answers `curl` with a bot check page instead of the file, and the checksum of that page does not match. Saved as `deposited.pdf`, the library's copy is checked with the second command above.

3. The release `epub-3598` carries both files as assets. The public REST API reports a digest for each asset. Written in hexadecimal without any algorithm prefix, as the command below prints it, the digest of each PDF must equal its line in `SHA256SUMS`:

   ```sh
   curl -sSf https://api.github.com/repos/mtorun0x7cd/raven-one-simulink/releases/tags/epub-3598 \
     | jq -r '.assets[] | "\(.digest | sub("^[^:]*:"; ""))  \(.name)"'
   ```

### With plain git

The record tag `epub-3598` carries the author's SSH signature. The public key is published at <https://api.github.com/users/mtorun0x7cd/ssh_signing_keys>; its fingerprint, which the second command shows, is `SHA256:h0XIy0K+hRkQ921LjtoKu/jSPvvlP0r4BiAMuyEPIrI`.

```sh
key=$(curl -sSf https://api.github.com/users/mtorun0x7cd/ssh_signing_keys | jq -r '.[0].key')
echo "$key" | ssh-keygen -lf -
echo "info@mtorun0x7cd.com $key" > allowed_signers
git -c gpg.ssh.allowedSignersFile=allowed_signers tag -v epub-3598
```

### With a GitHub account

```sh
gh release verify epub-3598 --repo mtorun0x7cd/raven-one-simulink
```

The deposited PDF is untagged, that is, it has no structure for assistive technology, and it cannot change: corrections to the thesis are listed in [`ERRATA.md`](../ERRATA.md).

## How the reading copy was made

The reading copy is the deposited file passed through Ghostscript 10.08.0 with the `/printer` settings, which downsample every image of more than 450 ppi to 300 ppi and keep the pixels of the others, though Ghostscript may compress them anew: Figure 32, for one, keeps its 1054 by 1113 pixels and is stored as JPEG. One difference in the metadata is deliberate: the document subject, and the description in the XMP metadata, read "Reading copy of https://doi.org/10.57683/EPUB-3598; images downsampled; not the version of record; do not cite". Title, author and keywords are those of the deposited file. Ghostscript adds what every run of it adds: its name as the producer, the date of the run as creation and modification date, a document identifier and an XMP packet that repeats these entries, and it writes the file as PDF 1.7, where the deposited file is PDF 1.5 with no producer, no dates and no XMP entries. The reading copy is not PDF/A.

```sh
cat > docinfo.ps <<'EOF'
[ /Title (Password- / Keyless authentication)
  /Author (Mert Torun)
  /Subject (Reading copy of https://doi.org/10.57683/EPUB-3598; images downsampled; not the version of record; do not cite)
  /Keywords (Secure; Convenient; Passwordless; Distributed; Authentication; Passwordless Authentication; FIDO Alliance; FIDO2; FIDO UAF; U2F; CTAP; Two-Factor Authentication; Biometric Authentication; Public-Key Cryptography; RSA; MD5; Diffie-Hellman Key Exchange; Digital Signatures; Identity Management)
  /DOCINFO pdfmark
EOF
gs -q -dSAFER -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -dPDFSETTINGS=/printer \
   -o Torun_Password_Keyless_Authentication_reading-copy.pdf \
   Torun_Password_Keyless_Authentication.pdf docinfo.ps
```

Ghostscript writes the date of the run and a new document identifier into the file, so a second run gives a file with the same pages and text but other bytes. [`verification/check_reading_copy.py`](../verification/check_reading_copy.py) checks the reading copy against the deposited file: the same pages, text, outline, links, title, author and keywords, the subject above, and every page rendered within a small tolerance.
