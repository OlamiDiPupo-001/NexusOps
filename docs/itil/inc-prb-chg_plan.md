# Incident, problem and change plan

## Incident plan

| Phase end | New incidents | Source of each new incident |
|---|---|---|
| 8 | 5 | Up to 3 retro-entered from the scratch log (VPN drill, GPO/lockout, client domain/drive); 2 deliberate SLA-breach tickets |
| 9 | 1 | Interface-down drill (manual ticket; the webhook doesn't exist yet) |
| 10 | 4 | Four Zabbix-webhook tickets (agent unreachable, disk full on GLPI01, service stopped incl. DNS on DC01, VPN tunnel down) |
| 11 | 2 | Backup job failure (manual, seeds PRB-2); DNS forwarder broken (injected recurrence, labelled, feeds PRB-1) |
| 12 | 4 | Four Wazuh security incidents (T1110.001, T1136.001, T1070.001, plus one false-positive/tuning case) |
| 13 | 1 | Leaver still holds privileged access (found by the access review) |
| 14 | 2 | Two Zabbix-webhook tickets (tunnel down, node unreachable) |
| 15 | 1 | Daily script finds a stale backup and opens a ticket |
| 16 | 2 | Bad database credentials (HTTP 500); stopped GLPI cron, ticketed by the daily script |
| 17 | 1 | Repeat break/fix drill with an injected PHP memory-limit recurrence, labelled injected (feeds PRB-3) |

## Problems and changes

| Record | Opened | Incidents it links | Change record | Change type | Notes |
|---|---|---|---|---|---|
| PRB-1 DNS/DHCP degradation | End of Phase 11 | The DNS-service-stopped incident (P10), the DNS forwarder incident (P11), plus a real DNS/DHCP scratch incident from Phase 6 if one occurred | CHG-1 (add DNS monitoring check, fix forwarder config), done at the start of Phase 12 | Normal | Injected recurrences are labelled injected |
| PRB-2 Recurring backup failures | Phase 15 | Backup failure (P11), stale backup (P15), plus one more | CHG-2 (reconfigure backup job and retention) | Standard | Standard = pre-approved, low-risk, repeatable |
| PRB-3 GLPI slowness and 500 errors | Phase 16 | Disk-full (P10), bad DB credentials (P16), PHP memory-limit recurrence (P17, injected) | CHG-3 (GLPI upgrade and PHP/MariaDB tuning) | Normal | Needs back-out plan and tested rollback |
