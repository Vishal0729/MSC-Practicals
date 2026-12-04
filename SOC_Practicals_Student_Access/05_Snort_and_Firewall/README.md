# 5 | Snort alert and firewall rule using harmless ping traffic

## Student route (no admin)

Do not run the privileged procedure below on a student account. Ask the instructor for the pre-block ICMP PCAP, the baseline and blocked ping outputs, the Snort alert (SID `1000001`), the before/after rule counters, and the restored ping output. In Wireshark open the PCAP, filter `icmp` and note the echo request/reply frame numbers. Match the endpoints to the Snort alert. Compare the blocked ping with the DROP counter increase, then verify the restored reply. Label the evidence staff-generated. If you need to do the live exercise for grading, book a supervised isolated lab where staff handle privileged commands.

## Staff only: live Mininet and firewall procedure

**Need:** Isolated CyberOps course VM, Mininet topology script, `tcpdump`, Snort 2 and `iptables`. This uses no malware server or public traffic. `H5`, `H10` and `R1` below are names inside Mininet, never real machines on your network.

1. In the regular Linux VM terminal, check the tools, write a lab-only Snort rule and start the supplied topology from Home:
   ```bash
   cd ~
   pwd
   ls -l lab.support.files/scripts/cyberops_extended_topo_no_fw.py
   snort -V
   command -v tcpdump
   mkdir -p ~/soc-05
   printf '%s\n' 'alert icmp any any -> any any (msg:"SOC LAB ICMP echo request"; itype:8; sid:1000001; rev:1;)' > ~/soc-05/soc-icmp.rules
   sudo ./lab.support.files/scripts/cyberops_extended_topo_no_fw.py
   ```
   If the script or tools don't exist, request the exact course VM. Wait for `mininet>`; don't copy this prompt into commands.
2. At the **Mininet prompt**, type `nodes`, `H5 ip -4 addr`, `H10 ip -4 addr` and `H5 ip link` on separate lines. The reference uses H5 `209.165.200.235`, H10 `209.165.200.133` and the likely H5 interface `H5-eth0`. Check the actual assignments before proceeding. If the instructor's isolated topology uses different values, substitute them consistently throughout. Use the actual case of node/interface names.
3. At `mininet>` type `xterm H5`. In the **new H5 window** start the ICMP capture below. Replace `/home/analyst` if your `pwd` in step 1 showed a different home folder. Wait for `listening on`.
   ```bash
   tcpdump -i H5-eth0 -U -c 2 -w /home/analyst/soc-05/before.pcap icmp
   ```
4. Back at `mininet>` run `H5 ping -c 1 -W 2 209.165.200.133`. Expect one reply and a completed capture. If no reply, stop tcpdump with `Ctrl+C`; check IPs and routing with the instructor before making firewall changes. Open a separate **regular VM terminal** and run:
   ```bash
   cd ~/soc-05
   sudo snort -q -A console -c soc-icmp.rules -r before.pcap
   ```
   Expect `SOC LAB ICMP echo request` and signature `1000001`. This is Snort 2 syntax; if only Snort 3 is available, ask for the correct course environment.
5. In the **Mininet prompt only**, insert a narrow drop rule on the emulated router, retest and check the counter. Never run a bare firewall command on your host.
   ```text
   R1 iptables -I FORWARD 1 -p icmp --icmp-type echo-request -s 209.165.200.235 -d 209.165.200.133 -j DROP
   H5 ping -c 1 -W 2 209.165.200.133
   R1 iptables -L FORWARD -v -n --line-numbers
   ```
   Expect a timeout and at least one matching packet in the DROP rule's `pkts` counter. A timeout alone does not prove blocking. A zero counter means you should check the rule or path, not add wider rules.
6. In Mininet, remove only your own rule, confirm the ping works again, then close the H5 terminal and exit Mininet:
   ```text
   R1 iptables -D FORWARD -p icmp --icmp-type echo-request -s 209.165.200.235 -d 209.165.200.133 -j DROP
   H5 ping -c 1 -W 2 209.165.200.133
   exit
   ```
**Evidence:** Baseline reply, Snort alert, DROP counter and restored reply. If xterm won't open, get the prepared desktop image instead of making firewall changes outside Mininet.
