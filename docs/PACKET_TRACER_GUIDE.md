# Cisco Packet Tracer Implementation Guide

This guide walks through building the **Hospital Departmental Network** manually in Cisco Packet Tracer using the generated configuration files in [`configs/`](../configs/).

> **Important:** Do not fabricate or download an unverified `.pkt` file. Build the topology following the steps below and save your own verified file as `Hospital_Departmental_Network.pkt`.

## Stage 1 — Place Devices

Open Cisco Packet Tracer and place the following **17 devices** on the workspace. Rename each device's **Display Name** to match the proposal exactly:

| Category | Packet Tracer Model | Qty | Exact Display Name(s) |
|---|---|---|---|
| Router | `2911` | 1 | `R1` |
| Switches | `2960-24TT` | 3 | `CORE`, `CLINICAL`, `SERVICES` |
| End Devices (PC) | `PC-PT` | 12 | `OPD-PC1`, `OPD-PC2`, `ICU-PC1`, `ICU-PC2`, `PATH-PC1`, `PATH-PC2`, `PHARM-PC1`, `PHARM-PC2`, `RECEP-PC1`, `RECEP-PC2`, `ADMIN-PC1`, `ADMIN-PC2` |
| Server | `Server-PT` | 1 | `RECORDS` |

## Stage 2 — Cable Physical Connections (16 Links)

Use the **Connections** icon (lightning bolt) and wire each link to the exact port listed below:

| # | Source Device & Port | Destination Device & Port | Cable Type | Mode / VLANs |
|---|---|---|---|---|
| 1 | `R1` `GigabitEthernet0/0` | `CORE` `GigabitEthernet0/1` | Copper Straight-Through | Trunk: 10,20,30,40,50,60,70 |
| 2 | `CORE` `FastEthernet0/1` | `CLINICAL` `FastEthernet0/24` | Copper Cross-Over | Trunk: 10,20,30 |
| 3 | `CORE` `FastEthernet0/2` | `SERVICES` `FastEthernet0/24` | Copper Cross-Over | Trunk: 40,50,60 |
| 4 | `CORE` `FastEthernet0/3` | `RECORDS` `FastEthernet0` | Copper Straight-Through | Access: VLAN 70 |
| 5 | `CLINICAL` `FastEthernet0/1` | `OPD-PC1` `FastEthernet0` | Copper Straight-Through | Access: VLAN 10 |
| 6 | `CLINICAL` `FastEthernet0/2` | `OPD-PC2` `FastEthernet0` | Copper Straight-Through | Access: VLAN 10 |
| 7 | `CLINICAL` `FastEthernet0/3` | `ICU-PC1` `FastEthernet0` | Copper Straight-Through | Access: VLAN 20 |
| 8 | `CLINICAL` `FastEthernet0/4` | `ICU-PC2` `FastEthernet0` | Copper Straight-Through | Access: VLAN 20 |
| 9 | `CLINICAL` `FastEthernet0/5` | `PATH-PC1` `FastEthernet0` | Copper Straight-Through | Access: VLAN 30 |
| 10 | `CLINICAL` `FastEthernet0/6` | `PATH-PC2` `FastEthernet0` | Copper Straight-Through | Access: VLAN 30 |
| 11 | `SERVICES` `FastEthernet0/1` | `PHARM-PC1` `FastEthernet0` | Copper Straight-Through | Access: VLAN 40 |
| 12 | `SERVICES` `FastEthernet0/2` | `PHARM-PC2` `FastEthernet0` | Copper Straight-Through | Access: VLAN 40 |
| 13 | `SERVICES` `FastEthernet0/3` | `RECEP-PC1` `FastEthernet0` | Copper Straight-Through | Access: VLAN 50 |
| 14 | `SERVICES` `FastEthernet0/4` | `RECEP-PC2` `FastEthernet0` | Copper Straight-Through | Access: VLAN 50 |
| 15 | `SERVICES` `FastEthernet0/5` | `ADMIN-PC1` `FastEthernet0` | Copper Straight-Through | Access: VLAN 60 |
| 16 | `SERVICES` `FastEthernet0/6` | `ADMIN-PC2` `FastEthernet0` | Copper Straight-Through | Access: VLAN 60 |

## Stage 3 — Apply Switch Configurations

For each switch, click the device → **CLI** tab. If prompted `Press RETURN to get started!`, press Enter. Paste the entire contents of the matching `.cfg` file:

1. `CORE` ← [`configs/CORE_switch.cfg`](../configs/CORE_switch.cfg)
2. `CLINICAL` ← [`configs/CLINICAL_switch.cfg`](../configs/CLINICAL_switch.cfg)
3. `SERVICES` ← [`configs/SERVICES_switch.cfg`](../configs/SERVICES_switch.cfg)

Verify on each switch:
```ios
show vlan brief
show interfaces trunk
```
Ensure `CORE` shows VLANs 10–70, `CLINICAL` shows 10–30, and `SERVICES` shows 40–60.

## Stage 4 — Apply Router Configuration (Two-Stage Baseline Recommended)

The PBL proposal recommends verifying routing and server availability **before** enabling the ACL, then enabling the ACL and re-testing.

1. Click `R1` → **CLI** tab. Answer `no` to the initial configuration dialog if asked.
2. Paste [`configs/R1_router.cfg`](../configs/R1_router.cfg).
3. *(Optional baseline check for Test T04)* Temporarily remove the ACL binding before testing all departments, then re-apply it:
   ```ios
   configure terminal
   interface GigabitEthernet0/0.70
    no ip access-group ACL_RECORDS_OUT out
   end
   ```
   After confirming all 6 departments can browse `http://192.168.10.194`, re-enable the ACL:
   ```ios
   configure terminal
   interface GigabitEthernet0/0.70
    ip access-group ACL_RECORDS_OUT out
   end
   write memory
   ```

Verify router interfaces and routes:
```ios
show ip interface brief
show ip route
```
All seven subinterfaces (`GigabitEthernet0/0.10` through `GigabitEthernet0/0.70`) must show `up/up`.

## Stage 5 — Configure the Records Server (`RECORDS`)

1. Click `RECORDS` → **Desktop** → **IP Configuration**.
2. Select **Static** and enter:
   - **IPv4 Address:** `192.168.10.194`
   - **Subnet Mask:** `255.255.255.224`
   - **Default Gateway:** `192.168.10.193`
3. Go to **Services** → **HTTP**.
   - Ensure **HTTP** is set to **On**.
   - Click `(edit)` next to `index.html`.
   - Replace the existing contents with [`server/index.html`](../server/index.html) and click **Save**.

## Stage 6 — Request DHCP Leases on All 12 Client PCs

For each of the 12 PCs (`OPD-PC1` through `ADMIN-PC2`):
1. Click the PC → **Desktop** → **IP Configuration**.
2. Click the **DHCP** radio button.
3. Wait a few seconds until **DHCP request successful** appears.
4. Confirm the assigned IPv4 address falls inside the department's pool range (`.10–.30` for OPD, `.42–.62` for ICU, `.74–.94` for Pathology, `.106–.126` for Pharmacy, `.138–.158` for Reception, `.170–.190` for Administration) with subnet mask `255.255.255.224`.

Verify all 12 leases on `R1`:
```ios
show ip dhcp binding
```

## Stage 7 — Save and Capture Evidence

1. Run `write memory` on `R1`, `CORE`, `CLINICAL`, and `SERVICES`.
2. In Packet Tracer, press **Ctrl + S** and save the project as `Hospital_Departmental_Network.pkt`.
3. Execute tests `T01`–`T08` from [`docs/TEST_PLAN.md`](TEST_PLAN.md) and save screenshots in [`screenshots/`](../screenshots/).
