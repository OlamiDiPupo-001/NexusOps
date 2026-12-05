# Roadmap

| Phase | Layer | Start-profile (guest RAM) | Core scope (required) |
|---|---|---|---|
| 5 Network & Secure Access | L1 | FW01 + 1 client, 3-5 GB | VLAN zones, default-deny rules, WireGuard, SNMPv3, VPN drill |
| 6 Identity & Directory | L2 | FW01, DC01, CL-WIN01, 8 GB | DC01, DNS, DHCP relay, OUs, 3 GPOs, AGDLP groups, drill |
| 7 Endpoints & CMDB seed | L3 | FW01, DC01, CL-WIN01, CL-LX01, 9.5 GB | Windows client join, CMDB import file, desktop-support incident |
| 8 GLPI ITSM core | L4 | FW01, DC01, GLPI01, CL-LX01, 7.5 GB | GLPI install, priority matrix, SLAs, tiers, CMDB import, retro tickets, 8 KB articles |
| 9 Monitoring | L5 | FW01, DC01, GLPI01, ZBX01, 8.5 GB | Zabbix, SNMP polling, severity-tiered triggers, Network/VPN dashboard |
| 10 Alert-to-ticket automation | L5 | Same as Phase 9 | Webhook, deduplication, GLPI-down behaviour, 3 drills |
| 11 Backup & DR | L6 | FW01, DC01, GLPI01 + restore target, 8 GB | RTO/RPO tiers, scheduled jobs, first restore test, backup-failure ticket |
| 12 Security operations | L7 | FW01, WAZ01, then one of CL-WIN01/DC01, 8-9 GB | Wazuh, 3 simulations, 3 tuned rules, each with before/after counts |
| 13 IAM access review | L2 | FW01, DC01, ZBX01, 6.5 GB | Access-review script, JML script, entra-free-limits.md, leaver drill |
| 14 Hybrid cloud & IaC | L8 | FW01, ZBX01, WAZ01, 7.5 GB | Budget alerts first, Terraform node, tunnel, rebuild timing |
| 15 Unified automation script | L9 | FW01, DC01, GLPI01, ZBX01, 8.5 GB | Backup verification, health report, ticket creation, tests, CI |
| 16 App & production support | L9 | FW01, DC01, GLPI01, CL-LX01, 7.5 GB | Service map, SQL queries (10 minimum), 3 log investigations, API guide, onboarding, upgrade drill |
| 17 Corpus completion, RCAs, 2nd restore test | All | As needed, ≤9.5 GB | Corpus completion, 3 RCAs, 2nd restore test, strict evidence lint |
| 17b ServiceNow drill (gated, see Phase 17b rules) | L4 | ZBX01 + browser | Optional: only after the core-evidence gate passes |
