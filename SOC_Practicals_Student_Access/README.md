# Security Operations Center practicals | Start here

**This edition assumes a standard student account, not administrator access.** Start with [SETUP.md](SETUP.md), then read the **Student route (no admin)** at the top of each practical. If access is blocked, do not elevate or change school settings.

| Missing prerequisite | Start here |
|---|---|
| Linux or WSL | Do 2A in built-in PowerShell. For 1A use approved 7-Zip if already installed. For 1B request an OpenSSL-ready lab seat. |
| Live capture permission | Open approved saved captures for 3A, 6, 7, 8 and 10 in existing Wireshark. If the viewer is missing, ask for a prepared seat. |
| Security Onion datasets | Ask for a read-only analyst login or redacted case bundle for March 2019 (3B) or January 2017 (4). |
| Mininet / Snort 2 / firewall permissions | For 5 request the staff-generated PCAP, alert, counters and ping outputs, or a supervised lab. |
| Process Explorer | For 9 use the built-in partial fallback or ask for a prepared Windows lab. |
| SQL incident capture | For 10 ask for `SQL_Lab.pcap`; no MySQL or VM is needed if approved Wireshark is already available. |

Label alternatives as provided-capture or partial evidence. Check with your instructor before submitting an alternative for a lab that requires exact screenshots.

Based on `SOC balckbook.docx`. No Linux experience is assumed. Extract this ZIP, open [SETUP.md](SETUP.md) first, then follow the README inside your practical's folder. For course submissions, use [EVIDENCE_TEMPLATE.md](EVIDENCE_TEMPLATE.md) and report only results you actually observed.

| Practical folder | Where to work |
|---|---|
| [01A_ZIP_Encryption](01A_ZIP_Encryption/README.md) | CyberOps/Linux |
| [01B_OpenSSL](01B_OpenSSL/README.md) | CyberOps/Linux |
| [02A_Hashing](02A_Hashing/README.md) | CyberOps/Linux |
| [03A_Telnet_and_SSH](03A_Telnet_and_SSH/README.md) | CyberOps VM |
| [03B_Windows_Incident](03B_Windows_Incident/README.md) | Security Onion VM |
| [04_Malware_Investigation](04_Malware_Investigation/README.md) | Security Onion VM |
| [05_Snort_and_Firewall](05_Snort_and_Firewall/README.md) | CyberOps VM with Mininet and Snort 2 |
| [06_PCAP_File_Extraction](06_PCAP_File_Extraction/README.md) | CyberOps/Linux with Wireshark |
| [07_DNS_Traffic](07_DNS_Traffic/README.md) | Windows |
| [08_HTTP_and_HTTPS](08_HTTP_and_HTTPS/README.md) | CyberOps/Linux with Wireshark |
| [09_Windows_Processes_and_Registry](09_Windows_Processes_and_Registry/README.md) | Windows |
| [10_MySQL_Incident_PCAP](10_MySQL_Incident_PCAP/README.md) | CyberOps VM or authorized Wireshark workstation |

## What you need from your instructor

This pack contains instructions and a local demo server, not the original course VMs, packet captures or malware. Ask for the CyberOps VM with `lab.support.files`, the **legacy Security Onion training VM** with the January 2017 and March 2019 events already loaded, and any missing course capture. Where alternatives are available (such as checksum verification or exporting a harmless file), they are marked in the individual README.

## What changed

1A uses known lab passwords instead of automated guessing. 3B, 4 and 10 examine recorded evidence only; 4 and 6 do not require saving malicious content. 5 uses harmless ping traffic. 8 uses a local server instead of external logins. 9 uses a disposable app and a read-only registry check. Confirm that adapted screenshots are acceptable if your course grading requires an exact match to the black book.
