# Hospital Departmental Network

A segmented, ACL-protected campus network simulation for a multi-speciality hospital built in **Cisco Packet Tracer** for the B.Tech CSE **Computer Networks (`BTS59116`)** Project-Based Learning (PBL) course at **Brainware University**.

The architecture isolates six hospital departments and one centralized patient-records server into seven IEEE 802.1Q VLANs backed by `/27` IPv4 subnets, uses Router-on-a-Stick for inter-VLAN routing and DHCP leasing, and enforces subnet-based access control via an extended IPv4 ACL. A standard-library Python specification validator, reproducible configuration generator, and automated unit test suite accompany the network configs.

> **Academic Simulation Notice:** This is an educational proof-of-concept simulation using entirely fictitious patient data over plain HTTP. It demonstrates subnet-level network access control (VLANs + extended ACLs), not a production-ready hospital deployment.

---

## Table of Contents

- [Real-World Scenario and Problem Statement](#real-world-scenario-and-problem-statement)
- [Project Objectives](#project-objectives)
- [Main Network Topology Diagram](#main-network-topology-diagram)
- [Hardware and Software Requirements](#hardware-and-software-requirements)
- [Departmental VLAN Architecture](#departmental-vlan-architecture)
- [Subnetting Strategy and IP Addressing Table](#subnetting-strategy-and-ip-addressing-table)
- [Physical Port Mapping](#physical-port-mapping)
- [Router-on-a-Stick and DHCP Summary](#router-on-a-stick-and-dhcp-summary)
- [Patient-Records Server Functionality](#patient-records-server-functionality)
- [Extended ACL Security Policy](#extended-acl-security-policy)
- [Practical Implementation Stages](#practical-implementation-stages)
- [Testing and Validation Summary](#testing-and-validation-summary)
- [Repository Directory Structure](#repository-directory-structure)
- [Reproducing the Project](#reproducing-the-project)
- [Limitations and Future Improvements](#limitations-and-future-improvements)
- [Team Information](#team-information)
- [References](#references)

---

## Real-World Scenario and Problem Statement

In a multi-speciality hospital, different departments perform different functions and require different levels of access to clinical information:

- **Clinical departments (OPD, ICU, Pathology)** consult, monitor, and update diagnostic records.
- **Support departments (Pharmacy, Reception, Administration)** require routine network connectivity without unrestricted access to full clinical records in this model.

Connecting all workstations and the patient-records server to a single flat LAN floods every port with broadcast traffic (ARP, DHCP) and allows any non-clinical workstation to reach the sensitive records server directly. This project resolves both issues through logical VLAN segmentation, structured IPv4 subnetting, controlled Layer 3 routing, automated DHCP addressing, and outbound extended ACL filtering.

---

## Project Objectives

1. Segment six hospital departments (`VLAN 10–60`) and one records server (`VLAN 70`) into independent broadcast domains.
2. Divide `192.168.10.0/24` into non-overlapping `/27` subnets with one reserved `/27` block for future expansion.
3. Configure IEEE 802.1Q trunking across core and access switches and Router-on-a-Stick subinterfaces on `R1`.
4. Automate IPv4 addressing for all 12 client PCs via centralized DHCP pools with gateway and static reserve exclusions.
5. Host a static-IP demonstration HTTP server (`192.168.10.194`) containing fictitious patient records.
6. Restrict records-server access to OPD, ICU, and Pathology using an extended IPv4 ACL applied outbound on `GigabitEthernet0/0.70`.
7. Maintain reproducible configuration generation and automated static validation in Python alongside documented manual Packet Tracer results.

---

## Main Network Topology Diagram

![Hospital Departmental Network Topology](diagrams/network_topology.svg)

The network contains **17 devices** and **16 Ethernet connections** arranged in a hierarchical star topology: one Cisco 2911 router (`R1`), one core switch (`CORE`), two access switches (`CLINICAL` and `SERVICES`), 12 DHCP client PCs, and one static-IP records server (`RECORDS`).

---

## Hardware and Software Requirements

| Component | Qty | Model / Runtime | Role |
|---|---|---|---|
| Router | 1 | Cisco 2911 (`R1`) | Router-on-a-Stick, DHCP server, ACL enforcement |
| Switches | 3 | Cisco Catalyst 2960-24TT | `CORE` distribution + `CLINICAL` and `SERVICES` access |
| Client PCs | 12 | `PC-PT` | Two DHCP workstations per department |
| Server | 1 | `Server-PT` (`RECORDS`) | Static-IP HTTP demonstration records server |
| Simulator | 1 | Cisco Packet Tracer | Topology simulation and IOS CLI |
| Automation | 1 | Python 3.8+ (stdlib only) | Config generation, static validation, unit tests |

---

## Departmental VLAN Architecture

| VLAN | Name | Department | Switch | Operational Role | Records Server Access |
|---|---|---|---|---|---|
| 10 | `OPD` | OPD | `CLINICAL` | Consultation and diagnosis | **Allowed** |
| 20 | `ICU` | ICU | `CLINICAL` | Critical patient care | **Allowed** |
| 30 | `PATHOLOGY` | Pathology | `CLINICAL` | Diagnostic tests | **Allowed** |
| 40 | `PHARMACY` | Pharmacy | `SERVICES` | Medicine dispensing | **Denied** |
| 50 | `RECEPTION` | Reception | `SERVICES` | Patient registration | **Denied** |
| 60 | `ADMINISTRATION` | Administration | `SERVICES` | Administrative tasks | **Denied** |
| 70 | `RECORDS` | Records Server | `CORE` | Centralized demonstration service | Protected destination |

---

## Subnetting Strategy and IP Addressing Table

**Base network:** `192.168.10.0/24`  
Borrowing **3 host bits** creates `2^3 = 8` equal `/27` subnets (`255.255.255.224`, wildcard `0.0.0.31`, block size `32`, `30` usable host addresses each). Seven subnets are allocated to VLANs `10–70` and one subnet (`192.168.10.224/27`) is reserved for future expansion. The first usable address in each subnet is the default gateway; the next eight usable addresses are excluded from DHCP for future static devices.

| VLAN | Department | Subnet (CIDR) | Gateway | Excluded Range | Client DHCP / Static | Broadcast |
|---|---|---|---|---|---|---|
| 10 | OPD | `192.168.10.0/27` | `192.168.10.1` | `.1–.9` | `.10–.30` (DHCP) | `192.168.10.31` |
| 20 | ICU | `192.168.10.32/27` | `192.168.10.33` | `.33–.41` | `.42–.62` (DHCP) | `192.168.10.63` |
| 30 | Pathology | `192.168.10.64/27` | `192.168.10.65` | `.65–.73` | `.74–.94` (DHCP) | `192.168.10.95` |
| 40 | Pharmacy | `192.168.10.96/27` | `192.168.10.97` | `.97–.105` | `.106–.126` (DHCP) | `192.168.10.127` |
| 50 | Reception | `192.168.10.128/27` | `192.168.10.129` | `.129–.137` | `.138–.158` (DHCP) | `192.168.10.159` |
| 60 | Administration | `192.168.10.160/27` | `192.168.10.161` | `.161–.169` | `.170–.190` (DHCP) | `192.168.10.191` |
| 70 | Records Server | `192.168.10.192/27` | `192.168.10.193` | N/A | `.194` (Static) | `192.168.10.223` |
| — | Reserved | `192.168.10.224/27` | — | — | Future expansion | `192.168.10.255` |

---

## Physical Port Mapping

| Source Device / Port | Destination Device / Port | Cable Type | Mode / VLANs |
|---|---|---|---|
| `R1` `GigabitEthernet0/0` | `CORE` `GigabitEthernet0/1` | Copper Straight-Through | Trunk: `10,20,30,40,50,60,70` |
| `CORE` `FastEthernet0/1` | `CLINICAL` `FastEthernet0/24` | Copper Cross-Over | Trunk: `10,20,30` |
| `CORE` `FastEthernet0/2` | `SERVICES` `FastEthernet0/24` | Copper Cross-Over | Trunk: `40,50,60` |
| `CORE` `FastEthernet0/3` | `RECORDS` `FastEthernet0` | Copper Straight-Through | Access: `70` |
| `CLINICAL` `F0/1–F0/2` | `OPD-PC1`, `OPD-PC2` | Copper Straight-Through | Access: `10` |
| `CLINICAL` `F0/3–F0/4` | `ICU-PC1`, `ICU-PC2` | Copper Straight-Through | Access: `20` |
| `CLINICAL` `F0/5–F0/6` | `PATH-PC1`, `PATH-PC2` | Copper Straight-Through | Access: `30` |
| `SERVICES` `F0/1–F0/2` | `PHARM-PC1`, `PHARM-PC2` | Copper Straight-Through | Access: `40` |
| `SERVICES` `F0/3–F0/4` | `RECEP-PC1`, `RECEP-PC2` | Copper Straight-Through | Access: `50` |
| `SERVICES` `F0/5–F0/6` | `ADMIN-PC1`, `ADMIN-PC2` | Copper Straight-Through | Access: `60` |

---

## Router-on-a-Stick and DHCP Summary

- **Inter-VLAN Routing:** `R1` terminates all seven VLANs on logical subinterfaces `GigabitEthernet0/0.10` through `GigabitEthernet0/0.70` using IEEE 802.1Q encapsulation over a single physical trunk (`G0/0`).
- **DHCP Leasing:** Six Cisco IOS DHCP pools (`POOL_OPD`, `POOL_ICU`, `POOL_PATHOLOGY`, `POOL_PHARMACY`, `POOL_RECEPTION`, `POOL_ADMIN`) run on `R1` and automatically assign IP addresses, `/27` masks, and default gateways via DORA (Discover, Offer, Request, Acknowledgment). VLAN 70 has no DHCP pool because `RECORDS` uses a static IP.
- **Catalyst 2960 Note:** `switchport trunk encapsulation dot1q` is omitted on all switch configs because Cisco 2960 switches support IEEE 802.1Q exclusively.

Full IOS configuration files:
- [`configs/R1_router.cfg`](configs/R1_router.cfg)
- [`configs/CORE_switch.cfg`](configs/CORE_switch.cfg)
- [`configs/CLINICAL_switch.cfg`](configs/CLINICAL_switch.cfg)
- [`configs/SERVICES_switch.cfg`](configs/SERVICES_switch.cfg)

---

## Patient-Records Server Functionality

The `RECORDS` server (`Server-PT`) is configured statically with IP `192.168.10.194`, subnet mask `255.255.255.224`, and gateway `192.168.10.193`. Its HTTP service serves [`server/index.html`](server/index.html) at `http://192.168.10.194`, displaying entirely fictitious patient records solely to verify department-based reachability in Packet Tracer.

---

## Extended ACL Security Policy

Named extended IPv4 ACL **`ACL_RECORDS_OUT`** is applied **outbound** on `R1` `GigabitEthernet0/0.70`. Placing the ACL at this single egress interface eliminates duplicate rules across six inbound departmental subinterfaces while leaving normal inter-departmental routing between VLANs `10–60` unaffected.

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

---

## Practical Implementation Stages

| Stage | Activity | Status |
|---|---|---|
| Phase 3.1 | Device placement and naming (17 devices) | Completed manually in Packet Tracer |
| Phase 3.2 | Physical network cabling (16 Ethernet links) | Completed manually in Packet Tracer |
| Phase 3.3 | VLAN and switch configuration (`CORE`, `CLINICAL`, `SERVICES`) | Completed manually in Packet Tracer |
| Phase 3.4 | Router-on-a-stick and inter-VLAN routing (`R1`) | Completed manually in Packet Tracer |
| Phase 3.5 | DHCP pools and automatic IP allocation (12 PCs) | Completed manually in Packet Tracer |
| Phase 3.6 | Patient-records HTTP server setup (`192.168.10.194`) | Completed manually in Packet Tracer |
| Phase 3.7 | Extended ACL security configuration (`ACL_RECORDS_OUT`) | Completed manually in Packet Tracer |
| Phase 4 | Final static audit & automated Python verification | Completed (see [`docs/TEST_RESULTS.md`](docs/TEST_RESULTS.md)) |
| Phase 5 | Final academic documentation & viva preparation | Completed |

---

## Testing and Validation Summary

Verification results are strictly separated by source. Full tables are in [`docs/TEST_RESULTS.md`](docs/TEST_RESULTS.md).

- **Automated static validation (executed directly via Python):**
  - Config reproducibility check (`generate_configs.py --output-root <temp>`): SHA-256 `MATCH` for all 4 `.cfg` files.
  - Design & config audit (`scripts/validate_network.py`): `[PASS]` across `subnets`, `gateways_dhcp_ips`, `vlans_ports`, `acl_policy`, and `config_consistency`.
  - Unit tests (`tests/test_network_validation.py`): `Ran 13 tests in 0.055s — OK` (5 positive + 8 negative defect-injection cases).
- **Manual Packet Tracer post-ACL tests (user-reported):**
  - `13/13` tests reported as passed: 6 departmental pings to `192.168.10.194` (OPD/ICU/Pathology allowed; Pharmacy/Reception/Admin denied), 6 departmental HTTP access checks (same policy), and 1 ordinary inter-departmental ping (`Reception` → `OPD`) confirming general routing remains intact.
- **Not directly inspected in this environment:** Live CLI outputs from Packet Tracer (`show access-lists` hit counters, `show ip dhcp binding`, `show interfaces trunk`) and packet-loss/RTT timings are not fabricated or recorded here.

---

## Repository Directory Structure

```text
hospital_management_network/
├── Hospital_Departmental_Network.pkt          # Packet Tracer simulation file
├── Hospital_Departmental_Network_PBL.docx     # Original PBL proposal
├── configs/
│   ├── R1_router.cfg                          # Router-on-a-stick, DHCP pools, ACL_RECORDS_OUT
│   ├── CORE_switch.cfg                        # Core switch (VLANs 10–70, trunks, server port)
│   ├── CLINICAL_switch.cfg                    # Clinical access switch (VLANs 10–30)
│   └── SERVICES_switch.cfg                    # Services access switch (VLANs 40–60)
├── diagrams/
│   ├── network_topology.svg                   # Primary formal vector topology diagram
│   ├── topology.md                            # Supporting Mermaid topology reference
│   └── access_control_flow.md                 # Supporting Mermaid ACL flow diagram
├── docs/
│   ├── IMPLEMENTATION_REPORT.md               # Full academic implementation report
│   ├── TEST_RESULTS.md                        # Static audit & 13 post-ACL test records
│   ├── PROJECT_UNDERSTANDING.md               # Beginner-friendly concept guide
│   ├── VIVA_PREPARATION.md                    # 45 viva Q&A + 2-minute presentation script
│   ├── DESIGN_VALIDATION.md                   # Initial proposal audit & design notes
│   ├── PACKET_TRACER_GUIDE.md                 # Step-by-step Packet Tracer build guide
│   └── TEST_PLAN.md                           # Original acceptance test checklist
├── network/
│   └── network_spec.json                      # Centralized single source of truth
├── scripts/
│   ├── generate_configs.py                    # Deterministic Cisco IOS config generator
│   └── validate_network.py                    # Static network & config drift validator
├── server/
│   └── index.html                             # Fictitious clinical records demo page
├── tests/
│   └── test_network_validation.py             # 13 automated unit tests
├── requirements.txt                           # Python stdlib-only note
├── .gitignore
└── README.md
```

---

## Reproducing the Project

### Run Automated Static Validation

Requires Python 3.8 or newer (no third-party packages required):

```powershell
python scripts/validate_network.py
python -m unittest discover -s tests -v
```

To verify configuration generation deterministically without overwriting existing files in `configs/`:

```powershell
python scripts/generate_configs.py --output-root <temp_directory>
```

### Open or Rebuild in Cisco Packet Tracer

Open `Hospital_Departmental_Network.pkt` directly in Cisco Packet Tracer, or follow [`docs/PACKET_TRACER_GUIDE.md`](docs/PACKET_TRACER_GUIDE.md) to rebuild the topology from [`configs/`](configs/) and [`server/index.html`](server/index.html).

---

## Limitations and Future Improvements

- **Subnet-level access control only:** IP-based ACLs do not verify individual user identity.
- **VLANs alone are not complete security:** Layer 2 isolation must be paired with Layer 3 filtering, authentication, and port security.
- **Unencrypted HTTP:** Used strictly for fictitious educational data; production networks require **HTTPS/TLS**.
- **Single points of failure:** One router (`R1`) and one core switch (`CORE`) handle all inter-VLAN traffic.
- **Future improvements:** Add HTTPS/TLS, 802.1X/RBAC user authentication, least-privilege port ACLs (`TCP/443`), port security, DHCP snooping, dedicated native VLAN migration, HSRP/dual-core redundancy, and centralized Syslog/SNMP monitoring.

---

## Team Information

- **University:** Brainware University
- **Programme:** B.Tech in Computer Science and Engineering (Semester 5)
- **Course:** Computer Networks (`BTS59116`)
- **Faculty Supervisor:** Dr. Daizy Deb
- **Team Members:**
  - Rudra Pratap Singh (`BWU/BTS/24/155`)
  - Sandipan Biswas (`BWU/BTS/24/162`)
  - Soumili Das (`BWU/BTS/24/176`)
  - Priyanka Das (`BWU/BTS/24/169`)

---

## References

1. Cisco Systems, *Configure Inter-VLAN Routing with the Use of an External Router* (Document ID 14976).
2. Cisco Systems, *Configuring the Cisco IOS DHCP Server*, Cisco IOS IP Addressing Services Configuration Guide.
3. Cisco Systems, *Access Control Lists*, Cisco IOS Security Configuration Guide.
4. Cisco Networking Academy, *Packet Tracer — Create a Simple Network*.
5. Andrew S. Tanenbaum and David J. Wetherall, *Computer Networks*.
6. James F. Kurose and Keith W. Ross, *Computer Networking: A Top-Down Approach*.
