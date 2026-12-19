# Test Results and Verification Report

This document strictly separates verification results by source so academic reviewers can see exactly what was verified automatically, what was previously generated/audited, what was reported manually from Cisco Packet Tracer, and what remains unverified in this environment.

---

## 1. Automated Repository Validation (Executed Directly)

Executed in this repository using Python 3 (standard library only).

| Check ID | Component / Tool | Verification Scope | Expected Result | Actual Output | Status |
|---|---|---|---|---|---|
| A01 | `scripts/generate_configs.py --output-root <temp>` | Reproducible generation of 4 IOS configs compared by SHA-256 against `configs/*.cfg` | Exact byte-for-byte match | `MATCH` for `R1_router.cfg`, `CORE_switch.cfg`, `CLINICAL_switch.cfg`, `SERVICES_switch.cfg` | **PASS** |
| A02 | `scripts/validate_network.py` (`subnets`) | `/27` CIDR validity, network/broadcast math, base network containment, pairwise non-overlap | Zero errors | `[PASS] subnets` | **PASS** |
| A03 | `scripts/validate_network.py` (`gateways_dhcp_ips`) | First usable host gateways, DHCP exclusions/ranges, no overlap, no duplicate static/gateway IPs | Zero errors | `[PASS] gateways_dhcp_ips` | **PASS** |
| A04 | `scripts/validate_network.py` (`vlans_ports`) | Unique VLAN IDs, valid switch trunk/access VLANs, port uniqueness, 16 physical links | Zero errors | `[PASS] vlans_ports` | **PASS** |
| A05 | `scripts/validate_network.py` (`acl_policy`) | Sequential rule evaluation of `ACL_RECORDS_OUT` against all 6 departments + reserved subnet | VLANs 10/20/30 permit; VLANs 40/50/60 & `.224/27` deny | `[PASS] acl_policy` | **PASS** |
| A06 | `scripts/validate_network.py` (`config_consistency`) | `network/network_spec.json` vs. `configs/*.cfg` lines | Zero drift | `[PASS] config_consistency` | **PASS** |
| A07 | `python -m unittest discover -s tests -v` | 5 positive + 8 negative defect-injection unit tests | 13/13 pass | `Ran 13 tests in 0.055s — OK` | **PASS** |

*Note: Static Python validation verifies design mathematics, rule order, and configuration text. It does not simulate Ethernet frames, ARP, DHCP DORA handshakes, or live Cisco IOS forwarding.*

---

## 2. Security Policy Matrix (Post-ACL)

| Department | VLAN | Subnet | Gateway | Records Server Access (`192.168.10.194`) | Matched ACE |
|---|---|---|---|---|---|
| OPD | 10 | `192.168.10.0/27` | `192.168.10.1` | **Allowed** | `permit ip 192.168.10.0 0.0.0.31 host 192.168.10.194` (seq 10) |
| ICU | 20 | `192.168.10.32/27` | `192.168.10.33` | **Allowed** | `permit ip 192.168.10.32 0.0.0.31 host 192.168.10.194` (seq 20) |
| Pathology | 30 | `192.168.10.64/27` | `192.168.10.65` | **Allowed** | `permit ip 192.168.10.64 0.0.0.31 host 192.168.10.194` (seq 30) |
| Pharmacy | 40 | `192.168.10.96/27` | `192.168.10.97` | **Denied** | `deny ip 192.168.10.96 0.0.0.31 192.168.10.192 0.0.0.31` (seq 40) |
| Reception | 50 | `192.168.10.128/27` | `192.168.10.129` | **Denied** | `deny ip 192.168.10.128 0.0.0.31 192.168.10.192 0.0.0.31` (seq 50) |
| Administration | 60 | `192.168.10.160/27` | `192.168.10.161` | **Denied** | `deny ip 192.168.10.160 0.0.0.31 192.168.10.192 0.0.0.31` (seq 60) |

---

## 3. Manual Cisco Packet Tracer Post-ACL Tests (User-Reported)

All 13 tests below were **reported as passed** following manual implementation of Phases 3.1–3.7 in Cisco Packet Tracer (`Hospital_Departmental_Network.pkt`). They were **not** directly executed or inspected by automated tooling in this environment. No fabricated packet-loss percentages, RTT timings, or ACL match counters are recorded.

| Test ID | Testing Objective | Source Device / Department | Destination | Testing Method | Expected Result | Actual Reported Result | Verification Status |
|---|---|---|---|---|---|---|---|
| PT-01 | Verify authorized clinical ICMP access | OPD (VLAN 10) | `192.168.10.194` (`RECORDS`) | ICMP Ping | Permitted (replies received) | Passed as reported | User-reported PASS |
| PT-02 | Verify authorized clinical ICMP access | ICU (VLAN 20) | `192.168.10.194` (`RECORDS`) | ICMP Ping | Permitted (replies received) | Passed as reported | User-reported PASS |
| PT-03 | Verify authorized clinical ICMP access | Pathology (VLAN 30) | `192.168.10.194` (`RECORDS`) | ICMP Ping | Permitted (replies received) | Passed as reported | User-reported PASS |
| PT-04 | Verify unauthorized ICMP blocking | Pharmacy (VLAN 40) | `192.168.10.194` (`RECORDS`) | ICMP Ping | Denied (blocked by ACL) | Passed as reported (blocked) | User-reported PASS |
| PT-05 | Verify unauthorized ICMP blocking | Reception (VLAN 50) | `192.168.10.194` (`RECORDS`) | ICMP Ping | Denied (blocked by ACL) | Passed as reported (blocked) | User-reported PASS |
| PT-06 | Verify unauthorized ICMP blocking | Administration (VLAN 60) | `192.168.10.194` (`RECORDS`) | ICMP Ping | Denied (blocked by ACL) | Passed as reported (blocked) | User-reported PASS |
| PT-07 | Verify authorized clinical HTTP access | OPD (VLAN 10) | `http://192.168.10.194` | HTTP Browser | Demo records page loads | Passed as reported | User-reported PASS |
| PT-08 | Verify authorized clinical HTTP access | ICU (VLAN 20) | `http://192.168.10.194` | HTTP Browser | Demo records page loads | Passed as reported | User-reported PASS |
| PT-09 | Verify authorized clinical HTTP access | Pathology (VLAN 30) | `http://192.168.10.194` | HTTP Browser | Demo records page loads | Passed as reported | User-reported PASS |
| PT-10 | Verify unauthorized HTTP blocking | Pharmacy (VLAN 40) | `http://192.168.10.194` | HTTP Browser | Request blocked / timed out | Passed as reported (blocked) | User-reported PASS |
| PT-11 | Verify unauthorized HTTP blocking | Reception (VLAN 50) | `http://192.168.10.194` | HTTP Browser | Request blocked / timed out | Passed as reported (blocked) | User-reported PASS |
| PT-12 | Verify unauthorized HTTP blocking | Administration (VLAN 60) | `http://192.168.10.194` | HTTP Browser | Request blocked / timed out | Passed as reported (blocked) | User-reported PASS |
| PT-13 | Verify ordinary inter-VLAN routing remains intact | Reception (VLAN 50) | OPD (VLAN 10) | ICMP Ping | Permitted (does not cross `G0/0.70`) | Passed as reported | User-reported PASS |

### Why PT-13 Demonstrates Proper ACL Placement

Because `ACL_RECORDS_OUT` is bound outbound solely on `R1` `GigabitEthernet0/0.70`, traffic entering the Records Server VLAN is inspected and filtered, while traffic routed between two client VLANs (such as Reception VLAN 50 to OPD VLAN 10) flows between `G0/0.50` and `G0/0.10` without touching `G0/0.70`. Passing PT-04–PT-06 and PT-10–PT-12 while simultaneously passing PT-13 confirms the ACL enforces **targeted server protection** rather than breaking general inter-departmental connectivity.

---

## 4. Remaining Checks Not Directly Recorded Here

The following Packet Tracer CLI outputs were not supplied to this automated review and should be confirmed live during final submission or viva demonstration if requested by the faculty examiner:

| Item | Command to Inspect in Packet Tracer | Status |
|---|---|---|
| Live ACL hit/match counters | `show access-lists ACL_RECORDS_OUT` on `R1` | Not recorded in repository |
| Live DHCP lease table (all 12 PCs) | `show ip dhcp binding` on `R1` | Not recorded in repository |
| Live trunk status & allowed VLANs | `show interfaces trunk` on `CORE`, `CLINICAL`, `SERVICES` | Not recorded in repository |
| Pre-ACL baseline reachability | All-department browse before applying `ACL_RECORDS_OUT` | Not separately recorded in repository |
| Additional inter-VLAN pairs (e.g., Pharmacy → Admin) | ICMP Ping | Optional extra check |

---

## 5. Summary

- **Automated static checks:** `7/7` passed (`validate_network.py`, SHA-256 config reproducibility check, `13/13` unit tests).
- **Manual Packet Tracer post-ACL tests:** `13/13` reported as passed by the project team (no fabricated counters or timings).
- **Security caveat:** These tests verify subnet-level IPv4 filtering in an academic simulation using fictitious data over HTTP; they do not establish production hospital security.
