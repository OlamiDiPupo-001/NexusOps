# L1: Network & Secure Access

> **Lab-generated.** Everything here was built on a virtualized lab (VirtualBox) for the
> fictional company Nexus Corp. There is no physical hardware, no real users and no real
> traffic. The failure drill was **injected**, not a real outage.

| Field | Value |
|-------|-------|
| Layer | L1 Network & Secure Access |
| Build phase | Phase 5 |
| Firewall | pfSense CE 2.9.2 (FW01) |
| SNMP agent | Net-SNMP 5.9.4 |
| WireGuard | pfSense package, version CE up to 2.9.2 |
| Owner tier | Tier 2 (systems/network) |

## Purpose

Build the network core that every other layer depends on: one stateful firewall with four
isolated zones, default-deny policy, NAT, NTP and DNS forwarding, a remote-access VPN for a
simulated remote worker, and authenticated, encrypted SNMPv3 telemetry for monitoring
(consumed in Phase 9).

## Architecture

- Architecture diagram: [docs/architecture/architecture.png](../docs/architecture/architecture.png)
- IP plan and adapter map: [docs/architecture/ip-plan.md](../docs/architecture/ip-plan.md)
- Design decisions: [docs/decisions.md](../docs/decisions.md)

### Interfaces

| VBox adapter | Attachment | Network name | pfSense NIC | Name | Label | Address |
|---|---|---|---|---|---|---|
| 1 | NAT | n/a | em0 | WAN | WAN | DHCP (VirtualBox) |
| 2 | Host-only | 192.168.56.0/24 | em1 | LAN | ADMIN (break-glass exception) | 192.168.56.2/24 |
| 3 | Internal | nx-mgmt | em2 | OPT1 | MGMT | 10.20.10.1/24 |
| 4 | Internal | nx-servers | em3 | OPT2 | SERVERS | 10.20.20.1/24 |
| 5 | Internal (CLI) | nx-clients | em4 | OPT3 | CLIENTS | 10.20.30.1/24 |
| 6 | Internal (CLI) | nx-dmz | em5 | OPT4 | DMZ | 10.20.40.1/24 |
| n/a | WireGuard tunnel | n/a | n/a | WG | WG | 10.20.50.1/24 |

Zones are separate virtual networks. ADMIN exists so the first
login works without disabling the packet filter.

## Firewall rule tables

Rules are evaluated top to bottom on the interface where traffic enters. The first match
wins, and anything unmatched is denied. The firewall is stateful, so only the initiating
packet needs a rule. The full table with a test and evidence per rule is in
[firewall-rules.md](firewall-rules.md).

## 5. Remote access VPN (WireGuard road-warrior)

| Item | Value |
|---|---|
| Tunnel network | 10.20.50.0/24 (pfSense 10.20.50.1, worker 10.20.50.2/32) |
| Port | UDP 51820 (VirtualBox port forward `wg-rw`; rule F16) |
| Worker AllowedIPs | 10.20.0.0/16 (split tunnel; never 0.0.0.0/0) |
| Keepalive | 25 s |
| Key handling | Private keys stay on the client; nothing is committed |

Runbook: [l1-wireguard-road-warrior.md](../docs/runbooks/l1-wireguard-road-warrior.md)

## SNMPv3 telemetry

| Item | Value |
|---|---|
| Agent | Net-SNMP 5.9.4 (the built-in pfSense SNMP daemon, v1/v2c only, is disabled) |
| User / level | `nxsnmp`, SHA auth, AES privacy, authPriv |
| v1/v2c | No community configured |
| Allowed poller | 10.20.10.10 only (rule F4) |
| Secrets | `C:\NexusLab\secrets\snmpv3.txt` and `~/.snmp/snmp.conf` (mode 600), never in the repo |

Runbook: [l1-snmpv3.md](../docs/runbooks/l1-snmpv3.md)

## Verification summary

| What it proves | Result | Evidence |
|---|---|---|
| F18, T1, F9 + NAT, F14 | PASS | [P05-04-test-result.log](../evidence/l1-network/P05-04-test-result.log) |
| F99 blocks ADMIN, port 8080, inter-zone | FAIL | [P05-04-test-result.log](../evidence/l1-network/P05-04-test-result.log) |
| VPN worker reaches 443 and 22 | PASS | [P05-07-f10-f15-tests-443-22-8080.png](../evidence/l1-network/P05-07-f10-f15-tests-443-22-8080.png) |
| Firewall (not host) blocks 8080 despite a listener | FAIL | [P05-07-f10-f15-tests-443-22-8080.png](../evidence/l1-network/P05-07-f10-f15-tests-443-22-8080.png) |
| SNMPv3 walk works | PASS | [P05-09-snmpwalk-and-negatives.png](../evidence/l1-network/P05-09-snmpwalk-and-negatives.png) |
| Wrong passphrase, v2c, wrong source all fail | FAIL | [P05-09-snmpwalk-and-negatives.png](../evidence/l1-network/P05-09-snmpwalk-and-negatives.png) |

Capture analysis: [DNS exchange and SNMPv3 encrypted payload](../evidence/l1-network/P05-C4-snmpv3-capture.png).

## Failure drill: PEND-001 (injected)

**Scenario:** remote worker cannot reach the lab over VPN. CI-001 / SVC-NET. Priority P3.
**Injected fault:** rule F16 disabled on WAN.
**Root cause:** the firewall dropped UDP 51820 before WireGuard saw it.
**Measured downtime:** 34 min 25 s.

| Step | Stage | Evidence |
|---|---|---|
| 1 | Symptom | [PEND-001-01-symptom.png](../evidence/l1-network/PEND-001-01-symptom.png) |
| 2 | Diagnosis | [PEND-001-02a-diagnosis.png](../evidence/l1-network/PEND-001-02a-diagnosis.png), [PEND-001-02b-diagnosis.png](../evidence/l1-network/PEND-001-02b-diagnosis.png), [PEND-001-02c-diagnosis.png](../evidence/l1-network/PEND-001-02c-diagnosis.png) |
| 3 | Fix and verification | [PEND-001-04-fix-verify.png](../evidence/l1-network/PEND-001-04-fix-verify.png) |
| 4 | Timestamps | [pend-ping-log.txt](../evidence/l1-network/pend-ping-log.txt) |

The scratch-log entry becomes `INC-<1>` in GLPI in Phase 8.

## Concepts glossary

| Term | Meaning |
|---|---|
| Stateful firewall | Remembers connections, so replies are allowed without their own rule |
| Default-deny | Block everything, then allow specific flows |
| Rule order | Top to bottom per interface; first match wins |
| NAT | Rewrites private source addresses to the firewall's address on the way out |
| VLAN (802.1Q) | Frame tag that splits one network into broadcast domains; modelled here by separate virtual networks |
| Remote-access vs site-to-site VPN | One person to the office vs two networks joined (Phase 14) |
| AllowedIPs | A WireGuard peer's permitted source addresses, doubling as its routing table |
| SNMP v2c vs v3 | Cleartext shared community string vs user, authentication and encryption |
| Anti-lockout rule | pfSense's automatic rule protecting admin access on LAN |
| Break-glass | Emergency admin path kept available but rarely used |

## Runbooks

| Runbook | Covers |
|---|---|
| [l1-fw01-build.md](../docs/runbooks/l1-fw01-build.md) | Build, interfaces, aliases, rules, NAT, NTP, tests |
| [l1-wireguard-road-warrior.md](../docs/runbooks/l1-wireguard-road-warrior.md) | VPN setup, tests, failure drill |
| [l1-snmpv3.md](../docs/runbooks/l1-snmpv3.md) | SNMPv3 setup and negative tests |

## Not built / known limitations

- No VLAN tagging, no physical switch, no real routing protocols.
- IPv6 disabled by design.
- No AD, GLPI or Wazuh rules yet (added in Phases 6, 8 and 12).
- T1 (temporary DNS) is removed or replaced in Phase 6.
- Second VPN profile (OpenVPN/IPsec): `<built / not built>`.
- The ADMIN adapter is a lab exception, not production design.
- Single VPN user, no real traffic, no high availability.
- `config.xml` backups are kept outside the repo because they contain secrets.

## Challenges

Problems hit during this layer and how they were solved are logged in
[challenges-and-solutions.md](../docs/challenges-and-solutions.md).
