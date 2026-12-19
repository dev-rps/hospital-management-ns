# Hospital Departmental Network

A segmented, ACL-protected enterprise-style campus network designed for a multi-speciality hospital using Cisco 2911/2960 devices, IEEE 802.1Q VLANs, `/27` IPv4 subnetting, Router-on-a-Stick inter-VLAN routing, centralized DHCP, and extended IPv4 Access Control Lists — complemented by a standard-library Python specification validator, reproducible configuration generator, and automated unit test suite.

**Institution:** Brainware University — B.Tech CSE (Semester 5)  
**Course:** Computer Networks (`BTS59116`) | **Faculty:** Dr. Daizy Deb  
**Team:** Rudra Pratap Singh (`BWU/BTS/24/155`), Sandipan Biswas (`BWU/BTS/24/162`), Soumili Das (`BWU/BTS/24/176`)  
**Primary Source:** [Hospital_Departmental_Network_PBL (1).docx](Hospital_Departmental_Network_PBL%20(1).docx)

---

## Table of Contents

1. [Real-World Problem Statement](#1-real-world-problem-statement)
2. [Project Objectives](#2-project-objectives)
3. [Key Features](#3-key-features)
4. [System Architecture](#4-system-architecture)
5. [Hardware and Software Requirements](#5-hardware-and-software-requirements)
6. [Department-Wise VLAN Allocation](#6-department-wise-vlan-allocation)
7. [Subnetting and IP Addressing Table](#7-subnetting-and-ip-addressing-table)
8. [Physical Connection and Port Mapping](#8-physical-connection-and-port-mapping)
9. [Routing and DHCP Implementation](#9-routing-and-dhcp-implementation)
10. [ACL Security Policy and Access Matrix](#10-acl-security-policy-and-access-matrix)
11. [Authorized vs. Unauthorized Packet Flow](#11-authorized-vs-unauthorized-packet-flow)
12. [Project Directory Structure](#12-project-directory-structure)
13. [Getting Started and Prerequisites](#13-getting-started-and-prerequisites)
14. [Step-by-Step Cisco Packet Tracer Setup](#14-step-by-step-cisco-packet-tracer-setup)
15. [Python Validator and Config Generator](#15-python-validator-and-config-generator)
16. [Configuration Verification Commands](#16-configuration-verification-commands)
17. [Test Cases and Verification Results](#17-test-cases-and-verification-results)
18. [Troubleshooting Guide](#18-troubleshooting-guide)
19. [Technical Design Decisions and Alternatives](#19-technical-design-decisions-and-alternatives)
20. [Security Limitations and Future Improvements](#20-security-limitations-and-future-improvements)
21. [Computer Networks Concepts Demonstrated](#21-computer-networks-concepts-demonstrated)
22. [References](#22-references)

---

## 1. Real-World Problem Statement

A multi-speciality hospital hosts departments with sharply different operational roles and data sensitivity levels. Placing OPD, ICU, Pathology, Pharmacy, Reception, Administration, and a clinical records server on one flat LAN creates two core networking problems:

1. **Unbounded broadcast domains:** Broadcast traffic (ARP, DHCP) from every department floods every switch port unnecessarily.
2. **Unrestricted lateral reachability:** Any ordinary workstation in Reception, Pharmacy, or Administration can reach the confidential clinical records server directly.

This project answers the PBL driving question: *how can we design and implement a hospital departmental network that provides reliable communication and automatic IP allocation while ensuring that only authorized departments can reach confidential patient records, using standard networking concepts and simulated Cisco devices?*

---

## 2. Project Objectives

| Objective | Measurable Success Criterion |
|---|---|
| Separate departmental LANs | 6 departmental VLANs (10–60) plus 1 dedicated server VLAN (70); access ports assigned accurately. |
| Subnet the IPv4 space | 7 distinct `/27` subnets + 1 reserved `/27` from `192.168.10.0/24`; zero address overlap. |
| Configure routing and switching | IEEE 802.1Q trunks carry only intended VLANs; router subinterfaces act as default gateways. |
| Automate address allocation | All 12 client PCs receive valid IP, `/27` mask, and gateway via DHCP. |
| Protect clinical records | OPD, ICU, and Pathology reach `192.168.10.194`; Pharmacy, Reception, and Administration are denied. |
| Verify and document honestly | Automated static checks executed; manual Packet Tracer tests documented as pending until run. |

---

## 3. Key Features

- **Single source of truth:** [`network/network_spec.json`](network/network_spec.json) defines every VLAN, subnet, DHCP pool, port mapping, link, and ACL rule.
- **Deterministic Cisco IOS configs:** Generated reproducibly via [`scripts/generate_configs.py`](scripts/generate_configs.py) into [`configs/`](configs/).
- **Zero-dependency Python validator:** Validates subnet math, overlaps, gateways, DHCP exclusions, duplicate IPs, VLAN/port mappings, ACL policy logic, and config drift.
- **Automated unit tests:** 13 tests (5 positive, 8 negative defect-injection cases) in [`tests/test_network_validation.py`](tests/test_network_validation.py).
- **Self-contained demo server page:** [`server/index.html`](server/index.html) with entirely fictitious patient records for Packet Tracer's `Server-PT` HTTP service.
- **Viva-ready documentation:** Concept explanations, command reference, and 20 likely viva Q&A in [`docs/PROJECT_UNDERSTANDING.md`](docs/PROJECT_UNDERSTANDING.md).

---

## 4. System Architecture

The network uses a **hierarchical star topology**: one core switch (`CORE`) aggregates the router (`R1`), two departmental access switches (`CLINICAL` and `SERVICES`), and the dedicated records server (`RECORDS`).

```mermaid
flowchart TB
    R1["R1 (Cisco 2911)<br/>Router-on-a-Stick | DHCP | ACL_RECORDS_OUT<br/>G0/0.10 – G0/0.70"]

    CORE["CORE (Cisco 2960)<br/>Core Distribution Switch<br/>VLANs: 10, 20, 30, 40, 50, 60, 70"]

    RECORDS["RECORDS (Server-PT)<br/>Static IP: 192.168.10.194/27<br/>GW: 192.168.10.193 | VLAN 70"]

    CLINICAL["CLINICAL (Cisco 2960)<br/>Access Switch<br/>VLANs: 10, 20, 30"]

    SERVICES["SERVICES (Cisco 2960)<br/>Access Switch<br/>VLANs: 40, 50, 60"]

    OPD["OPD (VLAN 10)<br/>192.168.10.0/27<br/>2 PCs (DHCP)"]
    ICU["ICU (VLAN 20)<br/>192.168.10.32/27<br/>2 PCs (DHCP)"]
    PATH["Pathology (VLAN 30)<br/>192.168.10.64/27<br/>2 PCs (DHCP)"]

    PHARM["Pharmacy (VLAN 40)<br/>192.168.10.96/27<br/>2 PCs (DHCP)"]
    RECEP["Reception (VLAN 50)<br/>192.168.10.128/27<br/>2 PCs (DHCP)"]
    ADMIN["Administration (VLAN 60)<br/>192.168.10.160/27<br/>2 PCs (DHCP)"]

    R1 ---|"R1 G0/0 ↔ CORE G0/1<br/>802.1Q Trunk: 10–70"| CORE
    CORE ---|"F0/3 ↔ F0<br/>Access: VLAN 70"| RECORDS
    CORE ---|"F0/1 ↔ F0/24<br/>Trunk: 10,20,30"| CLINICAL
    CORE ---|"F0/2 ↔ F0/24<br/>Trunk: 40,50,60"| SERVICES

    CLINICAL ---|"F0/1–2"| OPD
    CLINICAL ---|"F0/3–4"| ICU
    CLINICAL ---|"F0/5–6"| PATH

    SERVICES ---|"F0/1–2"| PHARM
    SERVICES ---|"F0/3–4"| RECEP
    SERVICES ---|"F0/5–6"| ADMIN
```

Standalone topology and sequence diagrams are maintained in [`diagrams/topology.md`](diagrams/topology.md) and [`diagrams/access_control_flow.md`](diagrams/access_control_flow.md).

---

## 5. Hardware and Software Requirements

| Component | Qty | Model / Version | Purpose |
|---|---|---|---|
| Router | 1 | Cisco 2911 | Inter-VLAN routing, DHCP server, ACL enforcement |
| Switches | 3 | Cisco Catalyst 2960-24TT | `CORE` distribution + `CLINICAL` and `SERVICES` access |
| Client PCs | 12 | `PC-PT` | Two DHCP workstations per department |
| Server | 1 | `Server-PT` | Static-IP simulated HTTP clinical records server |
| Simulator | 1 | Cisco Packet Tracer | Topology build, CLI configuration, packet verification |
| Validation Runtime | 1 | Python 3.8+ (stdlib only) | Design validation, config generation, unit tests |

---

## 6. Department-Wise VLAN Allocation

| VLAN ID | VLAN Name | Department | Operational Role | Access Switch | Records Server Policy |
|---|---|---|---|---|---|
| 10 | `OPD` | OPD | Consultation and diagnosis | `CLINICAL` | **Permit** |
| 20 | `ICU` | ICU | Critical patient care | `CLINICAL` | **Permit** |
| 30 | `PATHOLOGY` | Pathology | Diagnostic tests | `CLINICAL` | **Permit** |
| 40 | `PHARMACY` | Pharmacy | Medicine dispensing | `SERVICES` | **Deny** |
| 50 | `RECEPTION` | Reception | Patient registration | `SERVICES` | **Deny** |
| 60 | `ADMINISTRATION` | Administration | Administrative tasks | `SERVICES` | **Deny** |
| 70 | `RECORDS` | Records Server | Simulated clinical records service | `CORE` | Destination VLAN |

---

## 7. Subnetting and IP Addressing Table

**Base network:** `192.168.10.0/24`  
Borrowing **3 host bits** produces `2^3 = 8` equal `/27` subnets (`255.255.255.224`, wildcard `0.0.0.31`, block size `32`, `30` usable hosts each). In every departmental subnet, the first usable address is the default gateway and the next 8 usable addresses are excluded from DHCP for future static devices.

| Department | VLAN | Subnet (CIDR) | Gateway | Excluded Range | Client DHCP Pool / Static | Broadcast |
|---|---|---|---|---|---|---|
| OPD | 10 | `192.168.10.0/27` | `.1` | `.1–.9` | `.10–.30` (DHCP) | `.31` |
| ICU | 20 | `192.168.10.32/27` | `.33` | `.33–.41` | `.42–.62` (DHCP) | `.63` |
| Pathology | 30 | `192.168.10.64/27` | `.65` | `.65–.73` | `.74–.94` (DHCP) | `.95` |
| Pharmacy | 40 | `192.168.10.96/27` | `.97` | `.97–.105` | `.106–.126` (DHCP) | `.127` |
| Reception | 50 | `192.168.10.128/27` | `.129` | `.129–.137` | `.138–.158` (DHCP) | `.159` |
| Administration | 60 | `192.168.10.160/27` | `.161` | `.161–.169` | `.170–.190` (DHCP) | `.191` |
| Records Server | 70 | `192.168.10.192/27` | `.193` | N/A | `.194` (Static) | `.223` |
| Reserved | — | `192.168.10.224/27` | — | — | Future expansion | `.255` |

---

## 8. Physical Connection and Port Mapping

Total links: **16 Ethernet cables** (3 IEEE 802.1Q trunks, 12 workstation access links, 1 server access link).

| Source Device & Port | Destination Device & Port | Cable Type | Mode / VLANs |
|---|---|---|---|
| `R1` `G0/0` | `CORE` `G0/1` | Copper Straight-Through | Trunk: `10,20,30,40,50,60,70` |
| `CORE` `F0/1` | `CLINICAL` `F0/24` | Copper Cross-Over | Trunk: `10,20,30` |
| `CORE` `F0/2` | `SERVICES` `F0/24` | Copper Cross-Over | Trunk: `40,50,60` |
| `CORE` `F0/3` | `RECORDS` `FastEthernet0` | Copper Straight-Through | Access: `70` |
| `CLINICAL` `F0/1–2` | `OPD-PC1`, `OPD-PC2` | Copper Straight-Through | Access: `10` |
| `CLINICAL` `F0/3–4` | `ICU-PC1`, `ICU-PC2` | Copper Straight-Through | Access: `20` |
| `CLINICAL` `F0/5–6` | `PATH-PC1`, `PATH-PC2` | Copper Straight-Through | Access: `30` |
| `SERVICES` `F0/1–2` | `PHARM-PC1`, `PHARM-PC2` | Copper Straight-Through | Access: `40` |
| `SERVICES` `F0/3–4` | `RECEP-PC1`, `RECEP-PC2` | Copper Straight-Through | Access: `50` |
| `SERVICES` `F0/5–6` | `ADMIN-PC1`, `ADMIN-PC2` | Copper Straight-Through | Access: `60` |

---

## 9. Routing and DHCP Implementation

**Why Router-on-a-Stick?**  
Inter-VLAN communication requires a Layer 3 device. Instead of consuming seven physical router interfaces (impossible on a stock Cisco 2911), one physical trunk (`R1 G0/0`) hosts seven logical IEEE 802.1Q subinterfaces (`G0/0.10` through `G0/0.70`), each terminating one VLAN with the first usable address of its `/27` subnet.

**Why Central DHCP + Static Server IP?**  
Manual IP configuration across workstations does not scale and invites duplicate IP faults. Six IOS DHCP pools (`POOL_OPD`, `POOL_ICU`, `POOL_PATHOLOGY`, `POOL_PHARMACY`, `POOL_RECEPTION`, `POOL_ADMIN`) run on `R1` to lease addresses automatically via DORA (Discover, Offer, Request, Acknowledgment), while `RECORDS` keeps static IP `192.168.10.194/27` so clients and ACL rules always target a fixed destination.

See the complete generated configurations:
- [`configs/R1_router.cfg`](configs/R1_router.cfg)
- [`configs/CORE_switch.cfg`](configs/CORE_switch.cfg)
- [`configs/CLINICAL_switch.cfg`](configs/CLINICAL_switch.cfg)
- [`configs/SERVICES_switch.cfg`](configs/SERVICES_switch.cfg)

---

## 10. ACL Security Policy and Access Matrix

Named extended IPv4 ACL **`ACL_RECORDS_OUT`** is applied **outbound** on `R1` subinterface `GigabitEthernet0/0.70` (traffic egressing toward VLAN 70). Placing the ACL at this single choke point avoids duplicating rules across six inbound departmental subinterfaces.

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

| Source VLAN | Department | Destination | Policy | Rationale |
|---|---|---|---|---|
| 10 | OPD | `192.168.10.194` | **Permit** | Clinical consultation |
| 20 | ICU | `192.168.10.194` | **Permit** | Critical care |
| 30 | Pathology | `192.168.10.194` | **Permit** | Diagnostic support |
| 40 | Pharmacy | `192.168.10.194` | **Deny** | No full-record access |
| 50 | Reception | `192.168.10.194` | **Deny** | No full-record access |
| 60 | Administration | `192.168.10.194` | **Deny** | No full-record access |

---

## 11. Authorized vs. Unauthorized Packet Flow

- **Authorized (`OPD-PC1` → `RECORDS`):** `OPD-PC1` sends to gateway `192.168.10.1` → `CLINICAL` tags VLAN 10 → `CORE` trunks to `R1` → `R1` routes from `G0/0.10` to `G0/0.70` → `ACL_RECORDS_OUT` matches **seq 10 (permit)** → forwarded to `RECORDS` (`192.168.10.194`) → reply returns to `OPD-PC1`.
- **Unauthorized (`RECEP-PC1` → `RECORDS`):** `RECEP-PC1` sends to gateway `192.168.10.129` → `SERVICES` tags VLAN 50 → `CORE` trunks to `R1` → `R1` evaluates `ACL_RECORDS_OUT` on `G0/0.70 out` → matches **seq 50 (deny)** → packet dropped before reaching VLAN 70.
- **Unrestricted non-server routing (`RECEP-PC1` → `OPD-PC1`):** Routed between `G0/0.50` and `G0/0.10`; never traverses `G0/0.70`, so normal inter-departmental connectivity continues working.

---

## 12. Project Directory Structure

```text
hospital_management_network/
├── configs/
│   ├── R1_router.cfg               # Router-on-a-stick, DHCP pools, ACL_RECORDS_OUT
│   ├── CORE_switch.cfg             # Core switch VLANs 10–70, trunks, server port
│   ├── CLINICAL_switch.cfg         # Access switch VLANs 10–30 (OPD, ICU, Pathology)
│   └── SERVICES_switch.cfg         # Access switch VLANs 40–60 (Pharmacy, Reception, Admin)
├── network/
│   └── network_spec.json           # Centralized single source of truth
├── scripts/
│   ├── generate_configs.py         # Deterministic IOS config generator
│   └── validate_network.py         # Static network & config drift validator
├── tests/
│   └── test_network_validation.py  # Automated unit tests (positive & negative)
├── server/
│   └── index.html                  # Fictitious clinical records page for Server-PT
├── diagrams/
│   ├── topology.md                 # Mermaid topology diagram
│   └── access_control_flow.md      # Mermaid ACL matrix & packet-flow diagrams
├── docs/
│   ├── DESIGN_VALIDATION.md        # Proposal audit & documented engineering decisions
│   ├── PACKET_TRACER_GUIDE.md      # Step-by-step manual Packet Tracer build guide
│   ├── TEST_PLAN.md                # Static results + manual Packet Tracer checklist
│   └── PROJECT_UNDERSTANDING.md    # Beginner guide + 20 viva Q&A
├── screenshots/
│   └── README.md                   # Guide for saving actual Packet Tracer evidence
├── requirements.txt                # Notes Python stdlib-only requirement
├── .gitignore
└── README.md
```

---

## 13. Getting Started and Prerequisites

- **Python 3.8 or newer** (no `pip install` needed; uses only standard library modules `ipaddress`, `json`, `pathlib`, `argparse`, `unittest`).
- **Cisco Packet Tracer** (for manual topology construction and dynamic verification).

---

## 14. Step-by-Step Cisco Packet Tracer Setup

Because Cisco Packet Tracer GUI automation is not available in this environment, **no `.pkt` file has been fabricated**. Follow the full step-by-step guide in [`docs/PACKET_TRACER_GUIDE.md`](docs/PACKET_TRACER_GUIDE.md):

1. Place `R1` (`2911`), `CORE`/`CLINICAL`/`SERVICES` (`2960-24TT`), 12 `PC-PT` devices, and `RECORDS` (`Server-PT`).
2. Wire all 16 Ethernet links exactly as listed in [Section 8](#8-physical-connection-and-port-mapping).
3. Paste each switch config (`CORE`, `CLINICAL`, `SERVICES`) and router config (`R1`) into its **CLI** tab.
4. Configure `RECORDS` with static IP `192.168.10.194`, mask `255.255.255.224`, gateway `192.168.10.193`, and load [`server/index.html`](server/index.html) into **Services → HTTP → `index.html`**.
5. Set all 12 PCs to **DHCP** and verify leases.
6. Run baseline test `T04` (ACL disabled), re-enable `ACL_RECORDS_OUT`, run `T05`–`T08`, and save as `Hospital_Departmental_Network.pkt`.

---

## 15. Python Validator and Config Generator

Regenerate all four Cisco IOS configuration files from `network/network_spec.json`:

```powershell
python scripts/generate_configs.py
```

Run the static validator across subnets, overlaps, gateways, DHCP pools/exclusions, duplicate IPs, VLAN/port assignments, ACL evaluation, and config consistency:

```powershell
python scripts/validate_network.py
```

Run the automated unit test suite (positive and negative cases):

```powershell
python -m unittest discover -s tests -v
```

> **Scope distinction:** These scripts validate design math, policy logic, and generated config text statically. They do **not** simulate Layer 2 switching, ARP, DHCP DORA handshakes, or live packet forwarding — those must be verified manually in Cisco Packet Tracer.

---

## 16. Configuration Verification Commands

| Device | Command | Purpose |
|---|---|---|
| Switches | `show vlan brief` | Confirm VLANs exist and access ports belong to the right VLAN. |
| Switches | `show interfaces trunk` | Verify active 802.1Q trunks and allowed VLAN lists. |
| `R1` | `show ip interface brief` | Confirm `G0/0.10`–`G0/0.70` are `up/up` with correct gateway IPs. |
| `R1` | `show ip route` | Verify all 7 connected `/27` routes appear in the routing table. |
| `R1` | `show ip dhcp binding` | Confirm all 12 client PCs received valid non-overlapping leases. |
| `R1` | `show access-lists ACL_RECORDS_OUT` | Inspect rule order and permit/deny match counters. |

---

## 17. Test Cases and Verification Results

Full details are tracked in [`docs/TEST_PLAN.md`](docs/TEST_PLAN.md).

### Automated Static Validation (Executed)

| ID | Check | Actual Result | Status |
|---|---|---|---|
| S01 | `/27` subnet math, network/broadcast, zero overlap | Zero errors | **PASS** |
| S02 | Gateways, DHCP exclusions, pool bounds, duplicate IPs | Zero errors | **PASS** |
| S03 | VLAN definitions, switch ports, trunks, 16 links | Zero errors | **PASS** |
| S04 | Sequential ACL policy simulation (`ACL_RECORDS_OUT`) | Zero errors | **PASS** |
| S05 | Consistency between JSON spec and `configs/*.cfg` | Zero errors | **PASS** |
| S06 | Unit tests (`tests/test_network_validation.py`) | `Ran 13 tests in 0.052s — OK` | **PASS** |

### Manual Cisco Packet Tracer Tests (Not Yet Executed)

| ID | Test Description | Expected Result | Status |
|---|---|---|---|
| T01 | Inspect VLAN memberships and trunks | Active trunks with intended VLAN lists | **Pending manual verification** |
| T02 | Request DHCP on all 12 PCs | 12 valid leases; no duplicates | **Pending manual verification** |
| T03 | Ping same-VLAN peer and local gateway | Successful replies in all 6 VLANs | **Pending manual verification** |
| T04 | Browse `http://192.168.10.194` before ACL | All 6 departments reach demo page | **Pending manual verification** |
| T05 | Ping & HTTP from OPD, ICU, Pathology (with ACL) | All 3 succeed | **Pending manual verification** |
| T06 | Ping & HTTP from Pharmacy, Reception, Admin (with ACL) | All 3 blocked | **Pending manual verification** |
| T07 | Inter-VLAN ping outside VLAN 70 (with ACL) | Succeeds normally | **Pending manual verification** |
| T08 | Inspect `show access-lists ACL_RECORDS_OUT` | Permit and deny rules show match counts | **Pending manual verification** |

---

## 18. Troubleshooting Guide

| Symptom | Likely Cause | Fix |
|---|---|---|
| PC gets APIPA address (`169.254.x.x`) | Trunk missing VLAN, `R1 G0/0` is `shutdown`, or wrong access VLAN | Check `show interfaces trunk` and `show ip interface brief`; enable `spanning-tree portfast` on PC ports. |
| Authorized dept cannot reach `192.168.10.194` | `RECORDS` wrong gateway/IP, HTTP service off, or ACL rule wildcard typo | Verify `RECORDS` is `192.168.10.194/27` GW `.193`, HTTP is **On**, and check `show access-lists`. |
| Unauthorized dept can still reach server | ACL not bound outbound on `G0/0.70` | Verify `ip access-group ACL_RECORDS_OUT out` appears under `interface GigabitEthernet0/0.70`. |
| Switch rejects `encapsulation dot1q` | Catalyst 2960 supports only 802.1Q | Omit that command on 2960 switches; use `switchport mode trunk` directly. |
| First ping times out | Normal initial ARP resolution | Repeat the ping; subsequent packets succeed. |

---

## 19. Technical Design Decisions and Alternatives

Full audit findings are recorded in [`docs/DESIGN_VALIDATION.md`](docs/DESIGN_VALIDATION.md).

| Decision | Why Chosen | Alternative Considered |
|---|---|---|
| VLANs on 3 switches | Logical broadcast isolation without buying 6 departmental switches | Flat LAN (poor isolation) or 1 switch per dept (excessive cost) |
| Router-on-a-Stick | One physical link serves all 7 VLAN gateways | Layer 3 switch SVIs (unnecessary hardware change from proposal) |
| Equal `/27` subnets | Simple, uniform mask with spare capacity and 1 reserved block | VLSM (useful if department sizes varied significantly) |
| Explicit `deny` rules in ACL | Clear, observable match counters in Packet Tracer (`T08`) | Implicit deny only (same filtering, weaker visibility) |
| `permit ip` in `ACL_RECORDS_OUT` | Satisfies both ICMP (`ping`) and HTTP tests in `T05`/`T06` | `permit tcp ... eq 443` (preferred in production) |

---

## 20. Security Limitations and Future Improvements

- **IP-level trust only:** ACLs check source IP, not user identity. Production hospitals require 802.1X, role-based authentication (RBAC), and application-level authorization.
- **Unencrypted HTTP:** Used solely for demonstration with fictitious data. Production systems require HTTPS/TLS.
- **Single point of failure:** One router (`R1`) and one core switch (`CORE`). Future iterations can add HSRP/VRRP, redundant uplinks (EtherChannel), and dual core switches.
- **Switch hardening:** Unused ports should be shut down and assigned to a blackhole VLAN; a dedicated unused native VLAN should replace VLAN 1; port security and DHCP snooping should be enabled.

---

## 21. Computer Networks Concepts Demonstrated

- Layer 2 switching, MAC learning, and broadcast domain isolation (VLANs)
- IEEE 802.1Q trunking and frame tagging
- Classless Inter-Domain Routing (CIDR) and `/27` IPv4 subnetting
- Inter-VLAN routing via Router-on-a-Stick subinterfaces
- Dynamic Host Configuration Protocol (DHCP DORA lifecycle and exclusions)
- Stateless packet filtering using named extended IPv4 ACLs and wildcard masks
- Infrastructure-as-code basics: centralized JSON spec, config generation, and automated static validation

---

## 22. References

1. Cisco Systems, *Configure Inter-VLAN Routing with the Use of an External Router* (Document ID 14976).
2. Cisco Systems, *Configuring the Cisco IOS DHCP Server*, Cisco IOS IP Addressing Services Configuration Guide.
3. Cisco Systems, *Access Control Lists*, Cisco IOS Security Configuration Guide.
4. Cisco Networking Academy, *Packet Tracer — Create a Simple Network*.
5. Andrew S. Tanenbaum and David J. Wetherall, *Computer Networks*.
6. James F. Kurose and Keith W. Ross, *Computer Networking: A Top-Down Approach*.
