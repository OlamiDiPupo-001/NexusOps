# IP Plan

Status: adopted in Phase 2 (2026-12-04). Segment overlap check run with Python `ipaddress` (including 192.168.56.0/24): no overlaps.

## Table 1: Segments

| Segment | VLAN ID (label) | Subnet | Gateway (FW01) | Addressing | VirtualBox internal network name |
|---|---|---|---|---|---|
| Management | 10 | 10.20.10.0/24 | 10.20.10.1 | Static | nx-mgmt |
| Servers | 20 | 10.20.20.0/24 | 10.20.20.1 | Static | nx-servers |
| Clients | 30 | 10.20.30.0/24 | 10.20.30.1 | DHCP .100-.199, relayed to DC01 | nx-clients |
| DMZ | 40 | 10.20.40.0/24 | 10.20.40.1 | Static | nx-dmz |
| WireGuard road-warrior | none | 10.20.50.0/24 | 10.20.50.1 | Static | tunnel only |
| WireGuard site-to-site | none | 10.20.60.0/30 | 10.20.60.1 | Static (.1 FW01, .2 CLOUD01) | tunnel only |
| Cloud VPC | none | 10.30.0.0/24 | provider-managed | Static | GCP |
| WAN | none | 10.0.2.0/24 | provider-managed | VirtualBox DHCP | NAT |

## Table 2: Static host addresses

| Host | IP address | Gateway | DNS server | Notes |
|---|---|---|---|---|
| FW01 | .1 on every internal segment | n/a | itself until Phase 6 | pfSense CE |
| DC01 | 10.20.20.10 | 10.20.20.1 | 127.0.0.1 after promotion | Static, never DHCP |
| GLPI01 | 10.20.40.10 | 10.20.40.1 | 10.20.20.10 | Mailpit runs locally on this host |
| ZBX01 | 10.20.10.10 | 10.20.10.1 | 10.20.20.10 | Grafana runs on the same VM |
| WAZ01 | 10.20.10.11 | 10.20.10.1 | 10.20.20.10 | Wazuh all-in-one |
| CL-WIN01 | DHCP from .100-.199 | via lease | via lease | |
| CL-LX01 | DHCP from .100-.199 | via lease | via lease | |
| Remote worker (your host) | 10.20.50.2 | 10.20.50.1 | n/a | WireGuard client |
| CLOUD01 | 10.20.60.2 (tunnel), 10.30.0.10 (VPC) | n/a | provider | |

Until Phase 6, point the DNS of the three Linux servers at FW01 (.1), then switch to DC01.

## Table 3: FW01 adapter map

| VirtualBox adapter | Attachment | Network name | pfSense interface | IP address |
|---|---|---|---|---|
| 1 | NAT | n/a | WAN | DHCP from VirtualBox |
| 2 | Internal Network | nx-mgmt | LAN (Management) | 10.20.10.1/24 |
| 3 | Internal Network | nx-servers | OPT1 (Servers) | 10.20.20.1/24 |
| 4 | Internal Network | nx-clients | OPT2 (Clients) | 10.20.30.1/24 |
| 5 | Internal Network | nx-dmz | OPT3 (DMZ) | 10.20.40.1/24 |
| 6 (fallback only) | Host-only | 192.168.56.0/24 | OPT4 (Admin exception) | 192.168.56.2/24 |

Adapter 6 is created only if the WireGuard admin path fails (ADR-005). Every other VM gets one adapter on its zone's internal network. Never give a lab VM a second NAT adapter, because it would bypass the firewall.

## Home LAN overlap check (manual: run `ipconfig` on the host, every adapter)

| Adapter | IPv4 / mask | Overlaps 10.20.0.0/16, 10.30.0.0/24, 10.0.2.0/24 or 192.168.56.0/24? |
|---|---|---|
| Wi-Fi / Ethernet | ____ | ____ |
| Other VPN / vEthernet / VirtualBox | ____ | ____ |
