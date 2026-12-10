# Lab 02: AWS VPC & Multi-AZ Network Architecture (System Design)

**Goal:** Inspect the live AWS Default VPC in `ap-south-1`, understand why production architectures do not use it directly, and design a **High-Availability Multi-AZ 3-Tier VPC** using `mingrammer/diagrams`.

---

## 1. Production Multi-AZ VPC Architecture Diagram

Generated via Diagram-as-Code ([`generate_diagram.py`](generate_diagram.py)):

![Production Multi-AZ VPC Architecture](vpc_multi_az_architecture.png)

---

## 2. Live Default VPC Audit (`ap-south-1`)

Inspected using `cli-lab-user` (`ReadOnlyAccess`):

```bash
aws ec2 describe-vpcs --query 'Vpcs[*].{CidrBlock:CidrBlock,IsDefault:IsDefault}' --output table
aws ec2 describe-subnets --query 'Subnets[*].{AZ:AvailabilityZone,CIDR:CidrBlock,DefaultForAZ:DefaultForAz,PublicIPOnLaunch:MapPublicIpOnLaunch}' --output table
aws ec2 describe-route-tables --query 'RouteTables[*].Routes[*].{Dest:DestinationCidrBlock,Target:GatewayId}' --output table
aws ec2 describe-security-groups --query 'SecurityGroups[*].{GroupName:GroupName,InboundRules:length(IpPermissions),OutboundRules:length(IpPermissionsEgress)}' --output table
aws ec2 describe-network-acls --query 'NetworkAcls[*].{IsDefault:IsDefault,RuleCount:length(Entries),SubnetAssociations:length(Associations)}' --output table
```

### Observed Baseline
- **Default VPC CIDR:** `172.31.0.0/16`
- **Subnets (3 AZs):**
  - `ap-south-1a` (`172.31.32.0/20`) — `MapPublicIpOnLaunch: True`
  - `ap-south-1b` (`172.31.0.0/20`) — `MapPublicIpOnLaunch: True`
  - `ap-south-1c` (`172.31.16.0/20`) — `MapPublicIpOnLaunch: True`
- **Route Table:** `172.31.0.0/16 -> local`, `0.0.0.0/0 -> <igw-id>`
- **Security:** 1 default Security Group, 1 default NACL associated with all 3 subnets.

### Why Production Does Not Use the Default VPC
In the Default VPC, **every subnet is public** (`0.0.0.0/0 -> IGW` and auto-assign Public IP enabled). Placing backend servers or databases there exposes them directly to the internet if a Security Group is misconfigured.

---

## 3. Solutions Architecture & System Design Deep Dive

### A. 3-Tier Subnet Segmentation (Defense in Depth)
1. **Public Subnets (`10.0.1.0/24`, `10.0.2.0/24`):**
   - Host only **internet-facing** components: Application Load Balancer (ALB) and NAT Gateways.
   - Route table: `0.0.0.0/0 -> Internet Gateway (IGW)`.
2. **Private App Subnets (`10.0.11.0/24`, `10.0.12.0/24`):**
   - Host application servers (EC2 / ECS / Lambda) with **no public IPs**.
   - Inbound traffic only comes from the ALB Security Group.
   - Outbound internet access (OS patches, external APIs) goes through a **NAT Gateway**.
3. **Private DB Subnets (`10.0.21.0/24`, `10.0.22.0/24`):**
   - Host RDS databases (Primary + Standby).
   - **No route to IGW or NAT Gateway** — completely isolated from the internet.

### B. Multi-AZ High Availability (HA)
- Placing NAT Gateways and subnets in **two separate Availability Zones** (`ap-south-1a` and `ap-south-1b`) ensures that if one data center (AZ) fails, the ALB routes traffic to the healthy AZ and **RDS Multi-AZ** automatically fails over to the standby.

### C. Cost & Security Trade-Off: NAT Gateway vs. VPC Gateway Endpoint
- **NAT Gateway** charges hourly + per-GB data processing fees.
- Adding a **free S3 VPC Gateway Endpoint** routes all S3 traffic directly over the private AWS backbone instead of through the NAT Gateway—improving both **security** and **monthly cost**.

### D. Security Groups vs. Network ACLs (NACLs)
| Feature | Security Group | Network ACL (NACL) |
|---|---|---|
| **Scope** | Instance / ENI level | Subnet level |
| **State** | **Stateful** (return traffic auto-allowed) | **Stateless** (must allow inbound & outbound) |
| **Rules** | Allow rules only | Allow & Deny rules (evaluated by rule number) |

### E. Key Networking Concepts (WAF, IGW, CIDR & IP Ranges)
- **AWS WAF (Layer 7 Firewall):** Inspects HTTP/HTTPS traffic (URLs, headers, body) to block SQLi, XSS, malicious bots, and DDoS floods before requests hit the ALB.
- **Internet Gateway (IGW):** Horizontally scaled VPC edge router that provides internet routing (`0.0.0.0/0 -> igw`) and **1-to-1 NAT** between Public/Elastic IPs and Private VPC IPs.
- **CIDR Sizing & AWS Reserved IPs (`2^(32 - prefix)`):**
  - `/32` = **1 IP** (used in Security Group rules/host routes, not subnets).
  - `/28` = **16 IPs (11 usable)** — smallest AWS subnet.
  - `/24` = **256 IPs (251 usable)** — common production subnet.
  - `/16` = **65,536 IPs** — largest AWS VPC/subnet.
  - **AWS reserves 5 IPs per subnet** (`.0` network, `.1` VPC router, `.2` Amazon DNS, `.3` future use, `.255` broadcast).
- **Why `10.0.0.0/16` instead of `192.168.x.x`?** AWS supports `192.168.0.0/16`, `172.16.0.0/12`, and `10.0.0.0/8`, but production VPCs usually avoid `192.168.x.x` so they don't overlap with home/office LANs or Site-to-Site VPNs.

---

## 4. Regenerate the Diagram
```bash
/home/arunkumar/Documents/AWS/.venv/bin/python generate_diagram.py
```
