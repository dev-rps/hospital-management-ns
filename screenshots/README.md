# Simulation Screenshots

This folder is reserved for **actual Cisco Packet Tracer screenshots** captured during manual verification. No screenshots are fabricated or generated here.

Recommended evidence files to capture after building and running the topology:

1. `01_topology_overview.png` — Full labeled Packet Tracer topology showing all 17 devices and 16 Ethernet links with green link lights.
2. `02_vlan_and_trunk_status.png` — Output of `show vlan brief` and `show interfaces trunk` on `CORE`, `CLINICAL`, and `SERVICES`.
3. `03_router_subinterfaces_routes.png` — Output of `show ip interface brief` and `show ip route` on `R1`.
4. `04_dhcp_bindings.png` — Output of `show ip dhcp binding` on `R1` showing all 12 client PCs with valid IPv4 leases.
5. `05_authorized_http_access.png` — Packet Tracer web browser on `OPD-PC1` (or `ICU-PC1` / `PATH-PC1`) successfully loading `http://192.168.10.194`.
6. `06_unauthorized_access_blocked.png` — Blocked ping/HTTP result from `PHARM-PC1`, `RECEP-PC1`, or `ADMIN-PC1` to `192.168.10.194`.
7. `07_acl_match_counters.png` — Output of `show access-lists ACL_RECORDS_OUT` on `R1` showing permit and deny match counts.
