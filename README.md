# proactive-infrastructure-architect-poc

**Multi-Cloud Infrastructure Architecture POC** — Proactive Appointments / Infrastructure Architect

Demonstrates infrastructure architecture engineering capabilities: Terraform modules for AWS and Azure hybrid infrastructure, Ansible IaC for hybrid Linux estate, Kubernetes platform with OPA/Gatekeeper policy enforcement and NetworkPolicy segmentation, GitLab CI/CD pipeline with Conftest policy gates, and Python compliance reporting.

---

## Architecture Overview

```
Terraform IaC (AWS + Azure)
    ├── AWS: VPC, EKS, IAM, KMS, Security Hub, GuardDuty
    └── Azure: VNet, AKS, NSG, Key Vault (ARM template)
    ↓
Ansible Configuration Management
    └── Hybrid Linux estate: OS hardening, patching, compliance baseline
    ↓
Kubernetes Platform (EKS / AKS)
    ├── OPA/Gatekeeper: policy-as-code enforcement
    ├── NetworkPolicy: namespace segmentation
    └── Trivy: container image vulnerability scanning
    ↓
GitLab / GitHub Actions CI/CD
    ├── terraform fmt + validate
    ├── Conftest OPA policy gates (no public S3, encryption required)
    ├── ansible-lint
    └── kubectl dry-run
    ↓
Python Compliance Reporting
    └── infrastructure_compliance_report.py — AWS Config, Security Hub aggregation
```

---

## Repository Structure

```
proactive-infrastructure-architect-poc/
├── .github/workflows/
│   └── infra-pipeline.yml              # CI: validate, policy gate, lint
├── terraform/
│   └── modules/
│       ├── aws-eks-cluster/            # VPC, EKS, IAM, KMS, Security Hub
│       │   ├── main.tf
│       │   └── variables.tf
│       └── azure-aks-cluster/          # VNet, AKS, NSG
│           └── main.tf
├── ansible/
│   └── roles/hybrid-baseline/
│       └── tasks/main.yml              # OS hardening and compliance baseline
├── kubernetes/
│   └── policies/
│       ├── gatekeeper-require-labels.yaml
│       └── network-policy-default-deny.yaml
├── scripts/
│   └── infrastructure_compliance_report.py
└── requirements.txt
```

---

## Key Capabilities

| Capability | Implementation |
|---|---|
| **AWS Infrastructure IaC** | Terraform: VPC, EKS, IAM least-privilege, KMS encryption, Security Hub |
| **Azure Infrastructure IaC** | Terraform: VNet, AKS, NSG, Key Vault ARM template |
| **Hybrid Config Management** | Ansible role: OS hardening, CIS baseline, patching automation |
| **Kubernetes Security** | OPA/Gatekeeper constraints, NetworkPolicy default-deny, Trivy scanning |
| **CI/CD Policy Gates** | GitHub Actions: Conftest IaC policy validation, terraform validate, ansible-lint |
| **Compliance Reporting** | Python: AWS Security Hub + Config aggregation with CSV/JSON output |
