# 9 | Explore processes, threads, handles and the Windows Registry

## Student route (no admin)

Use Process Explorer only if it is already available or the school has approved the extracted build. Open it normally. If Windows requests elevation or blocks it, cancel. **Built-in partial fallback:** Open Notepad. Press `Ctrl+Shift+Esc` to open Task Manager. Under **Details**, locate your own `Notepad.exe` and record the PID. Right-click a column header > **Select columns** and enable **Threads** and **Handles** if offered. These are counts, not individual entries. For a read-only registry check, open ordinary Command Prompt and run `reg query "HKCU\Software\Sysinternals\Process Explorer" /v EulaAccepted`. If missing or denied, record that outcome rather than making changes. For thread IDs, handle names or a parent-process screenshot, ask for a prepared Process Explorer seat.

## Original or prepared-lab route

**Need:** Windows and Microsoft Sysinternals Process Explorer. Use a disposable app and keep the registry read-only.

1. If Process Explorer is already available, open it normally and skip to step 2. Otherwise, **only if the school approves the download**, on Windows 11 visit [Microsoft Process Explorer](https://learn.microsoft.com/en-us/sysinternals/downloads/process-explorer), select **Download Process Explorer**, open Downloads, right-click its ZIP and **Extract All**. Run the executable matching your architecture (such as `procexp64.exe` on x64 when present). Accept the license if prompted. Use an instructor-approved compatible build on older classroom Windows.
2. Open Notepad from Start, type `SOC demo` and save it as `soc-process-demo.txt`. In Process Explorer drag the **Find Window's Process** crosshair onto your Notepad window. Record the highlighted process name, PID and any parent shown. A process is a running instance of a program.
3. Optionally right-click only your disposable Notepad process > **Kill Process** and confirm. Its window should close. Skip this if the selected process also holds something you need, or it is a system/shared process. Reopen Notepad if needed.
4. Open Command Prompt from Start and enter `title SOC Lab Command Prompt`. Find its `cmd.exe` in the Process Explorer tree; recent Windows can highlight Windows Terminal rather than `cmd.exe` when using the crosshair. Use **Task Manager > Details** to cross-check if needed. Do not assume that `explorer.exe` is the parent or `conhost.exe` is a child on every build.
5. Right-click the lab `cmd.exe`, its clearly associated `conhost.exe`, or your own Notepad process > **Properties > Threads**. Note an ID and CPU/start-address information if visible. A thread is an execution path in a process. Do not terminate threads.
6. Select that process in the upper pane. Choose **View > Show Lower Pane**, then **View > Lower Pane View > Handles** (wording can vary). Record a visible handle type/name. A handle refers to an open resource, such as a file, event or registry key. Do not close handles.
7. If permitted, open **Start > Registry Editor** (`regedit`). Paste `Computer\HKEY_CURRENT_USER\Software\Sysinternals\Process Explorer` into the address bar, or navigate via the left tree. If present, record `EulaAccepted` and its displayed value without editing it. The book shows `0x00000001 (1)` after acceptance. If the key isn't there, confirm you're using the same Windows account; record it as not observed rather than creating it.

**Evidence:** PID and parent, a thread, a handle and the registry observation. If access is restricted, inspect your own process rather than elevating without permission. Close the registry and disposable apps after taking evidence.
