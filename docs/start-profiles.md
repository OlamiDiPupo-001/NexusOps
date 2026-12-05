# Start-profiles (16 GB host)

Budget: host OS and browser about 4-5 GB, VMs about 11-12 GB. Never power on the whole lab.

## Lean VM sizing

| VM | RAM | Notes |
|----|-----|-------|
| pfSense | 1 GB | |
| DC01 | 3 GB | |
| CLIENT-WIN | 4 GB | only when needed |
| CLIENT-LX | 1.5-2 GB | Ubuntu Server or light desktop |
| GLPI | 2 GB | |
| Zabbix + Grafana | 2.5 GB | |
| Wazuh | 4 GB | tightest phase is 12 |

Use 1-2 vCPUs per VM, keep 20% of the SSD free, disable audio, USB and 3D.

## Per-phase profile

| Phase | VMs on | Approx. RAM |
|-------|--------|-------------|
| 4.5 | one Ubuntu Server | 2 GB |
| 5 | pfSense + one client | 3-4 GB |
| 6 | pfSense, DC01, CLIENT-WIN | 8 GB |
| 7 | pfSense, DC01, CLIENT-WIN, CLIENT-LX | 10 GB |
| 8 | pfSense, DC01, GLPI, one client | 10 GB |
| 9-10 | pfSense, DC01, GLPI, Zabbix + Grafana, CLIENT-LX | 11 GB |
| 11 | pfSense, DC01, GLPI + restore target | 7-8 GB |
| 12 | pfSense, Wazuh, CLIENT-WIN (DC01 only for domain events) | 11-12 GB |
| 13 | pfSense, DC01, Zabbix, Wazuh | 10-11 GB |
| 14 | pfSense, DC01, Zabbix, Wazuh (cloud node uses remote RAM) | 10-11 GB |
| 15 | pfSense, DC01, GLPI, Zabbix | 9-10 GB |
| 16 | pfSense, DC01, GLPI, one client | 10 GB |

## Snapshot rule

See ADR-001 in `decisions.md`.
