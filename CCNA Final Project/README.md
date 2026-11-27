# Enterprise Multi-Area Network Design & Implementation (CCNA Final Project)

A comprehensive enterprise network simulation built from scratch using **Cisco Packet Tracer**. This project demonstrates end-to-end network architecture, high availability, dynamic routing, centralized network services, link aggregation, and traffic filtering across multiple departments and OSPF areas.

---

## 📋 Project Requirements

![Project Requirements](requirements.png)

1. **Multi-Area OSPF:** Build an OSPF network from scratch so all internal networks can communicate seamlessly.
2. **Centralized Logging (SYSLOG):** Configure SYSLOG across all routers to send system logs to server `192.200.1.10`.
3. **Time Synchronization (NTP):** Configure NTP across all routers to synchronize clocks with NTP server `192.200.1.10`.
4. **Centralized IP Addressing (DHCP):** Configure DHCP server `192.168.1.10` to dynamically distribute IP addresses to all subnets.
5. **Internet Access (NAT/PAT):** Configure NAT Overload on edge router `R1` to allow all internal networks to access the internet.
6. **Security Policy - IT Department (ACL):** Deny the IT network (`192.168.2.0/24`) from accessing web/internet services on server `192.200.1.10` while permitting all other services.
7. **Security Policy - Sales Department (ACL):** Deny the Sales network (`192.168.4.0/24`) from accessing WEB services on `192.200.1.10` while permitting all other services.
8. **Link Aggregation (EtherChannel):** Configure Layer 2 EtherChannel using **LACP** between switches in the Admin department (`Admin 6` and `Admin 7`).
9. **Network Segmentation (VLANs & Inter-VLAN Routing):** Create VLANs (`Admin6` and `Admin7`) in the Admin network and enable routing between them.
10. **First-Hop Redundancy (HSRP):** Implement HSRP in the Accounting network (`192.168.9.0/24`) for high availability, setting **R3 as Active** and **R4 as Passive (Standby)**.

---

## 🗺️ Network Topology

![Network Topology](topology.png)

### Architectural Overview & IP Addressing Scheme

| Zone / Area | Device / Department | Interface | IP Address / Subnet | Role / Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Area 1 (Green)** | **R0** - IT LAN | `Fa0/0` | `192.168.2.1 /24` | Default Gateway for IT |
| **Area 1 (Green)** | **R0** - Server Link | `Fa6/0` | `192.200.1.11 /24` | Gateway for NTP/Syslog/Web Server |
| **Area 1 (Green)** | **Server2** (NTP/Syslog/Web) | `Fa0` | `192.200.1.10 /24` | Centralized Monitoring & Web Server |
| **Area 1 (Green)** | **R0 ↔ R1** Link | `Fa1/0` ↔ `Fa0/0` | `200.100.10.4 /30` | `.6` on R0, `.5` on R1 |
| **Area 1 (Green)** | **R1** - Sales LAN | `Fa0/1` | `192.168.4.1 /24` | Default Gateway for Sales |
| **External (WAN)** | **R1 ↔ ISP** Link | `Fa1/0` ↔ `Gig0/0` | `200.1.1.8 /30` | `.9` on R1, `.10` on ISP (Excluded from OSPF) |
| **Area 0 (Orange)** | **R1 ↔ R2** Link | `Gig7/0` ↔ `Gig7/0` | `200.100.10.8 /30` | `.10` on R1 (ABR), `.9` on R2 |
| **Area 0 (Orange)** | **R2** - DHCP Server Link | `Fa1/0` | `192.168.1.1 /24` | Gateway for Central DHCP Server |
| **Area 0 (Orange)** | **Server-PT** (DHCP) | `Fa0` | `192.168.1.10 /24` | Central DHCP Server for all VLANs/LANs |
| **Area 0 (Orange)** | **R2** - Admin 6 (VLAN 6) | `Fa0/0.6` | `192.168.6.1 /24` | Router-on-a-Stick Sub-interface |
| **Area 0 (Orange)** | **R2** - Admin 7 (VLAN 7) | `Fa0/0.7` | `192.168.7.1 /24` | Router-on-a-Stick Sub-interface |
| **Area 0 (Orange)** | **R2 ↔ R3** Link | `Gig8/0` ↔ `Gig8/0` | `172.15.15.0 /30` | `.1` on R2, `.2` on R3 (ABR) |
| **Area 2 (Blue)** | **R3 ↔ R4** Link | `Gig6/0` ↔ `Gig7/0` | `172.15.15.4 /30` | `.5` on R3, `.6` on R4 |
| **Area 2 (Blue)** | **R3** - Accounting LAN | `Fa0/0` | `192.168.9.2 /24` | HSRP **Active** Router (Priority 110) |
| **Area 2 (Blue)** | **R4** - Accounting LAN | `Fa0/0` | `192.168.9.3 /24` | HSRP **Standby** Router (Priority 100) |
| **Area 2 (Blue)** | **HSRP Virtual Gateway** | Virtual | `192.168.9.1 /24` | Shared Default Gateway for Accounting |

---

## 🛠️ Step-by-Step Implementation & Engineering Concepts

### 1. VLANs & Layer 2 EtherChannel with LACP (Requirements 8 & 9)
* **Concept:** In the Admin department, users are segmented into two logical broadcast domains (**VLAN 6** for `Admin6` and **VLAN 7** for `Admin7`). Two physical links connect `Multilayer Switch0` and `Multilayer Switch1`. Normally, Spanning Tree Protocol (STP) blocks one redundant link to prevent Layer 2 loops. By bundling them using **LACP (IEEE 802.3ad)** into a single logical interface (`Port-Channel 1`), we prevent STP blocking, double the available bandwidth, and achieve sub-second link failover.
* **Key Configuration Note:** Both switches are configured in `active` mode to actively negotiate LACP packets, and `Port-Channel 1` is set to `trunk` mode using `802.1Q` encapsulation allowing only VLANs `6,7`.

#### Multilayer Switch0 (Left - Connected to R2):
```cisco
enable
configure terminal
vlan 6
 name Admin6
vlan 7
 name Admin7
exit

! Access ports for Admin 6 PCs (adjust port numbers to match physical connections)
interface range fastEthernet 0/4 - 6
 switchport mode access
 switchport access vlan 6
 spanning-tree portfast
exit

! LACP EtherChannel bundle
interface range fastEthernet 0/2 - 3
 shutdown
 channel-group 1 mode active
 no shutdown
exit

interface port-channel 1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 6,7
exit

! Trunk uplink to Router R2
interface fastEthernet 0/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 6,7
exit
```

#### Multilayer Switch1 (Right):
```cisco
enable
configure terminal
vlan 6
 name Admin6
vlan 7
 name Admin7
exit

! Access ports for Admin 7 PCs
interface range fastEthernet 0/3 - 5
 switchport mode access
 switchport access vlan 7
 spanning-tree portfast
exit

! LACP EtherChannel bundle
interface range fastEthernet 0/1 - 2
 shutdown
 channel-group 1 mode active
 no shutdown
exit

interface port-channel 1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 6,7
exit
```

---

### 2. Inter-VLAN Routing (Router-on-a-Stick) on R2
* **Concept:** To allow `VLAN 6` and `VLAN 7` to communicate with each other, reach the central DHCP server, and access external networks, physical interface `Fa0/0` on `R2` is divided into logical sub-interfaces (`Fa0/0.6` and `Fa0/0.7`) tagged with IEEE 802.1Q VLAN IDs. Each sub-interface includes `ip helper-address` to forward DHCP broadcasts to `192.168.1.10`.

```cisco
enable
configure terminal
interface fastEthernet 0/0
 no shutdown
exit

interface fastEthernet 0/0.6
 encapsulation dot1Q 6
 ip address 192.168.6.1 255.255.255.0
 ip helper-address 192.168.1.10
exit

interface fastEthernet 0/0.7
 encapsulation dot1Q 7
 ip address 192.168.7.1 255.255.255.0
 ip helper-address 192.168.1.10
exit
```

---

### 3. First-Hop Redundancy with HSRP (Requirement 10)
* **Concept:** In the Accounting network (`192.168.9.0/24`), relying on a single router creates a Single Point of Failure. **HSRP (Hot Standby Router Protocol)** allows `R3` and `R4` to share a single **Virtual IP (`192.168.9.1`)** and Virtual MAC address as the Default Gateway for end hosts.
  * **R3 (Active):** Configured with `priority 110` (higher than default `100`) and `preempt` so it always assumes the active role whenever online.
  * **R4 (Passive/Standby):** Listens to HSRP Hello messages (sent every 3 seconds). If R3 fails (Hold timer of 10 seconds expires), R4 seamlessly takes over packet forwarding without disrupting user connectivity.

#### Router R3 (Active):
```cisco
enable
configure terminal
interface fastEthernet 0/0
 ip address 192.168.9.2 255.255.255.0
 ip helper-address 192.168.1.10
 standby 1 ip 192.168.9.1
 standby 1 priority 110
 standby 1 preempt
 no shutdown
exit
```

#### Router R4 (Standby / Passive):
```cisco
enable
configure terminal
interface fastEthernet 0/0
 ip address 192.168.9.3 255.255.255.0
 ip helper-address 192.168.1.10
 standby 1 ip 192.168.9.1
 standby 1 priority 100
 no shutdown
exit
```

---

### 4. Multi-Area OSPF Dynamic Routing (Requirement 1)
* **Concept:** The network is segmented into three OSPF areas (**Area 0** as the Backbone, **Area 1**, and **Area 2**) using Process ID `1` to optimize routing table sizes and localize topology changes.
  * **Area Border Routers (ABRs):** `R1` (bridges Area 1 & Area 0) and `R3` (bridges Area 0 & Area 2) maintain separate Link-State Databases (LSDBs) for each connected area. Both ends of any point-to-point link must reside in the exact same OSPF area to form an adjacency.
  * **ISP Exclusion & Default Route Propagation:** The external ISP subnet (`200.1.1.8/30`) is intentionally excluded from OSPF. Instead, a static default route (`0.0.0.0/0`) is configured on `R1` and injected into OSPF via `default-information originate`.
  * **Passive Interfaces:** Configured on all LAN/Server interfaces to prevent unnecessary OSPF Hello traffic from flooding end devices.

#### Router R0 (Area 1):
```cisco
enable
configure terminal
router ospf 1
 router-id 1.1.1.1
 network 192.168.2.0 0.0.0.255 area 1
 network 192.200.1.0 0.0.0.255 area 1
 network 200.100.10.4 0.0.0.3 area 1
 passive-interface fastEthernet 0/0
 passive-interface fastEthernet 6/0
exit
```

#### Router R1 (ABR: Area 1 & Area 0 + Edge Router):
```cisco
enable
configure terminal
ip route 0.0.0.0 0.0.0.0 200.1.1.10
router ospf 1
router-id 2.2.2.2
network 200.100.10.4 0.0.0.3 area 1
network 192.168.4.0 0.0.0.255 area 1
network 200.100.10.8 0.0.0.3 area 0
passive-interface fastEthernet 0/1
default-information originate
exit
```

#### Router R2 (Backbone - Area 0):
```cisco
enable
configure terminal
router ospf 1
 router-id 3.3.3.3
 network 200.100.10.8 0.0.0.3 area 0
 network 172.15.15.0 0.0.0.3 area 0
 network 192.168.1.0 0.0.0.255 area 0
 network 192.168.6.0 0.0.0.255 area 0
 network 192.168.7.0 0.0.0.255 area 0
 passive-interface fastEthernet 1/0
 passive-interface fastEthernet 0/0.6
 passive-interface fastEthernet 0/0.7
exit
```

#### Router R3 (ABR: Area 0 & Area 2):
```cisco
enable
configure terminal
router ospf 1
 router-id 4.4.4.4
 network 172.15.15.0 0.0.0.3 area 0
 network 172.15.15.4 0.0.0.3 area 2
 network 192.168.9.0 0.0.0.255 area 2
 passive-interface fastEthernet 0/0
exit
```

#### Router R4 (Area 2):
```cisco
enable
configure terminal
router ospf 1
 router-id 5.5.5.5
 network 172.15.15.4 0.0.0.3 area 2
 network 192.168.9.0 0.0.0.255 area 2
 passive-interface fastEthernet 0/0
exit
```

---

### 5. Centralized DHCP Configuration (Requirement 4)
* **Concept:** A single DHCP server (`192.168.1.10`) serves IP addresses across all remote subnets. Because routers drop Layer 2 broadcasts by default, `ip helper-address 192.168.1.10` is configured on every LAN gateway interface (`R0 Fa0/0`, `R1 Fa0/1`, `R2 Fa0/0.6`, `R2 Fa0/0.7`, `R3 Fa0/0`, `R4 Fa0/0`) to convert DHCP Discover broadcasts into unicast packets directed to the server.
* **Address Exclusion Strategy:** All pools start from `.6` to reserve the first 5 addresses in each subnet for gateways, HSRP virtual IPs, and static infrastructure devices.

| Pool Name | Default Gateway | Start IP Address | Subnet Mask | Target Department |
| :--- | :--- | :--- | :--- | :--- |
| `IT_Pool` | `192.168.2.1` | `192.168.2.6` | `255.255.255.0` | IT Network |
| `Sales_Pool` | `192.168.4.1` | `192.168.4.6` | `255.255.255.0` | Sales Network |
| `Admin6_Pool` | `192.168.6.1` | `192.168.6.6` | `255.255.255.0` | Admin VLAN 6 |
| `Admin7_Pool` | `192.168.7.1` | `192.168.7.6` | `255.255.255.0` | Admin VLAN 7 |
| `Accounting_Pool` | `192.168.9.1` *(HSRP VIP)* | `192.168.9.6` | `255.255.255.0` | Accounting Network |

---

### 6. Internet Connectivity via NAT Overload / PAT (Requirement 5)
* **Concept:** Since the organization has multiple private `192.168.x.x` networks and only one public IPv4 address (`200.1.1.9`) assigned to the ISP link on `R1`, **Port Address Translation (PAT / NAT Overload)** is implemented. All internal-facing interfaces on `R1` (`Fa0/0`, `Fa0/1`, `Gig7/0`) must be marked as `ip nat inside` so traffic arriving from remote areas (Area 0 and Area 2) is properly translated when exiting `Fa1/0` (`ip nat outside`).

```cisco
enable
configure terminal
interface fastEthernet 1/0
 ip nat outside
exit

interface fastEthernet 0/0
 ip nat inside
exit

interface fastEthernet 0/1
 ip nat inside
exit

interface gigabitEthernet 7/0
 ip nat inside
exit

access-list 1 permit 192.168.0.0 0.0.255.255
ip nat inside source list 1 interface fastEthernet 1/0 overload
exit
```

---

### 7. Traffic Filtering with Extended ACLs (Requirements 6 & 7)
* **Concept:** **Extended Access Control Lists** are used because filtering depends on both source subnet, destination host (`192.200.1.10`), and Layer 4 TCP ports (`80` for HTTP and `443` for HTTPS). Per Cisco best practices, Extended ACLs are placed **as close to the source as possible** (`inbound`) to drop unauthorized packets immediately without wasting network bandwidth. An explicit `permit ip any any` is included at the end to override the implicit `deny all` and allow ICMP/other services.

#### On Router R0 (Blocking IT Web Access):
```cisco
enable
configure terminal
ip access-list extended BLOCK_IT_WEB
 deny tcp 192.168.2.0 0.0.0.255 host 192.200.1.10 eq 80
 deny tcp 192.168.2.0 0.0.0.255 host 192.200.1.10 eq 443
 permit ip any any
exit

interface fastEthernet 0/0
 ip access-group BLOCK_IT_WEB in
exit
```

#### On Router R1 (Blocking Sales Web Access):
```cisco
enable
configure terminal
ip access-list extended BLOCK_SALES_WEB
 deny tcp 192.168.4.0 0.0.0.255 host 192.200.1.10 eq 80
 deny tcp 192.168.4.0 0.0.0.255 host 192.200.1.10 eq 443
 permit ip any any
exit

interface fastEthernet 0/1
 ip access-group BLOCK_SALES_WEB in
exit
```

---

### 8. Centralized Monitoring & Time Sync: SYSLOG & NTP (Requirements 2 & 3)
* **Concept:** To ensure accurate incident correlation and centralized event auditing across all 5 routers, **NTP (Network Time Protocol)** synchronizes every router's hardware clock with `192.200.1.10`, while **SYSLOG** forwards real-time system status messages (interface state changes, routing updates) to the central server. *(Note: `Server2` is connected to `R0` via a Copper Cross-Over cable since both are Layer 3 devices).*

#### Applied on all Routers (R0, R1, R2, R3, R4):
```cisco
enable
configure terminal
logging trap informational
logging 192.200.1.10
ntp server 192.200.1.10
exit
```

---

## ✅ Verification & Testing Summary

All 10 requirements were thoroughly tested and verified using Cisco IOS CLI commands and end-host utilities:

* **OSPF Verification (`show ip ospf neighbor` & `show ip route`):** Confirmed `FULL` neighbor adjacencies across all areas and presence of Inter-Area (`O IA`) routes plus the propagated external default route (`O*E2 0.0.0.0/0`).
* **EtherChannel Verification (`show etherchannel summary`):** Verified `Po1(SU)` operating over `LACP` with bundled physical ports showing status `(P)`.
* **HSRP Verification (`show standby brief`):** Confirmed `R3` in `Active` state and `R4` in `Standby` state sharing `192.168.9.1`. Simulated link failure on R3 confirmed automatic failover to R4 with minimal packet loss.
* **DHCP Verification:** Verified all PCs across IT, Sales, Admin 6, Admin 7, and Accounting dynamically leased valid IPs and gateways via `ip helper-address`.
* **NAT/PAT Verification (`show ip nat translations` on R1):** Verified multiple internal hosts (`192.168.6.x`, `192.168.7.x`, `192.168.9.x`) successfully translating to `200.1.1.9` with unique port mappings when pinging the ISP (`200.1.1.10`).
* **ACL Verification:**
  * Web browser requests from **IT** and **Sales** to `http://192.200.1.10` resulted in **`Request Timeout`** (blocked as required), while `ping 192.200.1.10` succeeded.
  * Web browser requests from **Admin (`PC2`)** and **Accounting** to `http://192.200.1.10` successfully loaded the web page.
* **SYSLOG & NTP Verification (`show ntp status` & Server Syslog Tab):** Verified clock synchronization across routers and confirmed real-time log capture on `192.200.1.10`.

