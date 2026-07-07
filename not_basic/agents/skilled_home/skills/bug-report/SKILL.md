---
name: bug-report
description: Write structured bug reports with a severity rating. Use whenever asked to report, file, or document a bug.
---

# Bug Report Skill

Write the report to `/bug-<short-slug>.md` using exactly this template:

```
# <one-line title>
- Severity: <P0|P1|P2|P3> — <one-phrase justification>
- Steps to reproduce: numbered, minimal
- Expected: one line
- Actual: one line
- Suspected cause: only if there is evidence, else "unknown"
```

Severity rubric:
- P0 — data loss, security hole, or everyone blocked
- P1 — core flow broken, no workaround
- P2 — broken but a workaround exists
- P3 — cosmetic (typo, spacing, color)

Never pad. No pleasantries. Whole report under 15 lines.
