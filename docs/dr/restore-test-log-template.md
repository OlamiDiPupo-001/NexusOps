# Restore test log template

```text
RESTORE TEST LOG
Date / tester: ____       System / tier: ____
Backup used: timestamp ____ (age = ACHIEVED RPO ____ vs target ____)
Restore start: ____       Service verified working: ____
MEASURED RTO: ____ vs target ____     Result: PASS / FAIL
Verification evidence: ____
Issues found: ____        Improvements made: ____
```

## Tier targets

| Tier | Scope | RTO | RPO |
|------|-------|-----|-----|
| 0 | DC01, pfSense config | 2 h | 24 h |
| 1 | GLPI app and DB (DB dumps every 4 h) | 4 h | 4 h |
| 2 | Zabbix, Wazuh | 8 h | 24 h |
| 3 | Clients, cloud node | 24 h | rebuild |
