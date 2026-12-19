# Design Validation and Engineering Clarifications

Before generating configuration files, the entire proposal (`Hospital_Departmental_Network_PBL (1).docx`) was audited for mathematical accuracy, Cisco IOS compatibility, and security policy consistency.

## Summary of Validation Findings

| Area | Proposal Requirement | Audit Result | Notes / Engineering Clarification |
|---|---|---|---|
| Base Network & Subnetting | `192.168.10.0/24` split into `/27` subnets | **Valid** | Borrowing 3 host bits creates `2^3 = 8` subnets of 32 addresses (30 usable hosts each). 7 assigned + 1 reserved (`192.168.10.224/27`). |
| Gateways | First usable IP of each subnet | **Valid** | `.1`, `.33`, `.65`, `.97`, `.129`, `.161`, `.193` are all valid first usable hosts with no duplicates. |
| DHCP Exclusions & Pools | Gateway + next 8 usable IPs excluded per dept | **Valid** | E.g., OPD excludes `.1–.9`, leaving `.10–.30` (21 assignable addresses) for 2 PCs with generous growth room. |
| Records Server Static IP | `192.168.10.194/27`, GW `.193` | **Valid** | Inside VLAN 70 (`192.168.10.192/27`); no DHCP pool configured for VLAN 70. |
| Physical Links & Ports | 3 trunks, 12 client links, 1 server link (16 total) | **Valid** | Zero duplicate ports; every access port maps to an existing VLAN on its switch. |
| Router-on-a-Stick | `R1 G0/0.10` – `G0/0.70` | **Valid** | Single physical trunk carries all 7 VLANs via IEEE 802.1Q encapsulation. |
| ACL Placement | Outbound on `R1 G0/0.70` | **Valid** | Filters traffic routed into VLAN 70 without blocking inter-departmental traffic between VLANs 10–60 or gateway pings. |

## Documented Implementation Decisions (No Silent Changes)

1. **No `switchport trunk encapsulation dot1q` on Cisco 2960 switches**
   - Catalyst 2960 switches only support IEEE 802.1Q trunking. Issuing `switchport trunk encapsulation dot1q` returns an invalid command error in Cisco IOS and Packet Tracer, so `configs/*_switch.cfg` omits it and uses `switchport mode trunk` directly.
2. **Explicit `deny` ACEs added before the implicit deny**
   - Every Cisco ACL ends with an invisible implicit `deny ip any any`. However, in Cisco Packet Tracer `show access-lists` often does not increment counters reliably on implicit denies. Explicit `deny ip` rules for Pharmacy (`192.168.10.96/27`), Reception (`192.168.10.128/27`), Administration (`192.168.10.160/27`), and `any` toward VLAN 70 (`192.168.10.192/27`) preserve identical security behavior while making test T08 counters observable.
3. **`permit ip` instead of TCP-only port 80**
   - Acceptance test **T05** requires verifying both **ping (ICMP)** and **HTTP (TCP/80)** from OPD, ICU, and Pathology. Using `permit ip` satisfies both ICMP and HTTP in the educational simulation. In a production hospital deployment, this should be tightened to `permit tcp ... eq 443` (least privilege).
4. **No `dns-server` option in DHCP pools**
   - The proposal has no DNS server; the demonstration page is accessed directly via IP (`http://192.168.10.194`).
5. **Default Native VLAN 1 retained on trunks**
   - Retained strictly for alignment with the proposal and to prevent Packet Tracer native VLAN mismatch errors. In production, a dedicated unused native VLAN should be configured alongside shutting down unused switch ports.
6. **Cable selection guidance**
   - `R1` to `CORE`, and switches to PCs/Server: **Copper Straight-Through**.
   - `CORE` to `CLINICAL` and `CORE` to `SERVICES`: **Copper Cross-Over** (switch-to-switch).
7. **No fabricated `.pkt` file**
   - Because Cisco Packet Tracer GUI automation is unavailable in this environment, no binary `.pkt` file is fabricated. Instead, complete reproducible CLI configurations, HTML server content, and step-by-step manual setup instructions are provided.
