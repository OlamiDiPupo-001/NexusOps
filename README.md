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
NexusOps/
├── README.md
├── LICENSE
├── .gitignore  .gitattributes
├── .pre-commit-config.yaml  .markdownlint.yaml  pyproject.toml
├── .github/
│   ├── workflows/ci.yml
│   ├── dependabot.yml
│   └── pull_request_template.md
├── docs/
│   ├── 00-business-case.md
│   ├── decisions.md  challenges-and-solutions.md  pending-incidents.md  start-profiles.md
│   ├── phase-0/         (postings index, skills matrix, gap decisions)
│   ├── architecture/    (ip-plan, firewall-flow-matrix, both diagrams, rbac-model)
│   ├── itil/            (priority matrix, SLAs, escalation tiers, templates)
│   ├── runbooks/        (_TEMPLATE.md)
│   ├── dr/              (RTO/RPO tiers, restore-test logs)
│   └── app-support/     (service map, SQL runbook, API guide, onboarding)
├── l1-network/   l2-identity/   l3-endpoints/
├── l4-itsm/cmdb/        (ci-seed.csv goes here)
├── l5-monitoring/   l6-resilience/   l7-security/
├── l8-cloud/        (Terraform)
├── l9-automation/   (Python orchestrator, PowerShell modules, tests)
├── itsm-portability/servicenow/
├── evidence/        (sanitized screenshots and logs only)
├── tools/           (runbook_evidence_lint.py and its tests)
└── reports/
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
