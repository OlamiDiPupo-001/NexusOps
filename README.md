# NexusOps: Converged Enterprise IT Infrastructure, Operations and Security Lab

A virtualized mini-enterprise that I build, deliberately break, fix and document the way a real IT team would: segmented network and VPN, Active Directory with role-based access, ITIL 4 ticketing, monitoring that opens tickets automatically, a SIEM, tested backups, a cloud node built as code, and one automation script.

[![ci](https://github.com/OlamiDiPupo-001/NexusOps/actions/workflows/ci.yml/badge.svg)](https://github.com/OlamiDiPupo-001/NexusOps/actions/workflows/ci.yml)
[![license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

> **Status (last updated 2026-12-09):** build in progress. Phase 6 is in progress. Every value marked **TBD** has not been measured yet.

## 1. Problem statement and objectives

**Scenario.** Nexus Corp is a fictional company of about 40 staff in one small office plus about 5 remote workers. Its one business-critical application is an IT ticketing and asset system (GLPI). IT is three tiers (service desk, systems and network, engineering and vendor), all played by me.

**Problem.** Nexus Corp has grown without consistent IT operations. Users are onboarded ad hoc, access is granted per person instead of per role, failures are found by users instead of monitoring, backups have never been restore-tested, and incidents are handled informally with no priorities or service levels.

**What NexusOps proves.** A small IT team can run this environment reliably: secure remote access, role-based identity, monitored services, tested recovery, process-driven support and detectable security events, with measurable service levels.

**Objectives.**

1. Network access: a segmented network behind a default-deny firewall, with remote-access VPN and SNMPv3 telemetry.
2. Identity: an Active Directory domain with Group Policy and role-based access, plus scripted access reviews.
3. ITSM process: ITIL 4 incident, problem and change management with a calculated priority matrix, SLAs and escalation tiers.
4. Monitoring and integration: infrastructure monitoring that creates and updates tickets automatically.
5. Resilience: tiered RTO and RPO targets validated by measured restore tests.
6. Security operations: a SIEM that detects MITRE ATT&CK-mapped simulated attacks with tuned rules.
7. Hybrid cloud and automation: a cloud node provisioned as code, and a daily script that verifies backups and reports health.

The full business case is in [docs/00-business-case.md](docs/00-business-case.md). It was committed before any build work.

## Architecture

### Network diagram

![Network diagram](docs/architecture/network.png)

### Layered architecture

![Architecture diagram](docs/architecture/architecture.png)

Addressing, firewall policy and design decisions:

- [IP plan](docs/architecture/ip-plan.md)
- [Firewall flow matrix](docs/architecture/firewall-flow-matrix.md)
- [Architecture decision records](docs/decisions.md)
- [Start-profiles (which VMs run in which phase)](docs/start-profiles.md)

## Lab-generated disclosure and scope limits

**Everything here is lab-generated.** I injected the faults, ran them through a real process and documented the results. There are no real users, no real traffic and no production systems.

What this lab does **not** demonstrate:

- No physical hardware, cabling or on-site support.
- No real users. All accounts and data are synthetic.
- Attacks are simulated only, on lab hosts I own, snapshotted first.
- SLA targets and approvals are **simulated**. A documented self-review checklist stands in for a change advisory board.
- Because I inject and fix the faults myself, SLA attainment shows that I can run the process and report honestly. It does not show how I handle unplanned faults from real users.
- Zones are separate virtual networks. 802.1Q VLAN tagging is not used (ADR-002).
- Backups are stored on the same SSD as the VMs, so they are **not offsite** and the 3-2-1 rule is not met (ADR-001).
- One lab-only firewall exception exists: the WAN "block private networks" option is disabled because the VirtualBox NAT sends traffic from a private address (ADR-010).
- A host-only admin adapter is retained as a documented break-glass path (ADR-005).
- A single cloud provider is used.
- Entra ID Free lacks Conditional Access, Privileged Identity Management and automated access reviews, and keeps only short sign-in and audit log history. I document what I did instead.
- Windows Server and client images are evaluation licenses used within their terms.
- **ServiceNow:** drill in Phase 17b shows that the same ITIL concepts can be rebuilt in a second platform and integrated with monitoring.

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

Quality gates enforced by pre-commit and GitHub Actions: gitleaks (secret scanning), markdownlint, ruff, pytest, PSScriptAnalyzer, `terraform fmt` and a runbook-evidence lint that fails when a runbook lacks a record reference. Commits follow the conventional format and cite record IDs where relevant, for example `fix: restore DNS forwarder (INC-007)`.

## ITIL 4 operating model

Every ticketing deliverable follows this model. The values below are **design targets**, not results.

| ITIL 4 practice | In NexusOps | GLPI object |
| --- | --- | --- |
| Incident management | 20 incidents | Ticket (Incident) |
| Problem management | 3 problems with RCA and known-error articles | Problem |
| Change enablement | 3 changes with back-out plans | Change |
| Service level management | SLA timers, breach reporting | Service levels, escalation levels |
| Knowledge management | 10 or more KB articles | Knowledge base |
| Service configuration management | CIs linked to every record | Assets |

Priority is calculated from Impact and Urgency, not hand-picked.

| | Urgency High (stopped, no workaround) | Urgency Medium (degraded, workaround exists) | Urgency Low (minor) |
| --- | --- | --- | --- |
| **Impact High** (Tier 0/1 service or whole domain) | P1 Critical | P2 High | P3 Medium |
| **Impact Medium** (one Tier 2 service or department) | P2 High | P3 Medium | P4 Low |
| **Impact Low** (single user or device) | P3 Medium | P4 Low | P4 Low |

Simulated SLA targets:

| Priority | Time to own | Time to resolve | Calendar | Escalation |
| --- | --- | --- | --- | --- |
| P1 | 15 min | 4 h | 24x7 | Tier 2 at 50% of time to resolve; Tier 3 at 75% |
| P2 | 30 min | 8 h | 24x7 | Tier 2 at 75% |
| P3 | 4 business h | 3 business days | 8x5 | Tier 2 at breach |
| P4 | 1 business day | 5 business days | 8x5 | Review at breach |

Support tiers: Tier 1 service desk, Tier 2 systems and network, Tier 3 engineering and vendor (simulated through vendor documentation and community sources). Each tier is a separate GLPI user so handoffs appear in the history.

## Core concepts glossary

| Term | Plain meaning |
| --- | --- |
| CIDR / subnet | `10.20.30.0/24` means the first 24 bits are the network, leaving 254 usable host addresses |
| VLAN | A way to split one network into isolated broadcast domains; here modelled as separate virtual networks |
| Default-deny | Block all traffic between zones unless a rule explicitly allows it |
| Stateful firewall | Remembers connections, so only the initiating packet needs a rule |
| NAT | The firewall rewrites private source addresses to its own when traffic leaves |
| WireGuard AllowedIPs | A peer's permitted source addresses; also its routing table |
| SNMP v3 authPriv | Network monitoring with a user, authentication and encryption, unlike v2c community strings |
| AD, GPO | Active Directory domain services and Group Policy settings applied by OU |
| RBAC / AGDLP | Access by role: accounts into global groups, into domain local groups, which hold permissions |
| Least privilege | Give only the access needed for the task |
| CMDB / CI | The inventory of configuration items that tickets point to |
| Incident vs problem vs change | An incident is a disruption, a problem is the underlying cause of one or more incidents, a change is a controlled modification |
| SLA / SLI / SLO | The service promise, the measurement behind it, and the internal target |
| RCA | Root cause analysis: timeline, five whys, cause, fix, prevention |
| RTO / RPO | How long recovery may take, and how much data loss is acceptable measured in time |
| 3-2-1 backups | Three copies, two media types, one offsite |
| SIEM | A system that collects and correlates security logs |
| MITRE ATT\&CK | A catalogue of attacker tactics and techniques |
| True vs false positive | A real detection versus a noisy alert that needs tuning |
| IaC | Infrastructure described in code, such as Terraform |
| Idempotency | Running a script twice gives the same result as running it once |

## Roadmap

Detail is in [docs/roadmap.md](docs/roadmap.md)

## How to reproduce

**Host used:** Windows 11, 12th-gen Intel Core i5-12450H (8 cores), 16 GB RAM, about 150 GB free SSD, VirtualBox. Hyper-V and virtualization-based security were off so VirtualBox runs at full speed.

**Rules that keep it smooth on 16 GB:**

- Run only the VMs listed for the phase. Total guest RAM stays at or below 9.5 GB, with Task Manager "Available" above 1.5 GB.
- Boot order: FW01, then DC01 (wait 2 to 3 minutes), GLPI01, ZBX01, WAZ01, then clients. Shut down in reverse.
- At most two snapshots per VM, named `<VM>_P<phase>_<seq>_<state>`. Stop if free disk drops below 30 GB.
- Install media is kept outside the repository (VM disks, ISOs and raw captures are git-ignored).
- [Start-profiles (which VMs run in which phase)](docs/start-profiles.md)

**Build order:** follow the roadmap. Each phase has a runbook and README, a Definition of Done and an Evidence section. Configuration files that contain secrets (for example the pfSense `config.xml`) are **not** committed. Sanitized excerpts and rule tables are provided instead.

**Cloud cost:** budget alerts are created before any cloud resource exists, one e2-micro VM is used in an eligible region, and `terraform destroy` runs when idle. Spending ceiling: TBD (set in [docs/00-business-case.md](docs/00-business-case.md)). Actual spend: TBD.

## Key results

Targets are copied from the business case. If you change a target there, change it here. **Measured** stays TBD until the evidence exists.

| Area | Target | Measured | Evidence |
| --- | --- | --- | --- |
| Incident corpus | 20 incidents, every one linked to a CI | TBD | `reports/` ticket export |
| Problems, changes, KB | 3 problems with RCAs, 3 changes, 10 or more KB articles | TBD | `docs/itil/` |
| SLA attainment | At least 85% of incidents meet both time to own and time to resolve; at least 2 deliberate breaches documented | TBD | SLA report |
| Alert-to-ticket | At least 6 incidents auto-created by Zabbix; zero duplicates in recovery drills | TBD | Drill logs |
| Recovery | At least 4 documented restore tests; measured RTO and RPO per tier, passes and failures both recorded | TBD | `docs/dr/` restore-test logs |
| Detection | 3 of 3 simulated ATT\&CK techniques detected by tuned rules, with before and after alert counts | TBD | Wazuh rule records |
| Automation | Daily script covers backup verification, stale-account report and health report; at least 2 tickets created by it | TBD | Script output, CI |
| Documentation | Every runbook ends with an Evidence section; the lint passes in strict mode | TBD | CI |
| Cost | Cloud spend under the ceiling | TBD | Billing export (sanitized) |
| Schedule | Core phases complete within 16 weeks | TBD | Project board |

Recovery tiers (targets only):

| Tier | Systems | RTO | RPO |
| --- | --- | --- | --- |
| 0 | DC01, FW01 configuration | 2 h | 24 h |
| 1 | GLPI application and database | 4 h | 4 h (database dumps every 4 hours) |
| 2 | Zabbix, Wazuh | 8 h | 24 h |
| 3 | Clients, cloud node | 24 h | Rebuild |

Full recovery time is measured from the injected failure to verified service, including detection and decision. The technical restore time is recorded separately.

## Evidence index

**Rules.** A row becomes **Done** only when the file is committed, sanitized and referenced by a runbook or record. Screenshots hide passwords, keys, tokens, real IPs, email addresses and local user paths. Raw packet captures and configuration backups are kept out of the repository. Filenames for phases not yet built are provisional and may change when the phase starts.

**Naming.** Phase evidence: `P<phase>-<nn>-<what>.png`. Incident chains: `INC-<id>-<step>-<what>.png`, where the five steps are alert, ticket, diagnosis, fix and resolution. Scratch-log chains before GLPI existed: `PEND-<id>-<step>-<what>.png`.

### L1 Network and secure access

| File | Shows | Status |
| --- | --- | --- |
| [P05-01-fw01-adapters.png](evidence/l1-network/P05-01-fw01-adapters.png) | Six virtual adapters on the firewall VM | Done |
| [P05-02-interfaces.png](evidence/l1-network/P05-02-interfaces.png) | pfSense interfaces up with addresses | Done |
| [P05-03-rules-ADMIN.png](evidence/l1-network/P05-03-rules-ADMIN.png) | Admin interface rules | Done |
| [P05-03-rules-WAN.png](evidence/l1-network/P05-03-rules-WAN.png) | WAN rules | Done |
| [P05-03-rules-MGMT.png](evidence/l1-network/P05-03-rules-MGMT.png) | Management zone rules | Done |
| [P05-03-rules-SERVERS.png](evidence/l1-network/P05-03-rules-SERVERS.png) | Servers zone rules | Done |
| [P05-03-rules-CLIENTS.png](evidence/l1-network/P05-03-rules-CLIENTS.png) | Clients zone rules | Done |
| [P05-03-rules-DMZ.png](evidence/l1-network/P05-03-rules-DMZ.png) | DMZ rules | Done |
| [P05-03-rules-WireGuard.png](evidence/l1-network/P05-03-rules-WireGuard.png) | VPN rules | Done |
| [P05-04-test-results.png](evidence/l1-network/P05-04-test-results.png) | Allow and deny tests T1 to T7 | Done |
| [P05-05-firewall-log-blocks.png](evidence/l1-network/P05-05-firewall-log-blocks.png) | Default-deny blocks in the firewall log | Done |
| [P05-06-wg-status.png](evidence/l1-network/P05-06-wg-status.png) | VPN handshake (keys masked) | Done |
| [P05-07-f10-f15-tests.png](evidence/l1-network/P05-07-f10-f15-tests.png) | Allowed ports succeed, a listener on a blocked port still fails | Done |
| [P05-08-snmpv3-settings.png](evidence/l1-network/P05-08-snmpv3-settings.png) | SNMPv3 user and security level (passphrases masked) | Done |
| [P05-09-snmpwalk-and-negatives.png](evidence/l1-network/P05-09-snmpwalk-and-negatives.png) | Successful walk and three expected failures | Done |
| [P05-10-snmpv3-capture.png](evidence/l1-network/P05-10-snmpv3-capture.png) | Annotated encrypted SNMPv3 packet | Done |

**Failure drill PEND-001 (injected: WAN rule F16 disabled).** Record: [docs/pending-incidents.md](docs/pending-incidents.md)

### L2 Identity and directory

| File | Shows | Status |
| --- | --- | --- |
| P06 files | OU tree, GPO settings, `gpresult`, group-nesting diagram, drill chain | build in progress (Phase 6) |

### L3 to L9

Evidence rows for these layers are added when each phase starts, so that every listed file is real. Planned areas: endpoints and CMDB (Phase 7), ITSM and ticket corpus (Phases 8, 17), monitoring and alert-to-ticket (Phases 9, 10), backup and restore tests (Phase 11), SIEM detections (Phase 12), access reviews (Phase 13), cloud and Terraform (Phase 14), automation and application support (Phases 15, 16), ServiceNow drill (Phase 17b).

## Known limitations and future work

Planned future work, outside the core scope:

- Routing practice (OSPF) in Packet Tracer or GNS3 for network roles.
- A TrueNAS storage VM.
- SLO and error-budget tracking for the GLPI service.
- Ansible for configuration management.
- Migration to a dedicated Proxmox host.
- A true 802.1Q trunk exercise.
- An offsite backup copy if storage becomes available.

## 13. License and about me

Released under the MIT License (see [LICENSE](LICENSE)).

**About me:** 👋 I'm Azeez, Network engineer with hands-on IT operations experience. Targeting systems administration, application support, NOC and SOC roles. Contact: [LinkedIn](https://www.linkedin.com/in/azeez-akinlade-b595a7218/).

I treat this repository as a record of how I work: design first, break things deliberately, fix them through a process, and show the evidence.
