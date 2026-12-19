# Project Understanding Guide — Hospital Departmental Network

This guide explains every concept behind the **Hospital Departmental Network** in plain English so students can understand how the entire system works as one connected network before presenting or defending it.

For viva practice questions and a two-minute presentation script, see [`docs/VIVA_PREPARATION.md`](VIVA_PREPARATION.md).

---

## 1. What Problem Does This Project Solve?

Imagine a hospital where doctors, ICU nurses, lab technicians, pharmacists, receptionists, and administrators all plug into one large, shared switch with no separation. Two problems appear immediately:

- **Noise:** Broadcast messages from every computer travel to every other computer.
- **No access boundary:** Any ordinary desk computer can open the patient-records server, even when that department has no reason to view full clinical records.

This project solves both problems using standard enterprise networking tools: **VLANs** to separate departments, **`/27` IPv4 subnetting** to give each department its own address block, **Router-on-a-Stick** to connect them cleanly, **DHCP** to assign addresses automatically, and an **extended IPv4 ACL** to block unauthorized departments from reaching the records server.

## 2. Why a Hospital Requires Departmental Separation

In this educational model, departments have different operational roles:

- **Clinical departments (OPD, ICU, Pathology):** Require access to the patient-records server (`192.168.10.194`) for consultation, critical care, and diagnostic work.
- **Support departments (Pharmacy, Reception, Administration):** Require ordinary network connectivity for daily operations, but do **not** require full clinical records access in this model.

Separating them into distinct networks makes traffic easier to manage, limits broadcast scope, and allows a router to apply clear permit/deny policies per department.

## 3. How LANs and VLANs Work

A **LAN (Local Area Network)** connects devices in the same area so they can exchange Ethernet frames directly. Normally, all ports on a single switch belong to one broadcast domain.

A **VLAN (Virtual LAN)** divides one physical switch into multiple independent virtual switches. Even though `OPD-PC1` (VLAN 10), `ICU-PC1` (VLAN 20), and `PATH-PC1` (VLAN 30) plug into the same `CLINICAL` switch, they cannot hear each other's broadcasts or communicate directly at Layer 2.

## 4. Why Subnetting Is Necessary

Without subnetting, all devices share one large IPv4 network (`192.168.10.0/24`). Because each VLAN is a separate logical LAN, **each VLAN must have its own unique IPv4 subnet** so a router can identify which department sent a packet and forward it correctly. Subnetting also avoids wasting IP addresses when departments are small.

## 5. How `/27` Subnetting Was Calculated

We start with `192.168.10.0/24` (256 total addresses, 8 host bits available in the last octet). We need **7 subnets** (6 departments + 1 server):

1. **Choose borrowed bits:** `2^2 = 4` (too few), `2^3 = 8` (enough for 7 active subnets plus 1 reserved). So we borrow **3 host bits**.
2. **Calculate prefix length:** `24 + 3 = /27`.
3. **Calculate subnet mask:** Three `1` bits followed by five `0` bits in the last octet = `11100000` = `224`. So the mask is **`255.255.255.224`**.
4. **Calculate block size:** `256 − 224 = 32` addresses per subnet.
5. **Calculate usable hosts:** `2^5 − 2 = 30` usable hosts (subtracting the network address and the broadcast address).
6. **Calculate wildcard mask (for ACLs):** `255.255.255.255 − 255.255.255.224 = 0.0.0.31`.

This produces eight clean blocks: `.0`, `.32`, `.64`, `.96`, `.128`, `.160`, `.192` (Records Server), and `.224` (Reserved for future expansion).

## 6. How Access Ports and Trunk Ports Differ

- **Access port:** Connects one end device (a PC or server). It belongs to **one VLAN** and carries **untagged** Ethernet frames. The PC does not know or care what VLAN it is in.
  - *Example:* `CLINICAL F0/1` connects `OPD-PC1` and is assigned solely to VLAN 10.
- **Trunk port:** Connects a switch to another switch or to a router. It carries **multiple VLANs** across one cable using **IEEE 802.1Q tags** (a 4-byte VLAN ID inserted inside the Ethernet frame header) so the receiving device knows which VLAN each frame belongs to.
  - *Example:* `R1 G0/0` ↔ `CORE G0/1` carries VLANs `10, 20, 30, 40, 50, 60, 70`.

## 7. How Router-on-a-Stick Works

Devices in different VLANs cannot talk to each other through a Layer 2 switch alone. They need a **Layer 3 router**.

Instead of plugging seven separate cables into seven physical router ports, **Router-on-a-Stick** uses one physical cable (`R1 G0/0` ↔ `CORE G0/1`) and divides `G0/0` into seven logical **subinterfaces**: `G0/0.10`, `G0/0.20`, `G0/0.30`, `G0/0.40`, `G0/0.50`, `G0/0.60`, and `G0/0.70`. Each subinterface reads its matching 802.1Q VLAN tag and acts as that department's default gateway (`.1`, `.33`, `.65`, `.97`, `.129`, `.161`, `.193`).

## 8. How DHCP Automatically Assigns IP Addresses

Typing IP addresses manually on every PC is slow and error-prone. **DHCP (Dynamic Host Configuration Protocol)** automates this using the four-step **DORA** handshake:

1. **Discover:** A newly booted PC broadcasts "I need an IP address."
2. **Offer:** Router `R1` offers an available IP from that VLAN's pool (`POOL_OPD`, etc.).
3. **Request:** The PC asks to accept the offered address.
4. **Acknowledgment:** `R1` confirms the lease along with subnet mask `255.255.255.224` and the matching default gateway.

In each department, the first nine usable addresses (gateway + 8 static reserve IPs) are **excluded** via `ip dhcp excluded-address` so DHCP never hands them out.

## 9. Why the Records Server Uses a Static IP Address

The `RECORDS` server always uses **`192.168.10.194/27`** with gateway **`192.168.10.193`**. If a server used DHCP, its IP address could change after a reboot, breaking both user bookmarks (`http://192.168.10.194`) and any ACL rule targeting `host 192.168.10.194`. Servers should always have predictable, static addresses.

## 10. How HTTP Communication Works

When an authorized user types `http://192.168.10.194` in the Packet Tracer web browser:

1. The PC opens a **TCP connection** to port `80` on `192.168.10.194`.
2. It sends an **HTTP GET** request for `index.html`.
3. The `RECORDS` server responds with the HTML file (`server/index.html`) containing the fictitious demonstration table.
4. The browser renders the page.

Because this is an isolated academic simulation, plain HTTP is used. Real hospitals must use **HTTPS (TLS)** to encrypt traffic.

## 11. How Extended ACLs Permit and Deny Traffic

An **Access Control List (ACL)** is an ordered list of permit and deny rules checked **top to bottom**. The first matching rule decides the packet's fate; if nothing matches, an invisible **implicit `deny ip any any`** drops the packet.

A **standard ACL** only checks the source IP address. An **extended ACL** checks source IP, destination IP, protocol, and optionally port numbers. Our named extended ACL `ACL_RECORDS_OUT` allows OPD (`192.168.10.0/27`), ICU (`192.168.10.32/27`), and Pathology (`192.168.10.64/27`) to reach `host 192.168.10.194`, then explicitly denies Pharmacy, Reception, Administration, and any other source toward VLAN 70 (`192.168.10.192/27`).

## 12. Why the ACL Is Applied Outbound on VLAN 70

Think of `R1 G0/0.70` as the single doorway into the Records Server room:

- Checking badges **outbound at that single doorway** (`ip access-group ACL_RECORDS_OUT out`) filters every department's traffic toward the server in **one place**.
- It avoids copying the same ACL onto six separate inbound departmental subinterfaces.
- It does **not** block Reception (VLAN 50) from pinging OPD (VLAN 10), because that traffic never passes through the `G0/0.70` doorway.

## 13. How Packets Travel from a Departmental PC to the Records Server

### Authorized Case (`OPD-PC1` → `RECORDS`)
1. `OPD-PC1` sees `192.168.10.194` is outside its `/27` subnet, so it sends the frame to its default gateway (`192.168.10.1`).
2. `CLINICAL` receives the untagged frame on `F0/1`, tags it **VLAN 10**, and forwards it over trunk `F0/24` to `CORE F0/1`.
3. `CORE` trunks the VLAN 10 frame out `G0/1` to `R1 G0/0`.
4. `R1` receives it on subinterface `G0/0.10`, looks up `192.168.10.194` in its routing table, and chooses egress interface `G0/0.70`.
5. Before sending, `R1` checks `ACL_RECORDS_OUT` → matches **seq 10 (`permit`)**.
6. `R1` tags the packet **VLAN 70** and sends it to `CORE`, which delivers it untagged on `F0/3` to `RECORDS`.
7. `RECORDS` replies back through `R1` to `OPD-PC1` (no inbound ACL blocks return traffic on `G0/0.70`).

### Unauthorized Case (`RECEP-PC1` → `RECORDS`)
Steps 1–4 happen the same way using **VLAN 50** and `G0/0.50`. At step 5, `ACL_RECORDS_OUT` matches **seq 50 (`deny`)**, so `R1` **drops the packet immediately** before it ever enters VLAN 70.

## 14. How the Entire Network Operates as One Integrated System

1. **Access switches (`CLINICAL`, `SERVICES`)** isolate each department's Layer 2 ports and feed VLAN-tagged frames upward.
2. **Core switch (`CORE`)** connects both access switches, the `RECORDS` server, and router `R1` with pruned trunks carrying only needed VLANs.
3. **Router `R1`** acts as the central brain: it serves DHCP leases, routes packets across VLANs via Router-on-a-Stick, and enforces `ACL_RECORDS_OUT` at `G0/0.70 out`.
4. **Records server (`RECORDS`)** provides a fixed, static destination (`192.168.10.194`) accessible only to clinical subnets.
5. **Automation & validation (`network_spec.json`, `scripts/`, `tests/`)** keep the addressing plan, IOS configs, and static policy checks synchronized and reproducible.

*Important reminder:* This is an educational simulation using fictitious data and subnet-level ACLs. Production hospital networks require HTTPS, user authentication, encryption, monitoring, and additional security layers.
