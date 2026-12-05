# Runbooks

Copy `_TEMPLATE.md` for each new runbook. Every runbook must end with an `## Evidence` section that
cites a record (`INC-###`, `PRB-###`, `CHG-###`, or `PEND-###` before Phase 8).
CI runs `tools/runbook_evidence_lint.py` and fails if one is missing. Use `--strict` from Phase 17
to reject `PEND-` references.
