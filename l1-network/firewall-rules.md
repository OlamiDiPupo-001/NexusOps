# L1 Firewall Rules: FW01 (pfSense CE)

> **Lab-generated.** All rules were built and tested on a virtualized lab. Rules are
> evaluated top to bottom on the interface where traffic enters; first match wins;
> unmatched traffic is denied. The firewall is stateful, so only the initiating
> packet needs a rule.
>
> **pfSense version:** `pfSense CE 2.9.2`
> **Config backup:** kept outside the repo (contains secrets).

## 1. Interfaces

| pfSense name | Label  | Network        | Address        |
|--------------|--------|----------------|----------------|
| WAN          | WAN    | VirtualBox NAT | DHCP           |
| LAN          | ADMIN  | 192.168.56.0/24| 192.168.56.2   |
| OPT1         | MGMT   | 10.20.10.0/24  | 10.20.10.1     |
| OPT2         | SERVERS| 10.20.20.0/24  | 10.20.20.1     |
| OPT3         | CLIENTS| 10.20.30.0/24  | 10.20.30.1     |
| OPT4         | DMZ    | 10.20.40.0/24  | 10.20.40.1     |
| WireGuard    | WG     | 10.20.50.0/24  | 10.20.50.1     |

## 2. Aliases

| Alias               | Type    | Content                                  |
|---------------------|---------|------------------------------------------|
| RFC1918             | Network | 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16|
| H_RW_WORKER         | Host    | 10.20.50.2                               |
| H_GLPI01            | Host    | 10.20.40.10                              |
| H_ZBX01             | Host    | 10.20.10.10                              |
| NETS_ADMIN_TARGETS  | Network | 10.20.10.0/24, 10.20.20.0/24, 10.20.40.0/24 |
| P_WEB               | Port    | 80, 443                                  |
| P_ADMIN             | Port    | 22, 443, 3389, 5985:5986                 |

## 3. Rules

`PENDING` means no evidence file exists yet; do not mark a rule as proven without one.

### 3.1 ADMIN (LAN)

| Order | ID | Action | Proto | Source | Destination | Port | Log | Purpose | Test | Evidence |
|-------|----|--------|-------|--------|-------------|------|-----|---------|------|----------|
| auto | Anti-lockout | Pass | TCP | any | ADMIN address | 443, 22 | no | Protects admin access | Day 1 login | PENDING: [evidence/l1-network/P05-03-rules-ADMIN.png](../evidence/l1-network/P05-03-rules-ADMIN.png) (to be taken) |
| 1 | ADM1 | Pass | TCP | 192.168.56.1 | ADMIN address | 22, 443 | no | Admin from host only | Browser login from host | same screenshot |
| 2 | F99 | Block | any | any | any | any | yes | Default deny (ADMIN) | n/a | same screenshot |

### 3.2 WAN

| Order | ID | Action | Proto | Source | Destination | Port | Log | Purpose | Test | Evidence |
|-------|----|--------|-------|--------|-------------|------|-----|---------|------|----------|
| 1 | F16 | Pass | UDP | any | WAN address | 51820 | no | WireGuard road-warrior | Handshake [evidence/l1-network/P05-06-wg-status.png](../evidence/l1-network/P05-06-wg-status.png) | [evidence/l1-network/P05-03-rules-WAN.png](../evidence/l1-network/P05-03-rules-WAN.png) |

### 3.3 Zone interfaces (MGMT, SERVERS, CLIENTS, DMZ; Z = zone)

| Order | ID | Action | Proto | Source | Destination | Port | Log | Purpose | Test | Evidence |
|-------|----|--------|-------|--------|-------------|------|-----|---------|------|----------|
| 1 | F18 | Pass | ICMP echo req | Z net | Z address | n/a | no | Ping firewall (diagnostics) | D3-1 | [evidence/l1-network/P05-04-test-result.log](../evidence/l1-network/P05-04-test-result.log) |
| 2 | F14 | Pass | UDP | Z net | Z address | 123 | no | NTP from firewall | D3-4 | [evidence/l1-network/P05-04-test-result.log](../evidence/l1-network/P05-04-test-result.log) |
| 3 | T1 | Pass | TCP/UDP | Z net | Z address | 53 | no | TEMPORARY DNS until Phase 6 | D3-2 | [evidence/l1-network/P05-04-test-result.log](../evidence/l1-network/P05-04-test-result.log) |
| 4 | F9 | Pass | TCP | Z net | NOT RFC1918 | P_WEB | no | Web egress | D3-3 | [evidence/l1-network/P05-04-test-result.log](../evidence/l1-network/P05-04-test-result.log) |
| 5 | F99 | Block | any | any | any | any | yes | Default deny (Z) | D3-5, D3-6, D3-7 | [evidence/l1-network/P05-04-test-result.log](../evidence/l1-network/P05-04-test-result.log) |

Rule-table screenshots per zone:

| Zone | Rules screenshot | Tests run from this zone |
|------|------------------|--------------------------|
| MGMT | [evidence/l1-network/P05-03-rules-MGMT.png](../evidence/l1-network/P05-03-rules-MGMT.png) | SNMP tests (D5-1, D5-3c) |
| SERVERS | [evidence/l1-network/P05-03-rules-SERVERS.png](../evidence/l1-network/P05-03-rules-SERVERS.png) | None in Phase 5 |
| CLIENTS | [evidence/l1-network/P05-03-rules-CLIENTS.png](../evidence/l1-network/P05-03-rules-CLIENTS.png)  | D3-1 to D3-7 ([evidence/l1-network/P05-04-test-result.log](../evidence/l1-network/P05-04-test-result.log)) |
| DMZ | [evidence/l1-network/P05-03-rules-DMZ.png](../evidence/l1-network/P05-03-rules-DMZ.png) | Listener tests ([evidence/l1-network/P05-07-f10-f15-tests-443-22-8080.png](../evidence/l1-network/P05-07-f10-f15-tests-443-22-8080.png)) |

MGMT only, inserted before F99:

| Order | ID | Action | Proto | Source | Destination | Port | Log | Purpose | Test | Evidence |
|-------|----|--------|-------|--------|-------------|------|-----|---------|------|----------|
| 5 | F4 | Pass | UDP | H_ZBX01 | MGMT address | 161 | no | SNMPv3 polling | D5-1, D5-3c | [evidence/l1-network/P05-03-rules-MGMT.png](../evidence/l1-network/P05-03-rules-MGMT.png) (rule); [evidence/l1-network/P05-09-snmpwalk-and-negatives.png](../evidence/l1-network/P05-09-snmpwalk-and-negatives.png) (walk and negative tests) |

### 3.4 WireGuard (group tab)

| Order | ID | Action | Proto | Source | Destination | Port | Log | Purpose | Test | Evidence |
|-------|----|--------|-------|--------|-------------|------|-----|---------|------|----------|
| 1 | F10 | Pass | TCP | H_RW_WORKER | H_GLPI01 | 443 | no | Remote ticketing | D4-F10 | [evidence/l1-network/P05-03-rules-WireGuard.png](../evidence/l1-network/P05-03-rules-WireGuard.png) (rule); [evidence/l1-network/P05-07-f10-f15-tests-443-22-8080.png](../evidence/l1-network/P05-07-f10-f15-tests-443-22-8080.png) (test) |
| 2 | F15 | Pass | TCP | H_RW_WORKER | NETS_ADMIN_TARGETS | P_ADMIN | no | Remote admin | D4-F15 | [evidence/l1-network/P05-07-f10-f15-tests-443-22-8080.png](../evidence/l1-network/P05-07-f10-f15-tests-443-22-8080.png) (confirm the port 22 result is in it) |
| 3 | F18b | Pass | ICMP echo req | H_RW_WORKER | NETS_ADMIN_TARGETS | n/a | no | Ping lab | D4-ping | [evidence/l1-network/pend-ping-log.txt](../evidence/l1-network/pend-ping-log.txt) (only if it contains a ping to 10.20.10.1); otherwise PENDING |
| 4 | F99 | Block | any | any | any | any | yes | Default deny (WG) | D4-8080 | [evidence/l1-network/P05-07-f10-f15-tests-443-22-8080.png](../evidence/l1-network/P05-07-f10-f15-tests-443-22-8080.png) |

## 4. Tests

| Test | From | Command | Expected | Rule proven |
|------|------|---------|----------|-------------|
| D3-1 | CL-LX01 | `ping -c 2 10.20.30.1` | Replies | F18 |
| D3-2 | CL-LX01 | `dig @10.20.30.1 ubuntu.com` | Answer | T1 |
| D3-3 | CL-LX01 | `curl -sI https://ubuntu.com \| head -1` | HTTP status | F9 + NAT |
| D3-4 | CL-LX01 | `timedatectl timesync-status` | Server = firewall | F14 |
| D3-5 | CL-LX01 | `ping -c 2 -W 2 192.168.56.1` | Fails | F99 |
| D3-6 | CL-LX01 | `curl -m 5 http://example.com:8080` | Timeout | F99 |
| D3-7 | CL-LX01 | `curl -m 5 http://10.20.40.10` | Timeout | F99 |
| D4-F10 | Windows | `Test-NetConnection 10.20.40.10 -Port 443` | Succeeds | F10 |
| D4-F15 | Windows | `Test-NetConnection 10.20.40.10 -Port 22` | Succeeds | F15 |
| D4-8080 | Windows | `Test-NetConnection 10.20.40.10 -Port 8080` | Fails despite listener | F99 (WG) |
| D5-1 | CL-LX01 (10.20.10.10) | `snmpwalk 10.20.10.1 1.3.6.1.2.1.1` | Answer | F4 |
| D5-3c | CL-LX01 (10.20.10.77) | same walk | Timeout | F4 (source restricted) |

## 5. Failure drill

| Record | Injected fault | Rule involved | Measured downtime | Evidence |
|--------|----------------|---------------|-------------------|----------|
| PEND-001 | F16 disabled on WAN | F16 | 34 min 25 s | chain below |

Evidence chain (five-step standard):

| Step | Stage | File |
|------|-------|------|
| 1 | Symptom | [evidence/l1-network/PEND-001-01-symptom.png](../evidence/l1-network/PEND-001-01-symptom.png) |
| 2 | Diagnosis (client side, firewall log, WAN capture) | [evidence/l1-network/PEND-001-02a-diagnosis.png](../evidence/l1-network/PEND-001-02a-diagnosis.png), [evidence/l1-network/PEND-001-02b-diagnosis.png](../evidence/l1-network/PEND-001-02b-diagnosis.png), [evidence/l1-network/PEND-001-02c-diagnosis.png](../evidence/l1-network/PEND-001-02c-diagnosis.png) |
| 3 | Fix and verification | [evidence/l1-network/PEND-001-04-fix-verify.png](../evidence/l1-network/PEND-001-04-fix-verify.png) |
| 4 | Resolution timestamps | [evidence/l1-network/pend-ping-log.txt](../evidence/l1-network/pend-ping-log.txt) |

## 6. Not built / known limitations

- No VLAN tagging (zones are separate virtual networks).
- IPv6 disabled by design.
- No AD, GLPI or Wazuh rules yet (added in Phases 6, 8 and 12).
- T1 (temporary DNS) is removed or replaced in Phase 6.
- Second VPN profile: `<not yet built>`.
- `ADMIN` adapter is a break-glass exception, not production design.
