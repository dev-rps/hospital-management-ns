# Access Control and Packet-Flow Diagrams

Extended named IPv4 ACL `ACL_RECORDS_OUT` is applied **outbound** on Router `R1` subinterface `GigabitEthernet0/0.70` (traffic egressing toward the Records Server VLAN 70).

## Departmental Access Control Matrix Diagram

```mermaid
flowchart LR
    subgraph Clinical["Authorized Clinical VLANs"]
        V10["OPD<br/>VLAN 10<br/>192.168.10.0/27"]
        V20["ICU<br/>VLAN 20<br/>192.168.10.32/27"]
        V30["Pathology<br/>VLAN 30<br/>192.168.10.64/27"]
    end

    subgraph NonClinical["Restricted Non-Clinical VLANs"]
        V40["Pharmacy<br/>VLAN 40<br/>192.168.10.96/27"]
        V50["Reception<br/>VLAN 50<br/>192.168.10.128/27"]
        V60["Administration<br/>VLAN 60<br/>192.168.10.160/27"]
    end

    ACL{"R1 G0/0.70 (out)<br/>ACL_RECORDS_OUT"}
    SRV["RECORDS Server<br/>VLAN 70<br/>192.168.10.194"]
    DROP["Packet Dropped<br/>(ACL Deny Match)"]

    V10 -->|"PERMIT (seq 10)"| ACL
    V20 -->|"PERMIT (seq 20)"| ACL
    V30 -->|"PERMIT (seq 30)"| ACL

    V40 -->|"DENY (seq 40)"| ACL
    V50 -->|"DENY (seq 50)"| ACL
    V60 -->|"DENY (seq 60)"| ACL

    ACL -->|"Matched Permit"| SRV
    ACL -->|"Matched Deny"| DROP

    style SRV fill:#fef3c7,stroke:#b45309,stroke-width:2px,color:#0f172a
    style DROP fill:#fee2e2,stroke:#b91c1c,stroke-width:2px,color:#0f172a
    style ACL fill:#dbeafe,stroke:#1e40af,stroke-width:2px,color:#0f172a
```

## Authorized vs. Unauthorized Packet Flow

```mermaid
sequenceDiagram
    participant OPD as OPD-PC1 (VLAN 10)
    participant RECEP as RECEP-PC1 (VLAN 50)
    participant R1 as R1 (ACL_RECORDS_OUT on G0/0.70 out)
    participant SRV as RECORDS (192.168.10.194)

    Note over OPD,SRV: Authorized Request (Clinical Department)
    OPD->>R1: HTTP/ICMP Request (src: 192.168.10.10, dst: 192.168.10.194)
    R1->>R1: Evaluate ACL_RECORDS_OUT -> Matches seq 10 (PERMIT)
    R1->>SRV: Forward packet onto VLAN 70
    SRV-->>R1: HTTP/ICMP Reply (src: 192.168.10.194, dst: 192.168.10.10)
    R1-->>OPD: Forward reply onto VLAN 10

    Note over RECEP,SRV: Unauthorized Request (Non-Clinical Department)
    RECEP->>R1: HTTP/ICMP Request (src: 192.168.10.138, dst: 192.168.10.194)
    R1->>R1: Evaluate ACL_RECORDS_OUT -> Matches seq 50 (DENY)
    R1--xSRV: Packet dropped before entering VLAN 70
```
