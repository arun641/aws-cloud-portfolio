# Lab 01: Read-Only AWS Account & IAM Security Audit

**Goal:** Safely inspect an AWS account using a least-privilege (`ReadOnlyAccess`) IAM user (`cli-lab-user`) via AWS CLI v2, understand how AWS CLI works under the hood, and document security findings.

---

## 1. How AWS CLI Works in the Backend

When you run an `aws` command in your terminal:
1. **Reads Credentials & Region:** AWS CLI reads your Access Key ID and Secret Access Key from `~/.aws/credentials` and your default region (`ap-south-1`) from `~/.aws/config`.
2. **Signs the Request (SigV4):** Your Secret Access Key is **never sent over the network**. Instead, the CLI creates a cryptographic **Signature Version 4 (SigV4)** HMAC-SHA256 signature for the request.
3. **Calls the AWS Service Endpoint over HTTPS:**
   - Global services like **IAM** go to `https://iam.amazonaws.com`.
   - Regional services like **EC2/VPC** go to `https://ec2.ap-south-1.amazonaws.com`.
4. **IAM Policy Evaluation:** AWS checks whether `cli-lab-user` is allowed to perform that action (e.g., `iam:ListUsers`). Because `ReadOnlyAccess` is attached, `List*` / `Describe*` / `Get*` succeed, while `Create*` / `Delete*` are denied.
5. **Filters & Formats Output:** AWS returns JSON; `--query` (JMESPath) filters the fields, and `--output table` formats it cleanly.

---

## 2. Commands Used & What Each Does

### A. Verify Identity
```bash
aws sts get-caller-identity --query 'Arn' --output text
```
- Calls **AWS STS (Security Token Service)** to confirm which IAM user or role is authenticated.

### B. Audit IAM Summary, Users, Groups & Password Policy
```bash
aws iam get-account-summary --query 'SummaryMap.{Users:Users,Groups:Groups,Roles:Roles,AccountMFAEnabled:AccountMFAEnabled,MFADevicesInUse:MFADevicesInUse}' --output table
aws iam list-users --query 'Users[*].{UserName:UserName,CreateDate:CreateDate,PasswordLastUsed:PasswordLastUsed}' --output table
aws iam list-groups --query 'Groups[*].{GroupName:GroupName,CreateDate:CreateDate}' --output table
aws iam get-account-password-policy --output table
```

### C. Check S3, VPC, and EC2 Baseline (`ap-south-1`)
```bash
aws s3api list-buckets --query 'Buckets[*].{Name:Name,CreationDate:CreationDate}' --output table
aws ec2 describe-vpcs --query 'Vpcs[*].{VpcId:VpcId,CidrBlock:CidrBlock,IsDefault:IsDefault}' --output table
aws ec2 describe-instances --query 'Reservations[*].Instances[*].{Id:InstanceId,State:State.Name,Type:InstanceType}' --output table
```

---

## 3. Audit Findings (Baseline)

| Check | Result | Status |
|---|---|---|
| **Root Account MFA** (`AccountMFAEnabled`) | Enabled (`1`) | Pass |
| **IAM User MFA** (`administrator`) | Virtual MFA enabled (`MFADevicesInUse: 2`) | Pass |
| **CLI Least Privilege** (`cli-lab-user`) | `ReadOnlyAccess` only, no console password | Pass |
| **Custom IAM Password Policy** | Not configured (`NoSuchEntity`) | Action Needed |
| **S3 Buckets** | `0` buckets | Clean |
| **VPCs (`ap-south-1`)** | 1 default VPC (`172.31.0.0/16`) | Baseline |
| **EC2 Instances (`ap-south-1`)** | `0` instances | Clean (No idle cost) |

---

## 4. Next Security Improvement
- Configure a **custom IAM password policy** (minimum 12–14 characters, require uppercase/lowercase/numbers/symbols, prevent password reuse) from the `administrator` account.
