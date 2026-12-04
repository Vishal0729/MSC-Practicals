# 3B | Investigate a recorded Windows host incident

## Student route (no admin)

Ask for read-only student analyst access to the legacy Security Onion lab with March 2019 events. If the dashboard is unavailable, ask for a redacted March 19 case bundle with alert records, DNS/HTTP log exports and linked PCAP. Record IDs, dates/time zone, source/destination, DNS name and HTTP status/path where present; match records by time and endpoints. Open saved packets with existing Wireshark. Label this offline evidence review, not a dashboard run. If neither dataset nor exports are provided, the original exercise is blocked.

## Original or prepared-lab route

**Need:** Legacy Security Onion training VM with March 2019 events loaded, Sguil, Kibana and packet pivots. This is performed in the Linux VM, not on a Windows endpoint. Do not visit suspicious sites or download recovered files.

1. Open **Sguil** from the VM desktop. Sign in with the course credentials, click **Select All** sensors, then **Start Sguil**. Find March 19, 2019 and alert `5.439`. Select **Show Packet Data** and **Show Rule**. Record date, time, rule, source/destination and ports. The reference shows `10.0.90.215:52609` to `10.0.90.9:53`. Right-click the alert ID > **Wireshark**. Expand DNS in the packet details if present and record the query actually shown.
2. Back in Sguil find `5.480` or the `Remcos RAT Checkin` signature. Record the rule, time and endpoints. If alert numbers differ, identify the events by date, IP and message. One match is not independent proof that malware executed.
3. Open **Kibana > Home**. Click the time picker (often **Last 24 Hours**) > **Absolute**. Enter March 1, 2019 00:00 to March 31, 2019 23:59:59 and **Apply/Update**. Click or drag over the March 19 event in **Total Log Count Over Time**, or enter the full March 19 day manually. Note the time zone.
4. Examine both pages of **All Sensors – Log Type** if paginated. In **NIDS Alert Summary** locate the malicious SSL certificate alert referenced in the book. Filter/expand matching **All Logs** rows for `31.22.4.176` and `115.112.43.81` separately. Remove the first filter before checking the second. Note country and city only as stored in the historical log; it is not proof of a person's location.
5. Clear old filters and go to **Home > Zeek Hunting > HTTP**. Look for traffic involving `10.0.90.215` and record path, status and peer when shown. Compare the DNS, HTTP and IDS records by time and endpoints.

**Evidence:** Record an alert, packet details, and a dashboard or HTTP timeline row. Write separately what is observed and what is inferred. If there are no results, clear old filters, check the year, time zone and selected sensors. Ask for the March 2019 dataset if it wasn't loaded; a stock Security Onion installation will not have it.
