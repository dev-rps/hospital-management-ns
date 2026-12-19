# Project Understanding and Viva Preparation Guide

This document explains the **Hospital Departmental Network** project in clear, direct language so every team member can understand, demonstrate, and defend every engineering choice during the B.Tech CSE PBL viva.

## 1. Core Networking Concepts Explained Simply

- **VLAN (Virtual Local Area Network):** Logically splits a physical switch into separate broadcast domains. Even though `OPD`, `ICU`, and `Pathology` share the `CLINICAL` switch, a broadcast frame from `OPD` stays inside VLAN 10 and never disturbs `ICU` (VLAN 20) or `Pathology` (VLAN 30).
- **Access Port vs. Trunk Port:**
  - An **access port** connects one end device (PC or server) and belongs to exactly one VLAN. It sends untagged Ethernet frames.
  - A **trunk port** connects switches to switches or to a router and carries multiple VLANs across one cable using **IEEE 802.1Q** 4-byte tags to identify which VLAN each frame belongs to.
- **IPv4 Subnetting (`/27`):** Starting from `192.168.10.0/24` (256 addresses), we need 7 subnets (6 departments + 1 server). Borrowing 3 host bits creates `2^3 = 8` equal subnets of 32 addresses each (`255.255.255.224`). Subtracting the network and broadcast addresses leaves 30 usable host IPs per subnet. The 8th subnet (`192.168.10.224/27`) is reserved for future hospital expansion.
- **Router-on-a-Stick (RoaS):** Devices in different VLANs cannot communicate directly at Layer 2. Instead of buying a router with 7 separate physical Ethernet ports, we create 7 logical **subinterfaces** (`G0/0.10` through `G0/0.70`) on one physical port (`G0/0`) of Cisco 2911 `R1`. Each subinterface acts as the default gateway for one VLAN.
- **DHCP (DORA Process):** Dynamically assigns IP address, subnet mask, and default gateway to all 12 client PCs using four messages: **D**iscover (client broadcasts), **O**ffer (router proposes IP), **R**equest (client accepts), **A**cknowledgment (router confirms lease). The first 9 usable IPs per subnet (gateway + 8 static reserve IPs) are excluded so DHCP never assigns them.
- **Extended IPv4 ACL (`ACL_RECORDS_OUT`):** Filters traffic by source IP, destination IP, and protocol. Applied **outbound** on `R1 G0/0.70` so every packet heading to the Records Server is checked at one central routing point.

## 2. How All Components Work Together

1. **Access Layer (`CLINICAL` and `SERVICES` switches):** Connect client PCs via access ports assigned to department VLANs (`10–30` and `40–60`).
2. **Core Layer (`CORE` switch):** Connects both access switches and the `RECORDS` server (VLAN 70) to router `R1` using IEEE 802.1Q trunks.
3. **Layer 3 Gateway (`R1`):** Terminates all 7 VLANs via subinterfaces, answers DHCP requests for VLANs 10–60, routes inter-VLAN traffic, and enforces `ACL_RECORDS_OUT` on egress toward VLAN 70.
4. **Records Server (`RECORDS`):** Holds a static IP (`192.168.10.194/27`) so authorized clinical departments always have a stable HTTP destination.

## 3. Key Cisco IOS Commands Reference

| Command | Where Used | Purpose |
|---|---|---|
| `vlan 10` / `name OPD` | Switches | Creates VLAN 10 and assigns a descriptive name. |
| `switchport mode access` / `switchport access vlan 10` | Switches | Places an end-device port into VLAN 10. |
| `switchport mode trunk` / `switchport trunk allowed vlan 10,20,30` | Switches | Enables 802.1Q trunking and restricts allowed VLANs. |
| `spanning-tree portfast` | Switches | Skips listening/learning delays on PC ports so DHCP succeeds quickly. |
| `encapsulation dot1Q 10` | Router `R1` | Binds subinterface `G0/0.10` to IEEE 802.1Q VLAN tag 10. |
| `ip dhcp excluded-address 192.168.10.1 192.168.10.9` | Router `R1` | Reserves the gateway and 8 static IPs from DHCP leasing. |
| `ip dhcp pool POOL_OPD` | Router `R1` | Defines the DHCP subnet and `default-router` for OPD. |
| `ip access-list extended ACL_RECORDS_OUT` | Router `R1` | Creates a named extended IPv4 ACL for server protection. |
| `ip access-group ACL_RECORDS_OUT out` | Router `R1` | Applies the ACL outbound on `G0/0.70` toward VLAN 70. |
| `show vlan brief` / `show interfaces trunk` | Switches | Verifies VLAN membership and active trunk links. |
| `show ip dhcp binding` | Router `R1` | Lists active IP-to-MAC DHCP leases. |
| `show access-lists` | Router `R1` | Displays ACL rules and hit/match counters. |

## 4. End-to-End Packet Flow Summary

- **Authorized Flow (`OPD-PC1` → `RECORDS`):** `OPD-PC1` sends packet to its default gateway (`192.168.10.1`). `CLINICAL` tags it VLAN 10 and trunks it to `CORE`, which trunks it to `R1`. `R1` routes from `G0/0.10` to `G0/0.70`, evaluates `ACL_RECORDS_OUT`, matches `seq 10 (permit)`, and forwards to `RECORDS` (`192.168.10.194`). Reply returns via `R1` with no inbound ACL on `G0/0.70`.
- **Unauthorized Flow (`RECEP-PC1` → `RECORDS`):** `RECEP-PC1` sends packet to `192.168.10.129`. It arrives tagged VLAN 50 on `R1`. `R1` attempts to route it out `G0/0.70`, evaluates `ACL_RECORDS_OUT`, matches `seq 50 (deny)`, and drops the packet before it ever enters VLAN 70.

## 5. Twenty Likely Viva Questions and Concise Answers

1. **Why did you use VLANs instead of putting all 12 PCs on one flat LAN?**
   To isolate each department's broadcast domain, reduce unnecessary broadcast traffic, and separate clinical departments from administrative and server segments without buying six separate switches.
2. **Why `/27` subnetting instead of `/24` per department?**
   Using `/27` divides a single `192.168.10.0/24` block into 8 efficient subnets of 30 usable hosts each, matching the small department size while leaving one `/27` (`192.168.10.224/27`) reserved for expansion.
3. **How do you calculate usable hosts in a `/27` subnet?**
   Remaining host bits = `32 - 27 = 5`. Total addresses = `2^5 = 32`. Subtracting 1 network address and 1 broadcast address leaves `32 - 2 = 30` usable hosts.
4. **What is the wildcard mask for `/27` and why do ACLs use it?**
   The subnet mask is `255.255.255.224`, so the wildcard mask is `255.255.255.255 - 255.255.255.224 = 0.0.0.31`. A `0` bit means "must match" and a `1` bit means "ignore."
5. **What is Router-on-a-Stick?**
   An inter-VLAN routing method where one physical router interface connects to a switch trunk and hosts multiple logical 802.1Q subinterfaces, one per VLAN.
6. **What is the purpose of IEEE 802.1Q?**
   It inserts a 4-byte VLAN tag into Ethernet frames on trunk links so switches and routers know which VLAN each frame belongs to.
7. **Why wasn't `switchport trunk encapsulation dot1q` used on the Cisco 2960 switches?**
   Catalyst 2960 switches only support IEEE 802.1Q (not ISL), so Cisco IOS on 2960 does not require or accept that command.
8. **Why do we exclude `.1`–`.9` from OPD's DHCP pool instead of just `.1`?**
   `.1` is the router gateway and `.2`–`.9` are 8 reserved usable addresses set aside for future static devices (printers, scanners, APs) without conflicting with DHCP.
9. **What are the four steps of DHCP?**
   DORA: Discover, Offer, Request, and Acknowledgment.
10. **Why does the Records Server use a static IP instead of DHCP?**
    Clients and ACL rules rely on a predictable, unchanging destination IP (`192.168.10.194`). A changing DHCP lease would break both access and ACL policies.
11. **Why is `ACL_RECORDS_OUT` applied outbound on `G0/0.70`?**
    Every packet entering the server VLAN from any department must egress `G0/0.70`. Placing one ACL there avoids duplicating the same rules across six inbound subinterfaces.
12. **What is the difference between a standard ACL and an extended ACL?**
    Standard ACLs filter only by source IP; extended ACLs filter by source IP, destination IP, protocol, and port numbers.
13. **Why did you add explicit `deny` statements before the implicit `deny ip any any`?**
    Packet Tracer displays match counters reliably on explicit rules, making verification (`T08`) clear while preserving identical security behavior.
14. **Does the ACL block Reception from pinging OPD?**
    No. Traffic from Reception (VLAN 50) to OPD (VLAN 10) is routed between `G0/0.50` and `G0/0.10` and never egresses `G0/0.70`.
15. **Does the ACL block Pharmacy from pinging its own gateway (`192.168.10.97`)?**
    No. Packets addressed to the gateway terminate on `R1` itself and do not exit `G0/0.70`.
16. **Why did you use `permit ip` instead of only `permit tcp ... eq 80`?**
    Because the proposal's test plan (`T05`/`T06`) tests both ICMP (`ping`) and HTTP. In production, we would restrict it strictly to HTTPS (`tcp ... eq 443`).
17. **What happens if a router's physical interface `G0/0` is left `shutdown`?**
    All subinterfaces (`G0/0.10`–`G0/0.70`) remain down even if they have IP addresses configured, breaking all DHCP and inter-VLAN routing.
18. **Why is `spanning-tree portfast` useful on PC access ports?**
    It lets access ports transition immediately to forwarding state, preventing DHCP requests from timing out while waiting for STP listening/learning timers.
19. **What is the difference between your Python validator and Packet Tracer testing?**
    The Python validator statically checks IP math, overlaps, DHCP ranges, ACL rule logic, and config consistency. Only Packet Tracer simulates actual Ethernet frames, ARP, DHCP DORA, routing, and live ACL drops.
20. **What are the main security limitations of this design?**
    No user authentication (anyone plugging into an OPD port can reach records), plain HTTP instead of HTTPS, single point of failure (`R1` and `CORE`), no port security/802.1X, and no centralized logging/monitoring.
