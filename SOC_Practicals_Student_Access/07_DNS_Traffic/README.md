# 7 | Capture and explain DNS traffic

## Student route (no admin)

Use the live route only if Wireshark, Npcap and capture access are already set up. Skip the DNS cache flush. Without capture permission, request a sanitized DNS query/response PCAP and start at **step 4** in existing Wireshark; use `dns` first if the capture uses another domain. If you have no packet viewer, run `nslookup -type=A www.cisco.com` in ordinary Command Prompt if allowed and record the resolver and answers. This is partial evidence, not packet analysis: it does not show frame numbers, ports or a transaction ID. Do not change school DNS or VPN policy.

## Original or prepared-lab route

**Need:** Windows, Wireshark with Npcap, and an approved network for your own lookup. See `../SETUP.md` for installation.

1. From Start open **Command Prompt** (`cmd`). Run `ipconfig` if unsure whether you are on Wi-Fi or Ethernet. Leave it open.
2. Start Wireshark, open **Capture > Options**, select only your active interface, set its capture filter to `port 53` and click **Start**. If it isn't listed, check Npcap and capture permissions with your administrator.
3. Switch to Command Prompt and run these commands. Use the lookup itself; no cache flush is needed.
   ```cmd
   nslookup -type=A www.cisco.com
   ```
4. Stop Wireshark capture. In the display filter bar use `dns.qry.name == "www.cisco.com"` or simply `dns`. `udp.port == 53` is the book's UDP-only view; it excludes TCP DNS.
5. Select the **Standard query** row. Expand **Internet Protocol Version 4** (or IPv6), **User Datagram Protocol** (or TCP), and **Domain Name System (query)**. Record client and resolver IPs/ports, DNS transaction ID, name and query type (`A` asks for IPv4 addresses).
6. Select the matching **Standard query response** by transaction ID and endpoint pair. Confirm the endpoints are reversed. Expand **Answers**; record A addresses and any CNAME alias. Compare with your own `nslookup` output. Results vary, and not every answer contains an alias.
7. Save with **File > Save As** as `practical-07-dns.pcapng` if permitted. Screenshot the query and response; avoid sharing unrelated packets.

**No packets?** Confirm recording began before `nslookup`, check the active network or VPN interface, and clear stale display filters. Managed DNS may be routed or encrypted differently. Ask for approved sample traffic if necessary instead of changing DNS or VPN policy.
