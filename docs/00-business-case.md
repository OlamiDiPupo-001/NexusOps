\# Business case and success criteria: Nexus Corp



\## Company profile



\- About 40 staff in one small office plus about 5 remote workers.

\- Departments: Operations, Finance, Sales, IT.

\- One business-critical application: an IT ticketing and asset system (GLPI).

\- Office hours are 8x5. Critical services (identity, network, ticketing) need 24x7 attention for P1 and P2 incidents.

\- IT is a team of three tiers (Tier 1 service desk, Tier 2 systems and network, Tier 3 engineering and vendor), all played by one person.



\## Problem statement



Nexus Corp has grown without consistent IT operations. Users are onboarded ad hoc, access is granted per person instead of per role, failures are found by users rather than by monitoring, backups have never been restore-tested, and incidents are handled informally with no priorities or service levels.



NexusOps proves a small IT team can run this environment reliably: secure remote access, role-based identity, monitored services, tested recovery, process-driven support and detectable security events, with measurable service levels.



\## Objectives



\- \*\*Network access:\*\* Enforce default-deny segmentation across internal VLANs and remote and site-to-site WireGuard tunnels, including a Terraform-provisioned GCP node, with verified packet and firewall logging.

\- \*\*Identity:\*\* Centralize authentication, role-based access via AGDLP groups, Group Policy and Entra ID MFA, while automating lifecycle checks and access-review drift detection.

\- \*\*ITSM process:\*\* Operate ITIL 4 incident, problem, change, CMDB and knowledge workflows in GLPI with matrix-driven priorities, SLA tracking, escalation tiers and automated ticket creation.

\- \*\*Monitoring and integration:\*\* Collect telemetry via SNMPv3 and agents across on-premises and hybrid cloud hosts, including automated daily health checks, to drive real-time dashboards and deduplicated alert-to-ticket workflows.

\- \*\*Resilience:\*\* Protect critical services and databases on scheduled backup cadences and validate recovery against defined RTO and RPO targets through measured restore tests.

\- \*\*Security operations:\*\* Aggregate host and network logs into Wazuh to detect, tune and investigate MITRE ATT\&CK-mapped activity with documented triage and incident handoffs.



\## Success criteria



| Area | Success criterion (target) | How measured |

|------|----------------------------|--------------|

| Ticket corpus | 20 incidents, 3 problems, 3 changes, 10+ KB articles, 100% linked to a CI | Export and count |

| SLA attainment | At least 85% of incidents meet both TTO and TTR; at least 2 deliberate breaches documented, not hidden | GLPI SLA report |

| Alert-to-ticket | At least 6 incidents auto-created from Zabbix; zero duplicate tickets in recovery drills | Ticket source field, drill logs |

| Recovery | At least 4 documented restore tests (Tier 1 twice, Tier 0 once, Tier 3 rebuild once); measured RTO and RPO recorded against targets, passes and fails alike | Restore-test logs |

| Detection | 3 of 3 simulated ATT\&CK techniques detected by tuned rules, with before and after alert counts | Wazuh alerts, rule records |

| Automation | The daily script covers backup verification, stale-account report and health report; at least 2 tickets created by it | Script output, CI results |

| Documentation | Every runbook ends with an Evidence section; the runbook-evidence lint passes | CI |

| Cost | Cloud spend at most $15 total, with budget alerts at $5 and $10 | GCP billing |

| Schedule | Whole project, planning phases included, complete within 16 weeks | Project board |



\## Scope note



This is a lab. All users, incidents and attacks are synthetic or simulated, and service levels are simulated and lab-scaled.

