# 3A | Compare Telnet and SSH in Wireshark

## Student route (no admin)

Use the live steps only if the school already provides the two loopback services and permission to capture on `lo`. Do not start system services yourself. Otherwise ask for two approved, sanitized lab captures, one for Telnet and one for SSH, plus the dummy marker used. In Wireshark use **File > Open** for each file. Apply `tcp.port == 23` for Telnet or `tcp.port == 22` for SSH. Right-click a matching packet > **Follow > TCP Stream**. Record the readable Telnet marker and the SSH banner/encrypted payload, with frame numbers. Label this as provided-capture analysis. If the viewer is missing, request a prepared seat.

## Original or prepared-lab route

**Need:** Offline CyberOps VM with instructor-provisioned Telnet and SSH services, disposable credentials and Wireshark live capture. Use only your guest's loopback; don't enable Telnet on your host or on a shared network.

1. Open Wireshark and a Linux terminal. In Wireshark double-click **Loopback: lo** to start recording. In the terminal run `telnet 127.0.0.1` and sign in with the disposable lab account. Run `echo TELNET_LAB_DEMO` then `exit` within the session.
2. Click Wireshark's red **Stop** icon. In the display filter bar enter `tcp.port == 23`. Right-click a matching packet > **Follow > TCP Stream** (older menus say **Follow TCP Stream**). Locate `TELNET_LAB_DEMO` in the readable stream. Some typed characters may echo. Record only the demo marker, not the login fields. Close the stream.
3. Start a fresh capture on `lo`. In the terminal run `ssh 127.0.0.1`. If prompted about the host key, verify the local lab fingerprint with the instructor before accepting. Sign in using the disposable account, then run `echo SSH_LAB_DEMO` and `exit`.
4. Stop the capture and apply `tcp.port == 22`. Follow the TCP stream again. Initial SSH version banners may be readable; the established SSH session does not show the command or its output as plain text. Save only the captures permitted by your instructor.

**Evidence:** Screenshot the Telnet demo marker and an encrypted SSH packet, and explain the difference. **If blocked:** `Connection refused` means the corresponding local service isn't listening. On an IPv6-only lab image try `telnet ::1` or `ssh ::1`. If `lo` is missing, ask the lab administrator to enable approved capture permissions. Request the prepared course VM if the services aren't provided.
