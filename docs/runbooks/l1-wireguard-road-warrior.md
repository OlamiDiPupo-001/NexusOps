# Runbook: WireGuard road-warrior VPN

| Field | Value |
|-------|-------|
| Layer | L1 Network & Secure Access |
| Owner | Tier 2 (systems/network) |
| pfSense version | pfSense CE 2.9.2 |
| WireGuard package | Available and installed on pfSense CE 2.9.2 |
| Last verified | 2026-11-19 |
| Related | ADR-005, [`l1-network/firewall-rules.md`](../../l1-network/firewall-rules.md), PEND-001 |

> **Lab-generated.** The "remote worker" is the Windows host. No real keys or public
> IPs are stored in the repo.

## 1. Purpose

Give one simulated remote worker (`10.20.50.2`) encrypted access to the lab:
ticketing on `H_GLPI01` (443), admin ports on the lab networks, and ping, nothing else.

**Remote-access vs site-to-site:** this connects one person to the office. Joining two
networks is the Phase 14 site-to-site tunnel.

## 2. Prerequisites

- FW01 built ([`l1-fw01-build.md`](../../l1-network/l1-fw01-build.md)), rule F16 present on WAN.
- WireGuard for Windows installed from wireguard.com, download verified.
- Start-profile: FW01 + CL-LX01 (~2.5 GB).
- Snapshot `FW01_P05_02_known-good` exists before changes.

## 3. Design reference

| Item | Value |
|---|---|
| Tunnel network | `10.20.50.0/24` |
| pfSense tunnel address | `10.20.50.1/24`, UDP 51820 |
| Worker address | `10.20.50.2/32` |
| Worker AllowedIPs | `10.20.0.0/16` (split tunnel; never `0.0.0.0/0`) |
| Keepalive | 25 s |

**AllowedIPs** is both the list of source addresses a peer may send from and the
routing table. A packet from any other source address is silently dropped.

Why split tunnel: home internet stays untouched; only lab traffic enters the tunnel.

## 4. Procedure

### 4.1 Make UDP 51820 reachable

1. Check FW01's WAN address on the dashboard (usually `10.0.2.15`).
1. VirtualBox > FW01 > Network > Adapter 1 > Advanced > Port Forwarding: name
   `wg-rw`, protocol UDP, host IP `127.0.0.1`, host port `51820`, guest IP = FW01's
   WAN address, guest port `51820`.
1. Power-cycle FW01 so it applies.

### 4.2 pfSense side

1. System > Package Manager > Available Packages > WireGuard > Install.
1. VPN > WireGuard > Tunnels > Add: enable, port `51820`, generate keys, address
   `10.20.50.1/24`. Enable WireGuard under Settings.
1. Copy the tunnel's **public** key.

### 4.3 Windows side

1. WireGuard for Windows > Add empty tunnel (generates the key pair on the PC).
   Copy only the **public** key. The private key never leaves the PC or enters the repo.
1. pfSense: VPN > WireGuard > Peers > Add: tunnel, description `rw-worker`, the
   Windows public key, Allowed IPs `10.20.50.2/32`.
1. Windows tunnel config (placeholders; fill locally):

```ini
[Interface]
PrivateKey = <generated on the client>
Address = 10.20.50.2/32

[Peer]
PublicKey = <pfSense tunnel public key>
Endpoint = 127.0.0.1:51820
AllowedIPs = 10.20.0.0/16
PersistentKeepalive = 25
```

1. Activate the tunnel.

### 4.4 Firewall rules (Firewall > Rules > WireGuard tab)

| # | ID | Action | Proto | Source | Destination | Port | Log |
|---|----|--------|-------|--------|-------------|------|-----|
| 1 | F10 | Pass | TCP | H_RW_WORKER | H_GLPI01 | 443 | no |
| 2 | F15 | Pass | TCP | H_RW_WORKER | NETS_ADMIN_TARGETS | P_ADMIN | no |
| 3 | F18b | Pass | ICMP echo request | H_RW_WORKER | NETS_ADMIN_TARGETS | n/a | no |
| 4 | F99 | Block | any | any | any | any | yes |

Press Apply Changes.

## 5. Verification

1. VPN > WireGuard > Status shows a recent handshake.
1. From PowerShell: `ping 10.20.10.1` and `Test-NetConnection 10.20.10.1 -Port 443`.
1. Browse to `https://10.20.10.1`: pfSense is administrable through the tunnel
   (resolves ADR-005).
1. **Listener test (F10 / F15 / F99):** power off CL-LX01, move it to DMZ (`nx-dmz`),
   static `10.20.40.10`, gateway `10.20.40.1`. Start two plain-HTTP listeners (used
   only to open ports):

```bash
sudo python3 -m http.server 443
python3 -m http.server 8080
```

From Windows:

| Test | Command | Expected | Proves |
|---|---|---|---|
| D4-F10 | `Test-NetConnection 10.20.40.10 -Port 443` | Succeeds | F10 |
| D4-F15 | `Test-NetConnection 10.20.40.10 -Port 22` | Succeeds | F15 |
| D4-8080 | `Test-NetConnection 10.20.40.10 -Port 8080` | **Fails** though a listener exists | F99: the firewall, not the host, blocked it |

1. Record the outcome in [`docs/decisions.md`](../decisions.md) (ADR-005): VPN admin path worked or
   not; ADMIN adapter kept as a documented break-glass exception.
1. Snapshot `FW01_P05_02_known-good` (delete the older one first).

## 6. Failure drill: blocked UDP port (PEND-001, injected)

This fault was **injected, not real**.

| Step | Action |
|---|---|
| Baseline | Start from a working tunnel with a fresh handshake |
| Log | Add the PEND entry to [`docs/pending-incidents.md`](../pending-incidents.md) with the real UTC time: "Remote worker cannot reach lab over VPN", CI-001 / SVC-NET. Classify with the Impact x Urgency matrix (single user, no workaround: Impact Low, Urgency High = P3) |
| Inject | Disable rule F16 on WAN, Apply Changes |
| Diagnose | 1) Client shows no new handshake. 2) Wireshark on the Npcap loopback adapter, filter `udp port 51820`: repeated initiation packets, no reply. 3) Status > System Logs > Firewall: WAN block. 4) Diagnostics > Packet Capture on WAN: packets arrive. **Conclusion:** the firewall drops them before WireGuard sees them |
| Fix | Re-enable F16, Apply Changes |
| Verify | Fresh handshake; `ping 10.20.10.1` replies. Compute downtime from the real UTC timestamps |

Optional second variant: set the peer's Allowed IPs to `10.20.50.3/32`. The handshake
succeeds but traffic dies; watch the transfer counters.

## 7. Rollback

| Situation | Action |
|---|---|
| Tunnel or rule change broke access | Restore `FW01_P05_02_known-good`, or `config.xml` from `C:\NexusLab\backups\` |
| Remove the VPN | Disable the tunnel in pfSense and Windows; delete the peer; disable F16 and remove the `wg-rw` port forward |
| Key suspected exposed | Generate new keys on Windows, update the peer public key in pfSense, deactivate the old config |

## 8. Troubleshooting

| Symptom | Likely cause | Check |
|---|---|---|
| No handshake | F16 disabled or missing; port forward missing; WireGuard not enabled; wrong endpoint | WAN firewall log; VBox port forward; tunnel enabled |
| Handshake but no traffic | Peer Allowed IPs wrong; missing rule on the WireGuard tab; client AllowedIPs wrong | Transfer counters; rules tab; client config |
| Can reach `10.20.10.1` but not the DMZ host | Destination not in alias, or rule order | F10/F15 rules; alias contents |
| Everything routes via the lab | AllowedIPs set to `0.0.0.0/0` | Client config |
| Port 8080 works unexpectedly | A pass-any rule above F99 | Rule order on the WireGuard tab |

## Evidence

Paths from the repo root.

| What | File |
|---|---|
| WAN rule F16 | [`evidence/l1-network/P05-03-rules-WAN.png`](../../evidence/l1-network/P05-03-rules-WAN.png) |
| WireGuard rules | [`evidence/l1-network/P05-03-rules-WireGuard.png`](../../evidence/l1-network/P05-03-rules-WireGuard.png) |
| Handshake status | [`evidence/l1-network/P05-06-wg-status.png`](../../evidence/l1-network/P05-06-wg-status.png) |
| F10 / F15 / 8080 tests | [`evidence/l1-network/P05-07-f10-f15-tests-443-22-8080.png`](../../evidence/l1-network/P05-07-f10-f15-tests-443-22-8080.png) |
| Ping log (downtime source) | [`evidence/l1-network/pend-ping-log.txt`](../../evidence/l1-network/pend-ping-log.txt) |
| Drill 01 symptom | [`evidence/l1-network/PEND-001-01-symptom.png`](../../evidence/l1-network/PEND-001-01-symptom.png) |
| Drill 02a diagnosis | [`evidence/l1-network/PEND-001-02a-diagnosis.png`](../../evidence/l1-network/PEND-001-02a-diagnosis.png) |
| Drill 02b diagnosis | [`evidence/l1-network/PEND-001-02b-diagnosis.png`](../../evidence/l1-network/PEND-001-02b-diagnosis.png) |
| Drill 02c diagnosis | [`evidence/l1-network/PEND-001-02c-diagnosis.png`](../../evidence/l1-network/PEND-001-02c-diagnosis.png) |
| Drill 03 fix and verify | [`evidence/l1-network/PEND-001-04-fix-verify.png`](../../evidence/l1-network/PEND-001-04-fix-verify.png) |
| Measured downtime | `34 min 25 s` |
| ADR-005 outcome | [`docs/decisions.md`](../decisions.md) |
| Record | PEND-001 in [`docs/pending-incidents.md`](../pending-incidents.md); becomes `INC-<1>` in Phase 8 |
