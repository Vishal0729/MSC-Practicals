# 10 | Analyze a recorded SQL injection incident

## Student route (no admin)

Ask for `SQL_Lab.pcap`. Open it using **File > Open** in already installed Wireshark on Windows or in a school lab, then start at **step 3**. MySQL, the CyberOps VM, Npcap and capture permission are not needed to inspect an approved saved file on Windows. If Wireshark is missing, request a prepared seat or redacted HTTP and frame-metadata exports for partial analysis only. If the original file is missing, request it rather than substituting unrelated traffic.

## Original or prepared-lab route

**Need:** Approved `SQL_Lab.pcap` and Wireshark. No database or attack needs to run. Do not copy or replay attack input.

1. On the CyberOps VM run `ls -l ~/lab.support.files/SQL_Lab.pcap`. If missing, try `find ~/lab.support.files -iname 'sql_lab.pcap'`; if still missing, request the course capture. On another approved workstation, open the copy given by your instructor.
2. In Wireshark choose **File > Open** and select the capture from Home > `lab.support.files`. If needed use **Statistics > Capture File Properties** to record its duration.
3. Apply `http.request`. Identify requests to the training app (the book shows `10.0.2.15`). Note the frame number, time, method and destination. Right-click a row > **Follow > HTTP Stream**, or use **Follow > TCP Stream** if HTTP Stream isn't available. Observe the server response for unexpected account, database or system information. Record only the evidence categories, not the exploit input or secrets.
4. Close the stream and clear the display filter. Go to the reference frames 19 and 22 via **Go > Go to Packet**, or use `frame.number == 19 || frame.number == 22`. Verify the frames are relevant in your copy; if different, use endpoints and timestamps to locate subsequent HTTP requests. Inspect the streams and compare what the responses revealed.
5. Summarize what the recorded responses show (for example database metadata, which in the book refers to `dvwa`) and what they don't establish (for example whether data changed). Recommend parameterized queries and minimum application database privileges.

**Evidence:** Capture the relevant frame metadata. Redact credentials, account data and the payload. If no HTTP rows appear, confirm the capture and clear other filters; check whether the web port needs **Analyze > Decode As > HTTP**. If data is encrypted or missing, record that limitation.
