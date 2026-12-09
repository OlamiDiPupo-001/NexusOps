# Architecture decision records

## ADR-001: Snapshot naming and retention

- Context: snapshots consume SSD space quickly and the host has about 130 GB free.
- Decision: name snapshots `<VM>_P<phase>_<seq>_<state>` (for example `DC01_P06_01_clean-install`).

  Keep at most two per VM (one baseline, one working) and delete older ones at each phase end.
  Take one before any risky step: promotion, upgrade, simulation, restore test.

- Consequences: less rollback history, but predictable disk use.

## ADR-002: Use Separate Virtual Network Interfaces Instead of IEEE 802.1Q VLAN Tagging for L1 Zone Segmentation

- Context: The network layer requires strict isolation across `MGMT`, `SERVERS`, `DMZ`, `WAN`, and `WireGuard` zones with centralized policy enforcement on pfSense and observability via SNMPv3 and Zabbix.
- Decision: Use dedicated virtual network interfaces per zone instead of 802.1Q VLAN tagging, enforcing inter-zone traffic via default-deny pfSense firewall rules.
- Consequences: Simplifies zone isolation and root-cause troubleshooting by eliminating L2 trunking/tagging overhead, at the cost of requiring a separate virtual adapter per zone rather than multiplexing over a single trunk.

## ADR-003: pfSense CE as the firewall

- Context: Need a stateful firewall with zones, NAT, VPN and SNMP on a 1 GB RAM lab VM.
- Decision: pfSense CE [exact version], UFS filesystem, installed from Netgate's verified installer.
- Alternatives considered: OPNsense (switching costs time); Linux nftables (more overhead, fewer GUI artifacts as evidence).
- Consequences / risk: WireGuard is a package to keep patched; config.xml holds secrets and stays out of the repo.

## ADR-04: WireGuard split tunnel (10.20.0.0/16)

- Context: Remote worker needs lab access without disturbing the host's normal internet or isolation.
- Decision: Client AllowedIPs = 10.20.0.0/16 only.
- Alternatives considered: 0.0.0.0/0 full tunnel (routes all home traffic through the lab, breaks internet when the lab is off).
- Consequences / risk: AllowedIPs acts as the routing table, so a mismatch drops packets silently; access is still limited by the WireGuard firewall rules (F10, F15, F18b, F99).
