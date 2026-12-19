# Implementation Report — Hospital Departmental Network

**Institution:** Brainware University  
**Programme:** B.Tech in Computer Science and Engineering (Semester 5)  
**Course:** Computer Networks (`BTS59116`)  
**Faculty Supervisor:** Dr. Daizy Deb  
**Project Team:** Rudra Pratap Singh (`BWU/BTS/24/155`), Sandipan Biswas (`BWU/BTS/24/162`), Soumili Das (`BWU/BTS/24/176`), Priyanka Das (`BWU/BTS/24/169`)  
**Implementation Platform:** Cisco Packet Tracer  
**Repository:** [https://github.com/dev-rps/hospital-management-ns](https://github.com/dev-rps/hospital-management-ns)

---

## 1. Abstract

This report documents the design, configuration, static verification, and reported simulation testing of the **Hospital Departmental Network**, an academic network security simulation built in Cisco Packet Tracer. The network segments six hospital departments (OPD, ICU, Pathology, Pharmacy, Reception, and Administration) and one centralized demonstration patient-records server into seven independent IEEE 802.1Q VLANs backed by `/27` IPv4 subnets derived from `192.168.10.0/24`. Inter-VLAN routing and centralized DHCP allocation are implemented on a single Cisco 2911 router (`R1`) using a Router-on-a-Stick architecture. Access to the fictitious HTTP records server (`192.168.10.194`) is restricted to clinical departments (VLANs 10, 20, and 30) via a named extended IPv4 ACL (`ACL_RECORDS_OUT`) applied outbound on `GigabitEthernet0/0.70`. A standard-library Python validator and 13 automated unit tests confirm addressing accuracy, policy ordering, and configuration consistency. Thirteen post-ACL manual Packet Tracer tests have been reported as passed by the project team.

## 2. Introduction

Hospitals operate multiple specialized departments whose staff require reliable local network connectivity while interacting with different levels of sensitive information. Clinical units such as Outpatient Department (OPD), Intensive Care Unit (ICU), and Pathology rely on access to patient clinical records, whereas support units such as Pharmacy, Reception, and Administration perform dispensing, registration, and administrative workflows that do not require unrestricted access to full clinical records in this educational model.

Using standard Layer 2 switching, IPv4 subnetting, Router-on-a-Stick routing, DHCP, and stateless packet filtering, this project demonstrates how structured enterprise networking practices isolate broadcast domains and enforce subnet-based access control without deploying a full production hospital application.

## 3. Problem Statement

Connecting all hospital workstations and the patient-records server to a single flat LAN creates two operational risks:

1. **Excessive broadcast traffic:** Every ARP and DHCP broadcast traverses every port across all departments.
2. **Unrestricted reachability:** Any workstation in a non-clinical department can reach the clinical records server directly over the local network.

The engineering objective is to segment the network logically, automate workstation IP addressing, route authorized traffic reliably, and block unauthorized departmental access to the records server using standard Cisco IOS features.

## 4. Project Objectives

- Partition the LAN into six departmental VLANs (VLANs 10–60) and one dedicated server VLAN (VLAN 70).
- Allocate non-overlapping `/27` IPv4 subnets from `192.168.10.0/24` with one reserved subnet for future expansion.
- Implement IEEE 802.1Q trunking across core and access switches and Router-on-a-Stick subinterfaces on `R1`.
- Provide automatic IPv4 address, mask, and gateway configuration to all 12 client PCs via DHCP.
- Host a lightweight, fictitious HTTP records page on a static-IP server (`192.168.10.194`).
- Enforce subnet-based access control using an extended IPv4 ACL applied outbound toward VLAN 70.
- Verify the design through automated static Python checks and manual Packet Tracer testing.

## 5. Scope of the Project

**Included:**
- IPv4 `/27` subnetting, Layer 2 VLAN segmentation, 802.1Q trunking, Router-on-a-Stick inter-VLAN routing, router-based DHCP, static HTTP demonstration server, extended ACL enforcement, and static validation tooling in Python.

**Excluded (out of scope for this educational simulation):**
- Real patient data, production hospital management software, HTTPS/TLS encryption, user-level authentication (802.1X/RBAC), Internet connectivity, WAN routing, and hardware redundancy (HSRP/dual-core).

## 6. Hardware and Software Requirements

| Component | Qty | Model / Tool | Role |
|---|---|---|---|
| Router | 1 | Cisco 2911 (`R1`) | Inter-VLAN routing, DHCP server, ACL enforcement |
| Switches | 3 | Cisco 2960-24TT (`CORE`, `CLINICAL`, `SERVICES`) | Core aggregation and departmental Layer 2 access |
| Client Workstations | 12 | `PC-PT` | Two DHCP clients in each of the six departments |
| Server | 1 | `Server-PT` (`RECORDS`) | Static-IP simulated HTTP clinical records server |
| Network Simulator | 1 | Cisco Packet Tracer | Device placement, IOS CLI, and packet testing |
| Validation Runtime | 1 | Python 3.8+ (standard library only) | Config generation, static audit, and unit tests |

## 7. Network Architecture

The architecture follows a **hierarchical star topology** comprising 17 devices and 16 Ethernet connections:

- **Layer 3 Core Gateway (`R1`):** Connects to `CORE` via one IEEE 802.1Q trunk (`R1 G0/0` ↔ `CORE G0/1`) and terminates all seven VLANs on logical subinterfaces `G0/0.10` through `G0/0.70`.
- **Distribution / Core Layer (`CORE`):** Aggregates uplinks from `CLINICAL` (`F0/1`), `SERVICES` (`F0/2`), and `R1` (`G0/1`), and attaches the `RECORDS` server directly on access port `F0/3` (VLAN 70).
- **Access Layer (`CLINICAL` and `SERVICES`):** `CLINICAL` serves the three authorized clinical departments (OPD, ICU, Pathology); `SERVICES` serves the three restricted non-clinical departments (Pharmacy, Reception, Administration).

This separation mirrors real-world campus design, keeping server traffic isolated from client access switches and simplifying trunk VLAN pruning.

## 8. Main Network Topology Diagram

![Hospital Departmental Network Topology](../diagrams/network_topology.svg)

*Figure 1: Formal physical and logical topology of the Hospital Departmental Network showing all 17 devices, 16 links, VLAN assignments, `/27` subnets, and ACL security policy.*

## 9. Subnetting Calculations

The assigned base network is `192.168.10.0/24` (256 total IPv4 addresses). Seven active subnets are required (six departments plus one server VLAN).

- **Borrowed host bits:** `3` bits (`2^3 = 8` subnets; `7` active + `1` reserved).
- **New prefix length:** `/24 + 3 = /27`.
- **Subnet mask:** `11111111.11111111.11111111.11100000` = `255.255.255.224`.
- **Wildcard mask:** `255.255.255.255 − 255.255.255.224 = 0.0.0.31`.
- **Block size (increment):** `256 − 224 = 32` addresses per subnet.
- **Usable hosts per subnet:** `2^5 − 2 = 30` (excluding network and broadcast addresses).

| VLAN | Department | Network ID | First Usable (GW) | Excluded (Static Reserve) | Usable Client / Server Range | Broadcast |
|---|---|---|---|---|---|---|
| 10 | OPD | `192.168.10.0/27` | `.1` | `.1–.9` | `.10–.30` (DHCP, 21 IPs) | `.31` |
| 20 | ICU | `192.168.10.32/27` | `.33` | `.33–.41` | `.42–.62` (DHCP, 21 IPs) | `.63` |
| 30 | Pathology | `192.168.10.64/27` | `.65` | `.65–.73` | `.74–.94` (DHCP, 21 IPs) | `.95` |
| 40 | Pharmacy | `192.168.10.96/27` | `.97` | `.97–.105` | `.106–.126` (DHCP, 21 IPs) | `.127` |
| 50 | Reception | `192.168.10.128/27` | `.129` | `.129–.137` | `.138–.158` (DHCP, 21 IPs) | `.159` |
| 60 | Administration | `192.168.10.160/27` | `.161` | `.161–.169` | `.170–.190` (DHCP, 21 IPs) | `.191` |
| 70 | Records Server | `192.168.10.192/27` | `.193` | N/A | `.194` (Static server) | `.223` |
| — | Reserved | `192.168.10.224/27` | — | — | Future expansion | `.255` |

Equal-size `/27` subnetting was chosen for administrative uniformity, clear address boundaries, and headroom for future endpoints in every department. If actual department sizes varied widely, VLSM would conserve additional addresses.

## 10. VLAN Design

Each department occupies an isolated broadcast domain identified by a dedicated VLAN ID:

- **Clinical VLANs (on `CLINICAL`):** `10` (`OPD`), `20` (`ICU`), `30` (`PATHOLOGY`).
- **Services VLANs (on `SERVICES`):** `40` (`PHARMACY`), `50` (`RECEPTION`), `60` (`ADMINISTRATION`).
- **Server VLAN (on `CORE`):** `70` (`RECORDS`).

`CORE` defines all seven VLANs (`10–70`) so frames can traverse between both access switches and `R1`. Trunk pruning limits `CORE ↔ CLINICAL` to VLANs `10,20,30` and `CORE ↔ SERVICES` to VLANs `40,50,60`, preventing unnecessary broadcast propagation to switches that do not host those departments.

## 11. Physical Connectivity and Port Allocation

| # | Source Device & Port | Destination Device & Port | Cable Type | Mode / Allowed VLANs |
|---|---|---|---|---|
| 1 | `R1` `GigabitEthernet0/0` | `CORE` `GigabitEthernet0/1` | Copper Straight-Through | Trunk: `10,20,30,40,50,60,70` |
| 2 | `CORE` `FastEthernet0/1` | `CLINICAL` `FastEthernet0/24` | Copper Cross-Over | Trunk: `10,20,30` |
| 3 | `CORE` `FastEthernet0/2` | `SERVICES` `FastEthernet0/24` | Copper Cross-Over | Trunk: `40,50,60` |
| 4 | `CORE` `FastEthernet0/3` | `RECORDS` `FastEthernet0` | Copper Straight-Through | Access: `70` |
| 5–6 | `CLINICAL` `F0/1–F0/2` | `OPD-PC1`, `OPD-PC2` | Copper Straight-Through | Access: `10` |
| 7–8 | `CLINICAL` `F0/3–F0/4` | `ICU-PC1`, `ICU-PC2` | Copper Straight-Through | Access: `20` |
| 9–10 | `CLINICAL` `F0/5–F0/6` | `PATH-PC1`, `PATH-PC2` | Copper Straight-Through | Access: `30` |
| 11–12 | `SERVICES` `F0/1–F0/2` | `PHARM-PC1`, `PHARM-PC2` | Copper Straight-Through | Access: `40` |
| 13–14 | `SERVICES` `F0/3–F0/4` | `RECEP-PC1`, `RECEP-PC2` | Copper Straight-Through | Access: `50` |
| 15–16 | `SERVICES` `F0/5–F0/6` | `ADMIN-PC1`, `ADMIN-PC2` | Copper Straight-Through | Access: `60` |

## 12. Switch Configuration

Catalyst 2960 switches support IEEE 802.1Q exclusively, so `switchport trunk encapsulation dot1q` is omitted (Cisco IOS on 2960 rejects that command). All workstation and server ports enable `spanning-tree portfast` so ports enter the forwarding state immediately without delaying DHCP discovery.

Key trunk and access configuration excerpts (full files: [`configs/CORE_switch.cfg`](../configs/CORE_switch.cfg), [`configs/CLINICAL_switch.cfg`](../configs/CLINICAL_switch.cfg), [`configs/SERVICES_switch.cfg`](../configs/SERVICES_switch.cfg)):

```ios
! Example from CORE switch
interface GigabitEthernet0/1
 description Uplink to R1 G0/0 (Router-on-a-Stick)
 switchport mode trunk
 switchport trunk allowed vlan 10,20,30,40,50,60,70
 no shutdown

interface FastEthernet0/3
 description RECORDS Server (VLAN 70)
 switchport mode access
 switchport access vlan 70
 spanning-tree portfast
 no shutdown
```

## 13. Router-on-a-Stick Configuration

Router-on-a-Stick uses one physical interface (`GigabitEthernet0/0`) enabled with `no shutdown` and no IP address, paired with seven logical subinterfaces (`G0/0.10` through `G0/0.70`). Each subinterface binds to one IEEE 802.1Q VLAN tag and holds the first usable IP address of that subnet as the default gateway.

```ios
! Physical parent interface (full file: configs/R1_router.cfg)
interface GigabitEthernet0/0
 description 802.1Q Trunk to CORE GigabitEthernet0/1
 no ip address
 no shutdown

! Example departmental subinterface
interface GigabitEthernet0/0.10
 description OPD (VLAN 10)
 encapsulation dot1Q 10
 ip address 192.168.10.1 255.255.255.224

! Protected server subinterface with outbound ACL
interface GigabitEthernet0/0.70
 description Records Server (VLAN 70)
 encapsulation dot1Q 70
 ip address 192.168.10.193 255.255.255.224
 ip access-group ACL_RECORDS_OUT out
```

## 14. DHCP Implementation

Six IOS DHCP pools run on `R1` to automate addressing for all 12 client PCs via the DORA handshake (Discover, Offer, Request, Acknowledgment). The first nine usable addresses in every departmental subnet (the gateway plus eight reserved static addresses) are excluded from leasing. No DNS server is configured because clients access the server directly by IP (`http://192.168.10.194`), and no DHCP pool exists for VLAN 70 because `RECORDS` uses a static address.

```ios
! Example excluded range and pool for OPD (VLAN 10)
ip dhcp excluded-address 192.168.10.1 192.168.10.9
ip dhcp pool POOL_OPD
 network 192.168.10.0 255.255.255.224
 default-router 192.168.10.1
```

## 15. Patient-Records Server Implementation

The centralized `RECORDS` server (`Server-PT`) connects to `CORE FastEthernet0/3` in VLAN 70 with static addressing:

- **IPv4 Address:** `192.168.10.194`
- **Subnet Mask:** `255.255.255.224` (`/27`)
- **Default Gateway:** `192.168.10.193`
- **Service:** HTTP enabled on port 80 (`http://192.168.10.194`), serving [`server/index.html`](../server/index.html)

Using a static IP ensures clients and ACL rules always target a predictable destination. All records on the HTML page are **entirely fictitious** and exist solely to demonstrate HTTP reachability differences between authorized and unauthorized departments.

## 16. Extended ACL Configuration

A named extended IPv4 ACL (`ACL_RECORDS_OUT`) is applied **outbound** on `R1` `GigabitEthernet0/0.70`. Placing the ACL at this single egress point avoids duplicating identical rules across six inbound departmental subinterfaces and leaves normal inter-departmental traffic between VLANs 10–60 unaffected.

```ios
ip access-list extended ACL_RECORDS_OUT
 remark Allow OPD (VLAN 10) to Records Server
 permit ip 192.168.10.0 0.0.0.31 host 192.168.10.194
 remark Allow ICU (VLAN 20) to Records Server
 permit ip 192.168.10.32 0.0.0.31 host 192.168.10.194
 remark Allow Pathology (VLAN 30) to Records Server
 permit ip 192.168.10.64 0.0.0.31 host 192.168.10.194
 remark Deny Pharmacy (VLAN 40) to Records VLAN
 deny ip 192.168.10.96 0.0.0.31 192.168.10.192 0.0.0.31
 remark Deny Reception (VLAN 50) to Records VLAN
 deny ip 192.168.10.128 0.0.0.31 192.168.10.192 0.0.0.31
 remark Deny Administration (VLAN 60) to Records VLAN
 deny ip 192.168.10.160 0.0.0.31 192.168.10.192 0.0.0.31
 remark Explicit deny all other sources to Records VLAN
 deny ip any 192.168.10.192 0.0.0.31
```

Key design notes:
- **`permit ip`** is used so both ICMP (`ping`) and HTTP (`TCP/80`) tests pass for authorized departments while being blocked for unauthorized departments.
- **Explicit `deny` ACEs** precede the implicit `deny ip any any` so rule intent is readable and hit counters can be inspected in Cisco IOS.

## 17. Testing Methodology

Verification combines two strictly separated approaches:

1. **Automated Static Verification (executed via Python):** Deterministic config regeneration check (SHA-256 comparison against `configs/*.cfg`), static design validation (`scripts/validate_network.py`), and 13 positive/negative unit tests (`tests/test_network_validation.py`).
2. **Manual Dynamic Simulation Testing (reported by the project team):** Executed in Cisco Packet Tracer across Phases 3.1–3.7, culminating in 13 post-ACL connectivity and HTTP tests covering all six departments plus one ordinary inter-departmental ping (`Reception` → `OPD`).

## 18. Results and Discussion

- **Static audit:** All 5 validation categories passed (`subnets`, `gateways_dhcp_ips`, `vlans_ports`, `acl_policy`, `config_consistency`), all 4 generated IOS configs matched `configs/*.cfg` byte-for-byte, and all 13/13 unit tests passed in `0.055s`.
- **Reported Packet Tracer post-ACL tests:** All 13 reported tests passed — OPD, ICU, and Pathology successfully reached `192.168.10.194` via both ping and HTTP; Pharmacy, Reception, and Administration were blocked on both ping and HTTP; and normal inter-departmental routing (`Reception` → `OPD`) continued working. Full test records and scope disclaimers are documented in [`docs/TEST_RESULTS.md`](TEST_RESULTS.md).

These results demonstrate that outbound extended ACL enforcement at the Router-on-a-Stick server subinterface cleanly separates sensitive server access from ordinary departmental communication.

## 19. Project Limitations

- **Educational simulation only:** Built in Cisco Packet Tracer using fictitious patient records.
- **Subnet-level access control:** An IP-based ACL trusts the source subnet, not the individual user. Anyone physically connected to an OPD port obtains clinical access.
- **VLANs are not complete security:** Without Layer 3 filtering and endpoint authentication, VLANs alone only separate broadcast domains.
- **Unencrypted HTTP:** Used strictly for simulation demonstration; sensitive data must never traverse plain HTTP.
- **Single points of failure:** One router (`R1`) and one core switch (`CORE`) carry all inter-VLAN traffic.
- **Limited telemetry:** Live ACL hit counters and exact packet-loss metrics from Packet Tracer are not included in this repository.

## 20. Future Enhancements

- Replace HTTP with HTTPS/TLS and add user authentication / role-based access control (RBAC).
- Tighten `ACL_RECORDS_OUT` to least-privilege protocol/port rules (e.g., `permit tcp ... eq 443`).
- Deploy IEEE 802.1X port authentication, port security, DHCP snooping, and shutdown of unused switch ports.
- Migrate trunks away from default native VLAN 1 to a dedicated unused native VLAN.
- Introduce redundancy (dual core switches, EtherChannel uplinks, HSRP/VRRP gateway failover).
- Add centralized logging (Syslog), SNMP monitoring, and IDS/IPS inspection.

## 21. Conclusion

The Hospital Departmental Network achieves all academic and architectural goals of the PBL proposal. Through clean `/27` IPv4 subnetting, IEEE 802.1Q VLAN isolation, Router-on-a-Stick routing, centralized DHCP, and outbound extended ACL filtering, the network provides reliable departmental communication while enforcing subnet-based protection for the clinical records server. Automated Python validation and unit tests further ensure the specification, configurations, and documentation remain reproducible and internally consistent.

## 22. References

1. Cisco Systems, *Configure Inter-VLAN Routing with the Use of an External Router* (Document ID 14976).
2. Cisco Systems, *Configuring the Cisco IOS DHCP Server*, Cisco IOS IP Addressing Services Configuration Guide.
3. Cisco Systems, *Access Control Lists*, Cisco IOS Security Configuration Guide.
4. Cisco Networking Academy, *Packet Tracer — Create a Simple Network*.
5. Andrew S. Tanenbaum and David J. Wetherall, *Computer Networks*.
6. James F. Kurose and Keith W. Ross, *Computer Networking: A Top-Down Approach*.
