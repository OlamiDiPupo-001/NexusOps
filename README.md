# NexusOps

Converged Enterprise IT Infrastructure, Operations & Security Lab.

> **Status: Phase 3 scaffolding.** This README is a stub and is rebuilt in Phase 18.

## Lab-generated disclosure

NexusOps is a virtualized lab. There is no physical hardware, no real users and no real traffic.
All user records are synthetic, all attacks are simulated on lab hosts I own, and every incident,
problem and change is created by deliberate fault injection or lab activity. Service levels are
simulated and lab-scaled.

## Repository structure

```text
docs/              business case, architecture, ITIL documents, runbooks, DR, app support
l1-network/        pfSense, VLANs, VPN
l2-identity/       Active Directory, GPO, RBAC, Entra ID Free
l3-endpoints/      domain-joined clients, patching, asset inventory
l4-itsm/           GLPI configuration and CMDB seed
l5-monitoring/     Zabbix, SNMP, Grafana, alert-to-ticket webhook
l6-resilience/     backup jobs and restore tests
l7-security/       Wazuh, ATT&CK simulations, detection rules
l8-cloud/          Terraform for the GCP node
l9-automation/     nexusops-daily orchestrator, PowerShell modules, tests
itsm-portability/  ServiceNow drill evidence
evidence/          sanitized screenshots and logs only
tools/             runbook evidence lint and its tests
reports/           generated, sanitized daily reports
```

## Quality gates

Pre-commit (local) and GitHub Actions (remote) run: gitleaks, ruff, mypy, markdownlint,
conventional-commit check, PSScriptAnalyzer, `terraform fmt` and the runbook-evidence lint.

## Setup

```text
pip install pre-commit
pre-commit install
pre-commit run --all-files
```
