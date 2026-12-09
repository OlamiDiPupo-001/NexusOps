# Runbook: SNMPv3 on FW01 (Net-SNMP)

| Field | Value |
|-------|-------|
| Layer | L1 Network & Secure Access (feeds L5 monitoring in Phase 9) |
| Owner | Tier 2 (systems/network) |
| pfSense version | pfSense CE 2.9.2 |
| Net-SNMP version | 5.9.4 |
| Last verified | 2026-11-19 |
| Related | [`l1-network/firewall-rules.md`](../../l1-network/firewall-rules.md) (rule F4) |

> **Lab-generated.** SNMPv3 passphrases are stored only in
> `C:\NexusLab\secrets\snmpv3.txt` and `~/.snmp/snmp.conf` (mode 600). They never
> appear in the repo, screenshots or shell history.

## 1. Purpose

Let a monitoring host read FW01's health (system group now; interfaces, CPU and
throughput in Phase 9) with authentication and encryption, so no shared cleartext
password crosses the network.

## 2. Background

| Version | Identity | Auth | Encryption |
|---|---|---|---|
| v1 / v2c | Community string (shared password) | None | None (cleartext) |
| v3 authPriv | Named user | Yes (SHA) | Yes (AES) |

Why the Net-SNMP package: pfSense's built-in SNMP daemon supports only v1/v2c. It
stays **disabled** to avoid a port 161 conflict (confirmed disabled in this build).

## 3. Prerequisites

- FW01 built; rule F4 on MGMT: Pass UDP from `H_ZBX01` (`10.20.10.10`) to the MGMT
  address, port 161.
- CL-LX01 has `snmp` and `tcpdump` installed.
- Start-profile: FW01 + CL-LX01. Snapshot `FW01_P05_02_known-good` taken first.

CL-LX01 temporarily stands in for the future Zabbix server (`10.20.10.10`).

## 4. Procedure

### 4.1 Install and configure on pfSense

1. System > Package Manager > install **Net-SNMP**.
2. Confirm the built-in SNMP service is **disabled**.
3. In the Net-SNMP settings: enable, port `161`, bind to MGMT if an option exists.
4. Create SNMPv3 user `nxsnmp`: authentication SHA, privacy AES, security level
   **authPriv**, two different passphrases of 12+ characters.
5. Store both passphrases in `C:\NexusLab\secrets\snmpv3.txt`.
6. Leave **no v1/v2c community** configured.

### 4.2 Configure the client (CL-LX01)

1. Move CL-LX01 to MGMT (`nx-mgmt`): static `10.20.10.10/24`, gateway `10.20.10.1`.
2. Create `~/.snmp/snmp.conf` with mode 600 so passphrases stay out of shell history:

```bash
mkdir -p ~/.snmp
install -m 600 /dev/null ~/.snmp/snmp.conf
nano ~/.snmp/snmp.conf
```

```text
defVersion 3
defSecurityLevel authPriv
defSecurityName nxsnmp
defAuthType SHA
defPrivType AES
defAuthPassphrase <auth-passphrase>
defPrivPassphrase <priv-passphrase>
```

## 5. Verification

| Test | Action | Expected | Proves |
|---|---|---|---|
| D5-1 | `snmpwalk 10.20.10.1 1.3.6.1.2.1.1` | System group returned | SNMPv3 works; F4 allows the source |
| D5-3a | Run the walk with a wrong passphrase | Authentication failure | Auth is enforced |
| D5-3b | `snmpwalk -v2c -c public 10.20.10.1` | No answer | v1/v2c disabled |
| D5-3c | Change CL-LX01 to `10.20.10.77`, repeat the walk | Times out | F4 restricts the source to `.10` |

After D5-3c, set CL-LX01 back to `10.20.10.10`.

**Packet analysis:** Diagnostics > Packet Capture on MGMT, port 161, run a walk,
download the capture, open it in Wireshark. Expect SNMPv3 headers with an encrypted
payload (scoped PDU not readable). Sanitize before committing.

## 6. Rollback

| Situation | Action |
|---|---|
| SNMP breaks the firewall or port conflicts | Stop the Net-SNMP service; confirm built-in SNMP is disabled; restore `FW01_P05_02_known-good` if needed |
| Passphrase leaked | Change both passphrases in pfSense and `snmp.conf`; update `snmpv3.txt`; remove any exposed copy from history |
| Remove SNMP | Disable the service and rule F4; uninstall the package |

## 7. Troubleshooting

| Symptom | Likely cause | Check |
|---|---|---|
| Timeout | F4 missing, wrong source IP, service not bound to MGMT, wrong address | Firewall log on MGMT; client IP; bind setting |
| Authentication failure | Wrong passphrase, user name, or auth/priv algorithm mismatch | `snmp.conf` against the pfSense user |
| "Unknown user name" | User not created or wrong name | pfSense Net-SNMP user list |
| Port conflict | Built-in SNMP also enabled | Services > SNMP |
| Walk works from the wrong IP | Rule F4 too broad | Rule source is `H_ZBX01` only |
| Passphrase visible in history | Passed on the command line | Use `~/.snmp/snmp.conf` |

## Evidence

- Related record: PEND-001 (VPN failure drill). SNMPv3 setup itself had no incident; the negative tests below are the verification.

> PEND records are scratch-log entries made before GLPI existed. They become INC records in Phase 8.

| What | File |
|---|---|
| F4 rule on MGMT | [`evidence/l1-network/P05-03-rules-MGMT.png`](../../evidence/l1-network/P05-03-rules-MGMT.png) |
| SNMPv3 user and security level | [`evidence/l1-network/P05-08-snmpv3-settings.png`](../../evidence/l1-network/P05-08-snmpv3-settings.png) |
| Successful walk and negative tests (D5-1, D5-3a/b/c) | [`evidence/l1-network/P05-09-snmpwalk-and-negatives.png`](../../evidence/l1-network/P05-09-snmpwalk-and-negatives.png) |
| Wireshark capture, encrypted payload | [`evidence/l1-network/P05-C4-snmpv3-capture.png`](../../evidence/l1-network/P05-C4-snmpv3-capture.png) |
| Challenges | [`docs/challenges-and-solutions.md`](../challenges-and-solutions.md) |
| Record | none: no fault occurred in this runbook |
