# 1A | ZIP encryption and decryption

## Student route (no admin)

Use the Linux steps only if `command -v zip unzip` shows both tools in an existing school Linux or Ubuntu/WSL terminal. No `sudo` is needed. **No Linux?** If approved 7-Zip is already installed, create three sample text files in Documents using Notepad. Select the three files, right-click **7-Zip > Add to archive** (use **Show more options** if needed), choose **zip**, choose **ZipCrypto** for compatibility, and apply each name/password pair from the table below. In 7-Zip File Manager select each archive and choose **Test**. For `file-1.zip` check a wrong password, then reopen the archive and test the correct one. Extract the first archive into a fresh folder and compare its text with the original. Windows' built-in Compress to ZIP cannot perform this encryption step. If neither tool is available, ask for a prepared lab seat with `zip` and `unzip` or 7-Zip.

## Original or prepared-lab route

**Need:** Linux terminal with `zip` and `unzip`. This version checks access with known lab passwords rather than attempting password guessing.

1. Open the Linux terminal (see `../SETUP.md`). Create a new working folder and its three sample files:
   ```bash
   cd "$(mktemp -d "$HOME/soc-01a.XXXXXX")"
   pwd
   printf 'SOC sample 1\n' > sample-1.txt
   printf 'SOC sample 2\n' > sample-2.txt
   printf 'SOC sample 3\n' > sample-3.txt
   ls -l
   ```
2. Run one command per row. When asked to enter and verify the password, type the corresponding practice password twice; the terminal normally doesn't show characters.

   | Command | Practice password |
   |---|---|
   | `zip -e file-1.zip sample-*.txt` | `Q` |
   | `zip -e file-2.zip sample-*.txt` | `R2` |
   | `zip -e file-3.zip sample-*.txt` | `LAB` |
   | `zip -e file-4.zip sample-*.txt` | `LAB4` |
   | `zip -e file-5.zip sample-*.txt` | `LAB55` |

3. Run `ls -l file-*.zip`; expect five archives. Run `unzip -t file-1.zip` and enter `X`. Expect a rejection. If it repeatedly prompts, stop with Ctrl+C once you see the rejection. Re-run `unzip -t file-1.zip` with `Q`; each entry should test OK. Repeat with the other four archives and their corresponding lab passwords.
4. Run the commands below. Enter `Q` when the first command prompts. If they match, `cmp` returns success and prints the message after `&&`.
   ```bash
   unzip file-1.zip -d extracted
   cat extracted/sample-1.txt
   cmp sample-1.txt extracted/sample-1.txt && echo 'Original and extracted files match'
   ```
**Evidence:** Five ZIP filenames, rejection of an incorrect password and successful comparison. If files are missing, run `pwd` and `ls` to check the original directory. These short passwords and legacy ZIP encryption are examples, not recommendations for real files.
