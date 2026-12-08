# Pending Incidents (Scratch Log Before GLPI Exists)

> Entries here are written with real timestamps before GLPI exists (Phase 8).
> They are entered into GLPI later as `INC-###` tickets with the note:
> `"Entered retroactively from scratch log; original timestamps in description."`
> All times are UTC. Local time (CET, UTC+1) is shown in the summary index only.
> Original timestamps are never edited.

## Summary Index

| PEND ID | Reported / Opened (UTC / CET) | What happened | CI | What I did | Status |
|---|---|---|---|---|---|
| PEND-001 | 2026-12-08 19:50:00Z / 20:50:00 CET | **Injected** fault drill: WAN rule `F16` (UDP 51820) disabled; remote worker (`10.20.50.2`) could not reach lab over VPN. P3 (Impact Low x Urgency High) | CI-001 (`FW01`) | Logged report, captured client/WAN traffic and firewall block logs, re-enabled `F16` at 20:14:30Z, verified restore at 20:15:12Z | Resolved (injected) |

---

## PEND-001 | Reported: 2026-12-08 19:50:00Z | Status: Resolved (injected)

- **Title:** Remote worker cannot reach lab over VPN
- **CI / Service:** CI-001 / SVC-NET (`FW01`, pfSense CE)
- **Category:** Network > VPN
- **Reporter:** Simulated remote worker (`rw-worker`, `10.20.50.2`)
- **Assigned Tier:** Tier 1 (initial). Escalation: None (resolved 25 min 12 s after report)
- **Reported symptom (simulated user report):**
  > "I'm working remotely. I activate the VPN on my laptop but I can't reach anything in the lab, not even the firewall at 10.20.10.1. It worked earlier today."
- **Impact:** Low (one user / one device)
- **Urgency:** High (no workaround)
- **Priority:** P3 (from Impact x Urgency matrix)
- **Reasoning:** Only one remote worker is affected while core lab services stay up (Impact: Low), and the break-glass `ADMIN` adapter is unavailable to a remote user, leaving no workaround (Urgency: High). Low x High = P3.
- **SLA (simulated, lab-scaled; not enforced):** P3 targets are TTO 4 business hours, TTR 3 business days, 8x5. Would have been met if measured from report; SLA not enforced (pre-GLPI). Note: 19:50Z is 20:50 CET, outside 8x5 business hours, so a real P3 clock would be paused.
- **Injected:** YES. Fault injected deliberately (WAN rule `F16` disabled and states killed). Not a real outage.
- **GLPI ticket:** `Pending Phase 8 import (INC-###)`

### Timeline (UTC)

| Event | Time (UTC) | Source |
|---|---|---|
| Last successful ping | 2026-12-08 19:40:46Z | `pend-ping-log.txt` |
| Fault injected (`F16` disabled + states killed) | 2026-12-08 19:40:46Z | Notes / pfSense |
| **First failure observed** | **2026-12-08 19:40:47Z** | `pend-ping-log.txt` |
| User reported / Record opened | 2026-12-08 19:50:00Z | Scratch log |
| Diagnosis completed | approx. 20:10Z (estimated, no timestamped source) | Notes |
| Fix applied (`F16` re-enabled + Apply Changes) | 2026-12-08 20:14:30Z | Notes / pfSense |
| Last failed ping | 2026-12-08 20:15:07Z | `pend-ping-log.txt` |
| **Service restored (first `reachable=True`)** | **2026-12-08 20:15:12Z** | `pend-ping-log.txt` |

- **Time to Resolve (report to restore):** 19:50:00Z to 20:15:12Z = **25 min 12 s**.
- **Total tunnel outage (first failure to restore):** 19:40:47Z to 20:15:12Z = **34 min 25 s**.

**Observation:** The first failed ping came 1 second after the last successful ping (`pend-ping-log.txt`).
**Interpretation:** An immediate failure is consistent with the firewall states being killed, rather than a WireGuard rekey timeout.

### Diagnosis Notes

1. **Basics ruled out:** `FW01` up (`ping 192.168.56.2` OK), VirtualBox NAT forward (`UDP 51820`) active, client config unchanged.
2. **Client capture (Npcap loopback, `udp.port == 51820`):** Outbound handshake initiations sent every ~5 s; zero responses returned.
3. **pfSense firewall log:** `WAN` (`em0`) blocked `10.0.2.2` -> `10.0.2.15` (`UDP 51820`) by [rule label shown in log: implicit default deny / other].
4. **pfSense WAN packet capture:** Inbound `UDP 51820` initiation packets arrived on `WAN` every ~5 s, confirming NAT delivery.
5. **Root-cause conclusion:** Packets reach `FW01` `WAN`, but with `F16` disabled the default deny drops them before WireGuard sees them.

### Resolution

Re-enabled WAN rule `F16` (`UDP 51820`) and applied changes at `20:14:30Z`. Confirmed fresh WireGuard handshake, `ping 10.20.10.1` (`reachable=True` at `20:15:12Z`), and `Test-NetConnection 10.20.10.1 -Port 443` succeeded.

**Preventive note:** Always run a post-change tunnel handshake and reachability check after editing WAN/VPN firewall rules (Phase 8 change checklist).

### Evidence

- `evidence/l1-network/PEND-001-01-symptom.png` — Tunnel active on client, no new handshake, ping to `10.20.10.1` failing
- `evidence/l1-network/PEND-001-02a-diagnosis.png` — Client capture: repeated initiations, no reply
- `evidence/l1-network/PEND-001-02b-diagnosis.png` — pfSense firewall log: WAN block on UDP 51820
- `evidence/l1-network/PEND-001-02c-diagnosis.png` — WAN packet capture: packets arrive at FW01
- `evidence/l1-network/PEND-001-04-fix-verify.png` — `F16` re-enabled and successful ping/port test
- `evidence/l1-network/pend-ping-log.txt` — Per-second reachability timeline used for the timestamps
