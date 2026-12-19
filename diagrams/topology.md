# Network Topology Diagram

Hierarchical star topology with a single Cisco 2911 router (`R1`) performing Router-on-a-Stick inter-VLAN routing, DHCP allocation, and ACL enforcement, connected to one Cisco 2960 core switch (`CORE`) and two Cisco 2960 access switches (`CLINICAL` and `SERVICES`).

```mermaid
flowchart TB
    R1["R1 (Cisco 2911)<br/>Router-on-a-Stick | DHCP | ACL_RECORDS_OUT<br/>G0/0.10 – G0/0.70"]

    CORE["CORE (Cisco 2960)<br/>Core Distribution Switch<br/>VLANs: 10, 20, 30, 40, 50, 60, 70"]

    RECORDS["RECORDS (Server-PT)<br/>Static IP: 192.168.10.194/27<br/>GW: 192.168.10.193 | VLAN 70"]

    CLINICAL["CLINICAL (Cisco 2960)<br/>Access Switch<br/>VLANs: 10, 20, 30"]

    SERVICES["SERVICES (Cisco 2960)<br/>Access Switch<br/>VLANs: 40, 50, 60"]

    OPD["OPD (VLAN 10)<br/>192.168.10.0/27<br/>OPD-PC1 (F0/1), OPD-PC2 (F0/2)<br/>DHCP: .10 – .30"]
    ICU["ICU (VLAN 20)<br/>192.168.10.32/27<br/>ICU-PC1 (F0/3), ICU-PC2 (F0/4)<br/>DHCP: .42 – .62"]
    PATH["Pathology (VLAN 30)<br/>192.168.10.64/27<br/>PATH-PC1 (F0/5), PATH-PC2 (F0/6)<br/>DHCP: .74 – .94"]

    PHARM["Pharmacy (VLAN 40)<br/>192.168.10.96/27<br/>PHARM-PC1 (F0/1), PHARM-PC2 (F0/2)<br/>DHCP: .106 – .126"]
    RECEP["Reception (VLAN 50)<br/>192.168.10.128/27<br/>RECEP-PC1 (F0/3), RECEP-PC2 (F0/4)<br/>DHCP: .138 – .158"]
    ADMIN["Administration (VLAN 60)<br/>192.168.10.160/27<br/>ADMIN-PC1 (F0/5), ADMIN-PC2 (F0/6)<br/>DHCP: .170 – .190"]

    R1 ---|"R1 G0/0 ↔ CORE G0/1<br/>802.1Q Trunk: 10,20,30,40,50,60,70"| CORE
    CORE ---|"CORE F0/3 ↔ RECORDS F0<br/>Access: VLAN 70"| RECORDS
    CORE ---|"CORE F0/1 ↔ CLINICAL F0/24<br/>802.1Q Trunk: 10,20,30"| CLINICAL
    CORE ---|"CORE F0/2 ↔ SERVICES F0/24<br/>802.1Q Trunk: 40,50,60"| SERVICES

    CLINICAL ---|"F0/1–F0/2"| OPD
    CLINICAL ---|"F0/3–F0/4"| ICU
    CLINICAL ---|"F0/5–F0/6"| PATH

    SERVICES ---|"F0/1–F0/2"| PHARM
    SERVICES ---|"F0/3–F0/4"| RECEP
    SERVICES ---|"F0/5–F0/6"| ADMIN

    style R1 fill:#dbeafe,stroke:#1e40af,stroke-width:2px,color:#0f172a
    style CORE fill:#e0f2fe,stroke:#0369a1,stroke-width:2px,color:#0f172a
    style RECORDS fill:#fef3c7,stroke:#b45309,stroke-width:2px,color:#0f172a
    style CLINICAL fill:#dcfce7,stroke:#15803d,stroke-width:2px,color:#0f172a
    style SERVICES fill:#fee2e2,stroke:#b91c1c,stroke-width:2px,color:#0f172a
    style OPD fill:#f0fdf4,stroke:#16a34a,color:#0f172a
    style ICU fill:#f0fdf4,stroke:#16a34a,color:#0f172a
    style PATH fill:#f0fdf4,stroke:#16a34a,color:#0f172a
    style PHARM fill:#fef2f2,stroke:#dc2626,color:#0f172a
    style RECEP fill:#fef2f2,stroke:#dc2626,color:#0f172a
    style ADMIN fill:#fef2f2,stroke:#dc2626,color:#0f172a
```
