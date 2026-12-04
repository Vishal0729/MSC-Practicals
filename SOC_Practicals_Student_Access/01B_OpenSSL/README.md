# 1B | Encrypt and decrypt a message with OpenSSL

## Student route (no admin)

Use an existing school Linux terminal or preconfigured Ubuntu/WSL. Type `openssl version`, then `openssl enc -help` and look for `-pbkdf2`. If available, do the steps below without `sudo`. If the tool or flag is missing, ask for a school Linux lab seat or approved browser lab with OpenSSL supporting PBKDF2. If no such environment is available, record this practical as blocked. PowerShell hashing is not an encryption substitute.

## Original or prepared-lab route

**Need:** OpenSSL with `enc -pbkdf2` support. No downloaded input required.

1. Open the Linux terminal. Set up a fresh directory and a text file:
   ```bash
   openssl version
   cd "$(mktemp -d "$HOME/soc-01b.XXXXXX")"
   printf 'This is a message for the SOC practical.\n' > letter_to_grandma.txt
   cat letter_to_grandma.txt
   ```
2. Encrypt with AES-256-CBC. Enter a disposable passphrase twice. `od` shows binary bytes without printing them directly into your terminal.
   ```bash
   openssl enc -aes-256-cbc -salt -pbkdf2 -in letter_to_grandma.txt -out message.bin
   od -An -tx1 -N 32 message.bin
   ```
3. Run again with `-a` to store printable Base64 in a separate file; use the same passphrase. Base64 is encoding, not encryption.
   ```bash
   openssl enc -aes-256-cbc -salt -pbkdf2 -a -in letter_to_grandma.txt -out message.enc
   cat message.enc
   ```
4. Decrypt, entering the passphrase again, and compare the contents:
   ```bash
   openssl enc -aes-256-cbc -d -a -pbkdf2 -in message.enc -out decrypted_letter.txt
   cat decrypted_letter.txt
   cmp letter_to_grandma.txt decrypted_letter.txt && echo 'Original and decrypted files match'
   ```
**Evidence:** Capture printable ciphertext and the successful match, not the passphrase. If `bad decrypt` appears, check the passphrase and the matching `-a` and `-pbkdf2` options. If `-pbkdf2` is unknown, use a newer approved OpenSSL environment. This CBC exercise does not authenticate ciphertext and isn't a production file-protection design.
