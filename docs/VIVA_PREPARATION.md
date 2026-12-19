# Viva Preparation Guide — Hospital Departmental Network

**Course:** Computer Networks (`BTS59116`) — Brainware University  
**Purpose:** Structured preparation for B.Tech CSE PBL oral examination.

---

## Two-Minute Project Explanation (Faculty Presentation Script)

> "Good morning/afternoon. Our project is the **Hospital Departmental Network**, an academic network security simulation built in **Cisco Packet Tracer**.
>
> In a hospital, different departments handle different levels of sensitive data. Putting everyone on one flat LAN causes unnecessary broadcast traffic and lets non-clinical workstations reach confidential clinical records. To solve this, we segmented **six departments**—OPD, ICU, Pathology, Pharmacy, Reception, and Administration—plus one dedicated **patient-records server** into **seven IEEE 802.1Q VLANs** (`10` through `70`).
>
> From the base network `192.168.10.0/24`, we borrowed three host bits to create eight equal **`/27` subnets** (`255.255.255.224`, 30 usable hosts each): seven assigned to VLANs and one (`192.168.10.224/27`) reserved for future expansion.
>
> Our topology uses **17 devices and 16 Ethernet links**: one Cisco 2911 router (`R1`), three Cisco 2960 switches (`CORE`, `CLINICAL`, `SERVICES`), 12 DHCP client PCs, and one static-IP HTTP server (`RECORDS` at `192.168.10.194`). `R1` performs **Router-on-a-Stick** inter-VLAN routing using subinterfaces `G0/0.10` to `G0/0.70` and runs six **DHCP pools** with the first nine usable addresses excluded per department for the gateway and future static devices.
>
> To protect the server, we applied a named extended IPv4 ACL, **`ACL_RECORDS_OUT`**, **outbound on `R1 G0/0.70`**. It permits OPD, ICU, and Pathology to reach `192.168.10.194` and denies Pharmacy, Reception, Administration, and any other source toward VLAN 70.
>
> We also wrote a zero-dependency **Python validator, config generator, and 13 unit tests** driven by a single JSON specification to ensure zero subnet overlap and complete config consistency. All 13 automated unit tests passed, and all 13 manual post-ACL Packet Tracer tests—six pings, six HTTP checks, and one normal Reception-to-OPD ping—succeeded as expected. Finally, we recognize this is an educational simulation using fictitious data and IP-level filtering; a real hospital would require HTTPS, user authentication, encryption, monitoring, and redundancy."

---

## 1. Project Fundamentals

**Q1. What real-world problem does your project address?**  
It prevents flat-LAN broadcast flooding and stops unauthorized non-clinical hospital departments from reaching a centralized clinical records server over the local network.

**Q2. Is this a hospital management web application?**  
No. It is primarily a computer networking and network-security simulation. The HTML page on `RECORDS` is only a lightweight fictitious endpoint used to test HTTP reachability.

**Q3. Which departments are allowed to access the records server in your model?**  
OPD (VLAN 10), ICU (VLAN 20), and Pathology (VLAN 30).

**Q4. Which departments are denied access?**  
Pharmacy (VLAN 40), Reception (VLAN 50), and Administration (VLAN 60).

**Q5. How many total devices and physical links are in the topology?**  
17 devices (1 router, 3 switches, 12 PCs, 1 server) and 16 Ethernet links (3 trunks, 12 PC access links, 1 server access link).

---

## 2. Networking Devices

**Q6. What is the role of router `R1` (Cisco 2911)?**  
It acts as the Layer 3 gateway for all seven VLANs (Router-on-a-Stick), runs six DHCP pools for client PCs, and enforces the extended ACL `ACL_RECORDS_OUT`.

**Q7. Why use three switches (`CORE`, `CLINICAL`, `SERVICES`) instead of one?**  
A hierarchical core-and-access layout groups clinical and non-clinical departments cleanly, isolates the records server at the core, and mirrors scalable campus network design.

**Q8. Why does the `RECORDS` server connect directly to `CORE` instead of `CLINICAL` or `SERVICES`?**  
Keeping the server in its own VLAN (`70`) directly off the core switch isolates server traffic from user access switches and avoids carrying VLAN 70 down to switches that do not need it.

**Q9. What type of Ethernet cable is used between `CORE` and `CLINICAL`?**  
Copper Cross-Over (classic switch-to-switch cabling in Packet Tracer). Straight-Through is used for router-to-switch and switch-to-PC/server links.

---

## 3. Subnetting

**Q10. Why did you use `/27` subnetting on `192.168.10.0/24`?**  
We needed 7 separate subnets. Borrowing 3 host bits creates `2^3 = 8` equal subnets of 32 addresses each—7 active VLANs plus 1 reserved subnet (`192.168.10.224/27`).

**Q11. How do you calculate the subnet mask for `/27`?**  
`27` network bits leaves `5` host bits in the last octet (`11100000` = `128 + 64 + 32 = 224`), giving `255.255.255.224`.

**Q12. How many usable host IP addresses are in each `/27` subnet?**  
`2^5 − 2 = 30` usable addresses (total 32 minus 1 network address and 1 broadcast address).

**Q13. What is the network ID, gateway, and broadcast address of Pathology (VLAN 30)?**  
Network: `192.168.10.64/27`, Gateway: `192.168.10.65`, Broadcast: `192.168.10.95`.

**Q14. What is the wildcard mask for `/27` and how is it computed?**  
`0.0.0.31`, calculated by subtracting the subnet mask from `255.255.255.255` (`255 − 224 = 31`).

**Q15. What is the reserved subnet `192.168.10.224/27` used for?**  
It is left unassigned for future hospital expansion (for example, a new department or guest/IoT segment).

---

## 4. VLANs and Trunks

**Q16. What is the difference between a VLAN and a subnet?**  
A VLAN is a Layer 2 broadcast-domain separation on switches. A subnet is a Layer 3 IPv4 addressing boundary used by routers. In standard designs, each VLAN maps 1-to-1 to one subnet.

**Q17. What is the difference between an access port and a trunk port?**  
An access port belongs to one VLAN and carries untagged frames to an end device. A trunk port carries multiple VLANs between switches or routers using IEEE 802.1Q tags.

**Q18. What does IEEE 802.1Q do?**  
It inserts a 4-byte tag containing the VLAN ID into Ethernet frames traveling over trunk links so devices know which VLAN each frame belongs to.

**Q19. Why did we NOT run `switchport trunk encapsulation dot1q` on Cisco 2960 switches?**  
Catalyst 2960 switches support IEEE 802.1Q exclusively (not ISL), so Cisco IOS on 2960 does not accept that command.

**Q20. Why do we prune trunks with `switchport trunk allowed vlan`?**  
To restrict each trunk to only the VLANs needed downstream (`10,20,30` to `CLINICAL`; `40,50,60` to `SERVICES`), reducing unnecessary broadcast traffic and improving hygiene.

**Q21. What does `spanning-tree portfast` do on client access ports?**  
It allows PC/server ports to jump straight to the STP forwarding state, preventing DHCP requests from timing out during link-up delays.

---

## 5. Routing

**Q22. What is Router-on-a-Stick (RoaS)?**  
An inter-VLAN routing technique where one physical router interface connects to a switch trunk and hosts multiple logical 802.1Q subinterfaces—one gateway per VLAN.

**Q23. What happens if `R1`'s physical interface `GigabitEthernet0/0` is left `shutdown`?**  
Every subinterface (`G0/0.10`–`G0/0.70`) stays down, breaking all DHCP leasing and inter-VLAN routing across the entire hospital.

**Q24. Why does `GigabitEthernet0/0` itself have `no ip address`?**  
Because IP addresses are assigned to the VLAN-tagged logical subinterfaces, not the untagged parent trunk interface.

**Q25. How do you verify all seven subnets appear in `R1`'s routing table?**  
Run `show ip route` and confirm all seven directly connected `/27` networks (`C`) appear on `GigabitEthernet0/0.10` through `G0/0.70`.

---

## 6. DHCP

**Q26. Explain the four messages of DHCP.**  
**DORA**: Discover (client broadcast), Offer (server proposes IP), Request (client accepts offer), and Acknowledgment (server confirms lease).

**Q27. Why are `.1` through `.9` excluded from OPD's DHCP pool instead of only `.1`?**  
`.1` is the default gateway and `.2`–`.9` are 8 usable addresses reserved for future statically configured devices such as printers or access points.

**Q28. Why is there no DHCP pool for VLAN 70?**  
VLAN 70 holds only the `RECORDS` server, which must keep a fixed static IP (`192.168.10.194`) rather than a dynamic lease.

**Q29. How does `R1` know which DHCP pool to use for a PC's request?**  
The DHCP Discover arrives on the matching VLAN subinterface (e.g., `G0/0.20` for ICU). `R1` matches that subinterface's IP (`192.168.10.33`) to the pool whose `network` statement contains it (`POOL_ICU`).

---

## 7. HTTP Server

**Q30. Why must the `RECORDS` server have a static IP?**  
Clients and ACL rules reference `192.168.10.194` directly. If the IP changed via DHCP, both browsing and ACL filtering would break.

**Q31. Which protocol and port does the demonstration records page use?**  
HTTP over TCP port `80` (`http://192.168.10.194`).

**Q32. Why is HTTP unacceptable for a real hospital records server?**  
HTTP sends data in plaintext, exposing sensitive patient data to eavesdropping and tampering. Real hospitals must use HTTPS (TLS) encryption.

---

## 8. ACL and Network Security

**Q33. What is the difference between a standard ACL and an extended ACL?**  
Standard ACLs filter only by source IP address. Extended ACLs filter by source IP, destination IP, protocol, and optional port numbers.

**Q34. Why is `ACL_RECORDS_OUT` applied outbound on `G0/0.70`?**  
Every packet heading into VLAN 70 exits `G0/0.70`. Placing one ACL there avoids duplicating rules on six inbound subinterfaces and leaves non-server inter-VLAN traffic untouched.

**Q35. Why did Reception-to-OPD ping (PT-13) still succeed with the ACL active?**  
Because traffic between VLAN 50 and VLAN 10 routes between `G0/0.50` and `G0/0.10` and never egresses `G0/0.70`.

**Q36. What happens if a rule at the top matches a packet—does the router check lower rules?**  
No. Cisco IOS evaluates ACLs sequentially top-to-bottom and stops at the **first matching rule**.

**Q37. What is the implicit deny at the end of every Cisco ACL?**  
Every ACL implicitly ends with `deny ip any any`, dropping any packet that did not match an earlier permit rule.

**Q38. Why did you add explicit `deny` lines before the implicit deny?**  
Explicit deny rules document intent clearly and allow hit counters to be inspected reliably in Cisco Packet Tracer with `show access-lists`.

**Q39. Why does `ACL_RECORDS_OUT` use `permit ip` instead of `permit tcp ... eq 80`?**  
To satisfy both ICMP (`ping`) and HTTP (`TCP/80`) verification tests. In production, it should be tightened to least-privilege (`permit tcp ... eq 443`).

---

## 9. Practical Troubleshooting & Scenario Questions

**Q40. Scenario: A PC in ICU receives an IP starting with `169.254.x.x`. What would you check first?**  
That is an APIPA address, meaning DHCP failed. Check that `CLINICAL F0/3` or `F0/4` is in VLAN 20, VLAN 20 is allowed on `CLINICAL F0/24 ↔ CORE F0/1` and `CORE G0/1 ↔ R1 G0/0`, `R1 G0/0.20` is `up/up`, and `POOL_ICU` exists.

**Q41. Scenario: OPD cannot open `http://192.168.10.194`, though it can ping its gateway `192.168.10.1`. What could be wrong?**  
Check that `RECORDS` has static IP `192.168.10.194/27` with gateway `.193`, HTTP service is turned **On**, `CORE F0/3` is in VLAN 70, and `ACL_RECORDS_OUT` permits `192.168.10.0 0.0.0.31` to `host 192.168.10.194`.

**Q42. Scenario: A Pharmacy PC can still ping `192.168.10.194`. What is the most likely misconfiguration?**  
`ACL_RECORDS_OUT` is either missing from `interface GigabitEthernet0/0.70`, applied in the wrong direction (`in` instead of `out`), or contains a wildcard/IP typo.

---

## 10. Design Decisions

**Q43. Why use equal-size `/27` subnets instead of VLSM?**  
All six departments have identical client counts in the proposal, so `/27` provides a clean, consistent mask with spare capacity and simple planning. VLSM would be preferred if real department sizes differed dramatically.

**Q44. What is the purpose of your Python validation tool if you already use Packet Tracer?**  
The Python validator catches math errors, overlaps, duplicate IPs, ACL logic bugs, and config drift deterministically before deployment. Packet Tracer verifies actual runtime switching, DHCP, routing, and packet filtering.

---

## 11. Limitations and Future Scope

**Q45. Do VLANs and IP-based ACLs completely secure a hospital network? What would you add for production?**  
No. VLANs only separate broadcast domains, and IP-based ACLs trust the subnet rather than the user identity. A production hospital would add **HTTPS/TLS**, **802.1X and RBAC user authentication**, **port security and DHCP snooping**, **redundant routers/switches (HSRP, dual core)**, **dedicated native VLAN**, and **centralized logging/monitoring**.
