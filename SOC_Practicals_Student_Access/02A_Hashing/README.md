# 2A | Create and verify a file hash

## Student route (no admin)

Use the main Linux steps if the tools already exist. If only `sample.img` is missing, use the local sample in step 4. No Linux? In Windows Start, open **PowerShell** normally and run these commands, one line at a time:

```powershell
$lab = Join-Path $HOME ('soc-02a-' + [guid]::NewGuid().ToString('N').Substring(0,8))
New-Item -ItemType Directory -Path $lab | Out-Null
Set-Location $lab
'SOC integrity demo' | Set-Content -Encoding ASCII sample.txt
Get-FileHash .\sample.txt -Algorithm MD5
Get-FileHash .\sample.txt -Algorithm SHA1
Get-FileHash .\sample.txt -Algorithm SHA256
$baseline = (Get-FileHash .\sample.txt -Algorithm SHA256).Hash
(Get-FileHash .\sample.txt -Algorithm SHA256).Hash -eq $baseline
'Edited after baseline' | Add-Content -Encoding ASCII sample.txt
(Get-FileHash .\sample.txt -Algorithm SHA256).Hash -eq $baseline
```

Expect `True` then `False`. If given the original image and digest, open their folder in Explorer, copy its path, and in PowerShell run `Set-Location -LiteralPath 'PASTE FOLDER PATH HERE'`. Run `Get-Content .\sample.img_SHA256.sig` and `Get-FileHash .\sample.img -Algorithm SHA256` and compare the full digest. Windows covers hashing and integrity but does not show agreement with a second tool. If that comparison is required, request a prepared Linux seat.

## Original or prepared-lab route

**Need:** OpenSSL, `md5sum`, `sha1sum` and `sha256sum`. A hash is a one-way digest, not encryption.

1. In the Linux terminal, create a file and hash it using each pair of tools:
   ```bash
   cd "$(mktemp -d "$HOME/soc-02a.XXXXXX")"
   printf 'This is a message for the SOC practical.\n' > letter_to_grandma.txt
   openssl dgst -md5 letter_to_grandma.txt
   md5sum letter_to_grandma.txt
   openssl dgst -sha1 letter_to_grandma.txt
   sha1sum letter_to_grandma.txt
   openssl dgst -sha256 letter_to_grandma.txt
   sha256sum letter_to_grandma.txt
   ```
2. Compare only the hex values, ignoring filename placement. Same algorithm and same file should match. MD5 has 32 hex characters; SHA-1 has 40; SHA-256 has 64. MD5 and SHA-1 are legacy comparison examples. If either is blocked by policy, record that and continue without changing security settings.
3. **Official sample route:** Put the course `sample.img` and `sample.img_SHA256.sig` from your instructor into the current folder. Run `cat sample.img_SHA256.sig` and `sha256sum sample.img`; compare the full SHA-256 values. Do not mount the image. The `.sig` shown in the book is a text digest; a matching hash alone doesn't establish publisher identity.
4. **No course sample?** Generate a separate test file and verify the unchanged and modified versions. Expect `OK` then `FAILED`:
   ```bash
   cd "$(mktemp -d "$HOME/soc-02a-demo.XXXXXX")"
   printf 'SOC integrity checking example\n' > sample.img
   sha256sum sample.img > sample.img.sha256
   sha256sum -c sample.img.sha256
   printf 'Changed after the baseline\n' >> sample.img
   sha256sum -c sample.img.sha256
   ```
**Evidence:** Save the same-algorithm comparisons and the checksum result(s). If results disagree unexpectedly, check the current folder, filename and whether the file changed between commands.
