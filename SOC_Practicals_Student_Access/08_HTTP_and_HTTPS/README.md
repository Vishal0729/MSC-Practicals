# 8 | Compare HTTP and HTTPS with local dummy input

## Student route (no admin)

Use existing Ubuntu/WSL or a school Linux seat if `command -v python3 openssl curl` shows all three programs and local demo servers are allowed. If live capture is blocked, you can still do the certificate setup and run the server/curl parts of steps 2 and 3, **skipping Terminal B**, then stop each server with Ctrl+C. That checks the two requests but does not show packet contents. Ask for the sanitized `httpdump.pcap` and `httpsdump.pcap` from this demo. With either Windows or Linux Wireshark, open the supplied files and follow **steps 4 and 5** without capturing. Without a viewer or demo files, request a prepared lab seat. See `../SETUP.md` for copying files between existing WSL and Windows.

## Prepared-lab route

Use live capture only if staff already enabled it for your account. If capture fails or a saved file is unreadable, ask staff for an accessible PCAP rather than elevating.

**Need:** Python 3.6+, OpenSSL, curl, tcpdump, Wireshark and this folder's `lab_server.py`. All traffic stays on `127.0.0.1`. No external site or real credentials are used.

1. Put the extracted `08_HTTP_and_HTTPS` folder in the Linux **Home** folder. Open terminals A, B and C. In each run `cd ~/08_HTTP_and_HTTPS` then `ls lab_server.py`; if missing, check the folder location. In A, make a self-signed lab certificate (use this dedicated folder so you don't overwrite any other certificate):
   ```bash
   umask 077
   openssl req -x509 -newkey rsa:2048 -nodes -days 1 -keyout lab.key -out lab.crt -subj '/CN=localhost'
   ```
2. In Terminal A run `python3 lab_server.py`; wait for the port 18080 listening message. In B start `tcpdump -i lo -s 0 -w httpdump.pcap 'tcp port 18080'` and wait for `listening on lo`. In C run:
   ```bash
   curl --noproxy '*' -fsS --data 'username=lab-demo&password=not-a-real-password' http://127.0.0.1:18080/demo
   ```
   Expect `Demo received`. Press Ctrl+C in B to finish the capture, then in A to stop the server.
3. In A run `python3 lab_server.py --tls` and wait for port 18443. In B run `tcpdump -i lo -s 0 -w httpsdump.pcap 'tcp port 18443'`. When listening, in C run:
   ```bash
   curl --noproxy '*' -kfsS --data 'username=lab-demo&password=not-a-real-password' https://127.0.0.1:18443/demo
   ```
   `-k` is only for this self-signed loopback demo, not real sites. Expect the same `Demo received`. Stop B and A with Ctrl+C.
4. In Wireshark choose **File > Open** and browse to `httpdump.pcap` wherever you saved it. Apply `http.request.method == "POST"`. If necessary, clear the filter, select a port 18080 packet > **Analyze > Decode As > HTTP**, then reapply the filter. Expand **HTML Form URL Encoded**, or right-click the POST > **Follow > TCP Stream**, to see the dummy form values.
5. Open `httpsdump.pcap` and apply `tcp.port == 18443`. If needed, use **Analyze > Decode As** to set the port to **TLS**. Identify the TLS handshake and Application Data. The same dummy form values aren't readable as plaintext.

**Evidence:** Capture screenshots of the readable HTTP POST and encrypted TLS records. Keep the private key out of anything you submit; delete `lab.key` and `lab.crt` if no longer needed. If the capture is empty, confirm tcpdump was listening before curl and the port matches. If a port is in use, stop your earlier lab server or ask your administrator; don't stop unknown services. Rename any captures you want to keep before repeating the lab.
