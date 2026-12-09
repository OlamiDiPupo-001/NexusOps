# Runbook: Build FW01 (pfSense CE firewall)

| Field | Value |
|-------|-------|
| Layer | L1 Network & Secure Access |
| Owner | Tier 2 (systems/network) |
| pfSense version | pfSense CE 2.9.2 |
| Last verified | 2026-11-19 |
| Related | ADR-001, ADR-002, ADR-005, ADR-009, ADR-010; [`l1-network/firewall-rules.md`](../../l1-network/firewall-rules.md) |

> **Lab-generated.** Built on VirtualBox for the fictional company Nexus Corp.
> `config.xml` contains secrets and is never committed.

## 1. Purpose

Build the segmented network core: one firewall with an admin interface, four zones
(MGMT, SERVERS, CLIENTS, DMZ), default-deny policy, NAT, NTP and DNS forwarding.
Every later service (AD, GLPI, Zabbix, Wazuh) depends on it.

## 2. Prerequisites

- VirtualBox installed; Windows 11 host checked for Hyper-V/WSL2/Memory Integrity conflicts.
- pfSense CE ISO from Netgate's official download page, checksum verified.
- Folders `C:\NexusLab\secrets\` and `C:\NexusLab\backups\` exist (outside the repo).
- Start-profile: FW01 (1 GB) only; add CL-LX01 (1.5 GB) for testing.

## 3. Design reference

| VBox adapter | Attachment | Network name | pfSense NIC | Name | Label | Address |
|---|---|---|---|---|---|---|
| 1 | NAT | n/a | em0 | WAN | WAN | DHCP (VirtualBox) |
| 2 | Host-only | 192.168.56.0/24 | em1 | LAN | ADMIN (break-glass) | 192.168.56.2/24 |
| 3 | Internal | nx-mgmt | em2 | OPT1 | MGMT | 10.20.10.1/24 |
| 4 | Internal | nx-servers | em3 | OPT2 | SERVERS | 10.20.20.1/24 |
| 5 | Internal (CLI) | nx-clients | em4 | OPT3 | CLIENTS | 10.20.30.1/24 |
| 6 | Internal (CLI) | nx-dmz | em5 | OPT4 | DMZ | 10.20.40.1/24 |

Why LAN is the host-only adapter: pfSense's anti-lockout rule protects only LAN,
so the first login works without disabling the firewall.

## 4. Procedure

### 4.1 Prepare VirtualBox

1. VirtualBox > Tools > Network: host-only `192.168.56.0/24`, host IP `192.168.56.1`,
   DHCP server **disabled**.
1. Create VM `FW01`: type BSD, FreeBSD (64-bit); 1024 MB RAM; 2 CPUs; 10 GB
   dynamic disk; audio off; USB off.
1. Adapters 1-4 per the design table, all Intel PRO/1000 MT Desktop (82540EM).
1. Record all six MAC addresses (Advanced section).
1. With the VM **powered off**, add adapters 5 and 6 (the GUI shows only four):

```powershell
& "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe" modifyvm FW01 --nic5 intnet --intnet5 nx-clients --nictype5 82540EM --cableconnected5 on
& "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe" modifyvm FW01 --nic6 intnet --intnet6 nx-dmz --nictype6 82540EM --cableconnected6 on
```

**Check:** `VBoxManage showvminfo FW01 | findstr /i "NIC"` lists six NICs with the
right internal network names.

### 4.2 Install pfSense

1. Boot the ISO > Accept > Install > Auto (UFS) > whole disk > reboot.
   UFS, not ZFS: ZFS needs more RAM than the 1 GB allocated.
1. Eject the ISO after the first reboot.
1. Console interface assignment: VLANs now? **n**. WAN `em0`, LAN `em1`,
   Optional 1 `em2`, Optional 2 `em3`, Optional 3 `em4`, Optional 4 `em5`.

**Check:** the MAC addresses on the console match your adapter notes. Do not
assume `em0` is adapter 1.

1. Console option 2 (Set interface IP), interface LAN: `192.168.56.2`, mask `24`,
   no gateway, no IPv6, DHCP server **no**, keep HTTPS.

**Check:** `ping 192.168.56.2` from Windows replies.

### 4.3 First login and wizard

1. Browse to `https://192.168.56.2` (certificate warning expected). Default
   credentials `admin` / `pfsense`.
1. Wizard: hostname `fw01`, domain `corp.nexus.example`, timezone `Etc/UTC`,
   WAN via DHCP, **Block RFC1918 private networks: unchecked**, Block bogon
   networks: **checked** (ADR-010).
1. Set a strong admin password. Store it only in `C:\NexusLab\secrets\`.
1. System > Advanced > Networking: untick **Allow IPv6** (design is IPv4-only).
1. Take snapshot `FW01_P05_01_clean-install`.

**Check:** dashboard shows pfSense CE 2.9.2; WAN has an address.

### 4.4 Interfaces

Interfaces > Assignments: for each interface enable it, set the description and a
static IPv4 from the design table. Save and apply after each.

**Check:** Status > Interfaces shows all six interfaces up.

### 4.5 Aliases (Firewall > Aliases)

| Alias | Type | Content |
|---|---|---|
| RFC1918 | Network | 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16 |
| H_RW_WORKER | Host | 10.20.50.2 |
| H_GLPI01 | Host | 10.20.40.10 |
| H_ZBX01 | Host | 10.20.10.10 |
| NETS_ADMIN_TARGETS | Network | 10.20.10.0/24, 10.20.20.0/24, 10.20.40.0/24 |
| P_WEB | Port | 80, 443 |
| P_ADMIN | Port | 22, 443, 3389, 5985:5986 |

### 4.6 Rules

Delete the default "allow LAN to any" rules on ADMIN but **keep the automatic
anti-lockout rule**. Add the rules below and press **Apply Changes** after each
interface.

#### ADMIN

| # | ID | Action | Proto | Source | Destination | Port | Log |
|---|----|--------|-------|--------|-------------|------|-----|
| 1 | ADM1 | Pass | TCP | 192.168.56.1 | ADMIN address | 22, 443 | no |
| 2 | F99 | Block | any | any | any | any | yes |

#### WAN

| # | ID | Action | Proto | Source | Destination | Port |
|---|----|--------|-------|--------|-------------|------|
| 1 | F16 | Pass | UDP | any | WAN address | 51820 |

#### Each zone Z (MGMT, SERVERS, CLIENTS, DMZ), in this order

| # | ID | Action | Proto | Source | Destination | Port | Log |
|---|----|--------|-------|--------|-------------|------|-----|
| 1 | F18 | Pass | ICMP echo request | Z net | Z address | n/a | no |
| 2 | F14 | Pass | UDP | Z net | Z address | 123 | no |
| 3 | T1 | Pass | TCP/UDP | Z net | Z address | 53 | no |
| 4 | F9 | Pass | TCP | Z net | NOT RFC1918 (invert) | P_WEB | no |
| 5 | F99 | Block | any | any | any | any | yes |

MGMT only, inserted before F99: `F4` Pass UDP from `H_ZBX01` to MGMT address, port 161.

### 4.7 NAT, DNS, NTP

1. Firewall > NAT > Outbound: mode **Automatic**. **Check:** it lists all four
   `10.20.x.0/24` networks.
1. Services > DNS Resolver: enabled, listening on all interfaces.
1. Services > NTP: enable on MGMT, SERVERS, CLIENTS, DMZ only (not WAN).

### 4.8 Back up and snapshot

1. Diagnostics > Backup & Restore: download `config.xml` to `C:\NexusLab\backups\`
   (outside the repo).
1. Delete the older known-good snapshot, then take `FW01_P05_02_known-good`
   (keep at most two snapshots, ADR-001).

### 4.9 Test client (CL-LX01)

1. Build CL-LX01 (Ubuntu Server 24.04, user `labadmin`, 1536 MB, 2 CPUs, 20 GB,
   OpenSSH). Install with NAT, then run `sudo apt update && sudo apt upgrade -y`
   and `sudo apt install -y snmp tcpdump bind9-dnsutils curl netcat-openbsd traceroute`.
1. Move to CLIENTS (`nx-clients`), static `10.20.30.50/24`, gateway `10.20.30.1`,
   DNS `10.20.30.1` via netplan. Use `sudo netplan try`. Do not enable `ufw`.

## 5. Verification

Run from CL-LX01 and record the real output.

| Test | Command | Expected | Rule |
|---|---|---|---|
| D3-1 | `ping -c 2 10.20.30.1` | Replies | F18 |
| D3-2 | `dig @10.20.30.1 ubuntu.com` | Answer | T1 |
| D3-3 | `curl -sI https://ubuntu.com \| head -1` | HTTP status line | F9 + NAT |
| D3-4 | Set `NTP=10.20.30.1` in `/etc/systemd/timesyncd.conf`, restart `systemd-timesyncd`, run `timedatectl timesync-status` | Server is the firewall | F14 |
| D3-5 | `ping -c 2 -W 2 192.168.56.1` | Fails | F99 |
| D3-6 | `curl -m 5 http://example.com:8080` | Times out | F99 |
| D3-7 | `curl -m 5 http://10.20.40.10` | Times out | F99 |

Confirm D3-5 to D3-7 appear as blocked on CLIENTS in Status > System Logs >
Firewall. Capture one DNS exchange (Diagnostics > Packet Capture, CLIENTS, port 53)
and open it in Wireshark.

## 6. Rollback

| Situation | Action |
|---|---|
| A rule change broke access | Restore snapshot `FW01_P05_02_known-good`, or restore `config.xml` from `C:\NexusLab\backups\` |
| Locked out of the GUI | Use the VirtualBox console; re-set the ADMIN address with console option 2; last resort: rebuild from the ISO (Tier 0 rebuild path) |
| Install failed | Delete the VM and repeat 4.1-4.3 |

Avoid `pfctl -d` (disables the packet filter); it is a bad habit even in a lab.

## 7. Troubleshooting

| Symptom | Likely cause | Check |
|---|---|---|
| No traffic through a zone | Rule on the wrong interface tab or wrong order | Firewall > Rules, tab per interface |
| Rule edit has no effect | Apply Changes not pressed | Banner at top of the rules page |
| Interface names mismatched | Assumed `em0` = adapter 1 | Compare console MACs with VirtualBox |
| No internet on CL-LX01 | F9 missing, wrong DNS, or NAT not Automatic | D3-2 then D3-3; Firewall > NAT > Outbound |
| WAN has no address | Adapter 1 not NAT, or cable disconnected | VBox network settings |
| pfSense very slow or won't boot | Hyper-V / WSL2 / Memory Integrity conflict | Windows features; VirtualBox log |
| Cannot reach `192.168.56.2` | Host-only adapter missing or DHCP enabled on it | VBox host-only network settings |

## 8. Decisions recorded

- ADR-009: pfSense CE 2.9.2.
- ADR-010: "Block RFC1918" disabled on WAN because VirtualBox NAT traffic arrives
  from a private address; the bogon block stays on. Risk is low (WAN is behind the
  host's NAT, nothing exposed).

## Evidence

| What | File |
|---|---|
| Rules, ADMIN | [`evidence/l1-network/P05-03-rules-ADMIN.png`](../../evidence/l1-network/P05-03-rules-ADMIN.png) |
| Rules, MGMT | [`evidence/l1-network/P05-03-rules-MGMT.png`](../../evidence/l1-network/P05-03-rules-MGMT.png) |
| Rules, SERVERS | [`evidence/l1-network/P05-03-rules-SERVERS.png`](../../evidence/l1-network/P05-03-rules-SERVERS.png) |
| Rules, CLIENTS | [`evidence/l1-network/P05-03-rules-CLIENTS.png`](../../evidence/l1-network/P05-03-rules-CLIENTS.png) |
| Rules, DMZ | [`evidence/l1-network/P05-03-rules-DMZ.png`](../../evidence/l1-network/P05-03-rules-DMZ.png) |
| Rules, WAN | [`evidence/l1-network/P05-03-rules-WAN.png`](../../evidence/l1-network/P05-03-rules-WAN.png) |
| Rules, WireGuard | [`evidence/l1-network/P05-03-rules-WireGuard.png`](../../evidence/l1-network/P05-03-rules-WireGuard.png) |
| D3-1 to D3-7 results | [`evidence/l1-network/P05-04-test-result.log`](../../evidence/l1-network/P05-04-test-result.log) |
| Failure drill on F16 | PEND-001 chain (see WireGuard runbook) |
| Challenges | [`docs/challenges-and-solutions.md`](../challenges-and-solutions.md) |
