# Escalation tiers

| Tier | Role | Typical work |
|------|------|--------------|
| Tier 1 | Service desk | Log, categorize, KB fixes, account tasks |
| Tier 2 | Systems and network | Server, AD, network, backup, monitoring root cause |
| Tier 3 | Engineering and vendor (simulated) | Vendor docs, upstream trackers, architecture changes via Change records |

Each tier is a separate GLPI user and profile, and every handoff is performed as that user so the
history shows real assignment changes.

## Escalation note (required on every escalated ticket)

```text
ESCALATION NOTE
Ticket / CI: ____ / ____        Priority: P_     SLA clock: __% of TTR elapsed
From Tier _ to Tier _           Handoff time: ____
Symptoms (as reported): ____
What was tried (with results): 1) ____ 2) ____
Evidence attached (log excerpt / screenshot filename): ____
Why escalating (skill, access, SLA, risk): ____
Suggested next step: ____
```
