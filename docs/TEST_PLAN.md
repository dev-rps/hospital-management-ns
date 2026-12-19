# Test Plan and Verification Status

This project strictly separates **automated static validation** (executed via Python in this repository) from **dynamic simulation testing** (which must be executed manually in Cisco Packet Tracer).

## Part A — Automated Static Validation (Executed)

| Check ID | Scope | Verification Tool | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| S01 | IPv4 `/27` subnet math, network & broadcast addresses, no overlap | `scripts/validate_network.py` | 7 VLAN subnets + 1 reserved subnet within `192.168.10.0/24`, zero overlap | Zero errors | **PASS** |
| S02 | Gateways, DHCP exclusions, pool ranges, duplicate IPs | `scripts/validate_network.py` | First usable host = gateway, excluded range contains gateway & does not overlap pool, no duplicates | Zero errors | **PASS** |
| S03 | VLAN definitions, switch access ports, trunks, 16 links | `scripts/validate_network.py` | Every port references a valid VLAN; 16 total physical links | Zero errors | **PASS** |
| S04 | Sequential ACL policy evaluation (`ACL_RECORDS_OUT`) | `scripts/validate_network.py` | VLANs 10/20/30 permitted; VLANs 40/50/60 and reserved subnet denied | Zero errors | **PASS** |
| S05 | Consistency between `network_spec.json` and `configs/*.cfg` | `scripts/validate_network.py` | All hostnames, VLANs, trunks, pools, subinterfaces, and ACL lines match | Zero errors | **PASS** |
| S06 | Unit tests (5 positive + 8 negative defect-injection cases) | `python -m unittest discover -s tests -v` | All 13 unit tests pass | `Ran 13 tests in 0.052s — OK` | **PASS** |

## Part B — Manual Cisco Packet Tracer Acceptance Checklist (Pending)

> **Important:** None of the tests below have been run in Cisco Packet Tracer within this automated environment. Do not mark them as PASS until you personally observe the output in Packet Tracer and attach screenshots in [`screenshots/`](../screenshots/).

| Test ID | Category | Test Procedure in Packet Tracer | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| T01 | Switching & Trunks | Run `show vlan brief` and `show interfaces trunk` on `CORE`, `CLINICAL`, and `SERVICES`. | VLANs created properly; ports assigned to correct VLANs; trunks active with exact allowed VLAN lists. | Not yet executed | **Pending manual verification** |
| T02 | DHCP Allocation | Set all 12 PCs to DHCP; run `show ip dhcp binding` on `R1`. | 12 valid leases in respective departmental pools (`.10–.30`, `.42–.62`, `.74–.94`, `.106–.126`, `.138–.158`, `.170–.190`); mask `255.255.255.224`; no duplicates. | Not yet executed | **Pending manual verification** |
| T03 | Same-VLAN & Gateway | From one PC in each department, ping its peer in the same VLAN and its default gateway. | 100% ICMP reply rate for same-VLAN peer and local gateway across all 6 departments. | Not yet executed | **Pending manual verification** |
| T04 | Baseline Server Availability (No ACL) | With `no ip access-group ACL_RECORDS_OUT out` on `R1 G0/0.70`, browse `http://192.168.10.194` from all 6 departments. | All 6 departments load the fictitious Hospital Clinical Records HTML page. | Not yet executed | **Pending manual verification** |
| T05 | Authorized Access (With ACL) | Re-apply ACL on `R1 G0/0.70 out`. From `OPD-PC1`, `ICU-PC1`, and `PATH-PC1`, run `ping 192.168.10.194` and open `http://192.168.10.194`. | Ping succeeds and HTML page loads for OPD, ICU, and Pathology. | Not yet executed | **Pending manual verification** |
| T06 | Unauthorized Access Denial (With ACL) | From `PHARM-PC1`, `RECEP-PC1`, and `ADMIN-PC1`, run `ping 192.168.10.194` and open `http://192.168.10.194`. | Ping reports `Destination host unreachable` / timed out; HTTP browser reports `Request Timeout`. | Not yet executed | **Pending manual verification** |
| T07 | Inter-VLAN Routing (Non-Server) | With ACL active, ping between departmental PCs outside VLAN 70 (e.g., `RECEP-PC1` → `OPD-PC1`, `PHARM-PC1` → `ADMIN-PC1`). | Normal inter-departmental routing still succeeds. | Not yet executed | **Pending manual verification** |
| T08 | ACL Match Counters | After T05 and T06, run `show access-lists ACL_RECORDS_OUT` on `R1`. | Permit ACEs (seq 10, 20, 30) and explicit deny ACEs (seq 40, 50, 60) show nonzero match counts. | Not yet executed | **Pending manual verification** |
