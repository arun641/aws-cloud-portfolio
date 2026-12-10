# Lab 03: Scalable Compute — ALB, Auto Scaling & Bastion-Free SSM (System Design)

**Goal:** Design a horizontally scalable, fault-tolerant compute tier using an **Application Load Balancer (ALB)**, **Auto Scaling Group (ASG)** across multiple Availability Zones, and **AWS Systems Manager (SSM) Session Manager** for zero-SSH, bastion-free administration.

---

## 1. Architecture Diagram

Generated via Diagram-as-Code ([`generate_diagram.py`](generate_diagram.py)):

![Module 2: Scalable Compute Architecture](alb_asg_ssm_architecture.png)

---

## 2. Live Baseline Check (`ap-south-1`)

Verified via `cli-lab-user` (`ReadOnlyAccess`):

```bash
aws elbv2 describe-load-balancers --query 'LoadBalancers[*].{Name:LoadBalancerName,Type:Type,Scheme:Scheme}' --output table
aws autoscaling describe-auto-scaling-groups --query 'AutoScalingGroups[*].{Name:AutoScalingGroupName,Min:MinSize,Desired:DesiredCapacity,Max:MaxSize}' --output table
aws ssm describe-instance-information --query 'InstanceInformationList[*].{Id:InstanceId,PingStatus:PingStatus,Platform:PlatformName}' --output table
```

- **Observed Baseline:** `0` ALBs, `0` ASGs, `0` SSM-managed instances (clean account, no idle compute charges).

---

## 3. Solutions Architecture & System Design Deep Dive

### A. Why Application Load Balancer (ALB) — Layer 7
- **Layer 7 Intelligence:** Routes based on URL path (`/api/*`, `/images/*`) or hostname (`app.example.com`).
- **TLS Termination:** Terminates HTTPS (`443`) at the ALB using ACM certificates so backend EC2s don't waste CPU on TLS handshakes.
- **Health Checks:** Periodically probes Target Group endpoints (e.g., `GET /health`); automatically stops sending traffic to unhealthy instances.
- **Security:** Sits in **Public Subnets** behind **AWS WAF**; backend EC2 Security Groups accept traffic **only from the ALB Security Group** (never `0.0.0.0/0`).

| Load Balancer | OSI Layer | Best Use Case |
|---|---|---|
| **ALB** (Application) | Layer 7 (HTTP/HTTPS) | Web apps, REST APIs, microservices, path/host routing |
| **NLB** (Network) | Layer 4 (TCP/UDP) | Ultra-low latency, static IP, millions of req/sec, non-HTTP protocols |
| **GWLB** (Gateway) | Layer 3 (IP) | Inline third-party firewall appliances |

### B. Auto Scaling Group (ASG) Mechanics
- **Launch Template:** Defines AMI, instance type, IAM instance profile, Security Group, and user-data bootstrap script.
- **Multi-AZ Distribution:** Spreads instances evenly across `ap-south-1a` and `ap-south-1b` (`Min: 2`, `Desired: 2`, `Max: 6`).
- **Target Tracking Scaling:** CloudWatch monitors CPU utilization (e.g., target `50%`) or `ALBRequestCountPerTarget`, automatically scaling out during traffic spikes and scaling in to save cost.
- **Graceful Scale-In:** ALB **Deregistration Delay** drains in-flight HTTP requests before terminating an instance.

### C. Bastion-Free Access with AWS SSM Session Manager
Replacing legacy Bastion Hosts + SSH (`port 22`) with **SSM Session Manager** is a major cloud security upgrade:

| Dimension | Legacy Bastion + SSH (Port 22) | AWS SSM Session Manager |
|---|---|---|
| **Inbound Ports** | Requires Port `22` open on Bastion SG | **Zero** inbound ports (`0` port 22 rules) |
| **Key Management** | `.pem` SSH keys to rotate & protect | **No SSH keys** — uses IAM permissions |
| **Audit Logging** | Hard to track exact commands | Full session logs in **CloudTrail + S3/CloudWatch** |
| **Network Path** | Public IP on Bastion host | Private **SSM VPC Interface Endpoints** (`ssm`, `ssmmessages`, `ec2messages`) |

> **IAM Requirement:** Attach the AWS managed policy `AmazonSSMManagedInstanceCore` to the EC2 **IAM Instance Profile** (role).

---

## 4. Regenerate the Diagram
```bash
/home/arunkumar/Documents/AWS/.venv/bin/python generate_diagram.py
```
