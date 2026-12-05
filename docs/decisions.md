# Architecture decision records

Decisions are proactive choices made before building. Reactive problems go in
`challenges-and-solutions.md`.

## ADR template

- Status: proposed / accepted / superseded
- Context:
- Decision:
- Alternatives rejected:
- Consequences:

## ADR-001: Snapshot naming and retention

- Status: accepted
- Context: snapshots consume SSD space quickly and the host has about 130 GB free.
- Decision: name snapshots `<VM>_P<phase>_<seq>_<state>` (for example `DC01_P06_01_clean-install`).
  Keep at most two per VM (one baseline, one working) and delete older ones at each phase end.
  Take one before any risky step: promotion, upgrade, simulation, restore test.
- Alternatives rejected: linked clones by default, because a parent snapshot cannot be deleted
  while clones depend on it.
- Consequences: less rollback history, but predictable disk use.

## ADR-002 to ADR-005

Reserved for decisions from Phases 0 to 2 (hypervisor, firewall, ITSM platform, SIEM, VPN, backup
tool, cloud choice). Copy them from your Phase 2 notes.

## ADR-006: Repository stays private until Phase 18

- Status: accepted
- Context: git history is permanent, so a secret committed early stays visible even after deletion.
- Decision: keep the repository private until a full-history secret scan passes in Phase 18.
- Alternatives rejected: public from day one.
- Consequences: no public visibility during the build.

## Design notes

Add your two Phase 2 check-yourself answers here, in your own words.
