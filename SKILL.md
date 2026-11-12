---
name: allegro-manufacturing-release-skill
description: Prepare and audit a manufacturing candidate from Allegro PCB Editor with source-version binding, explicit artwork and drill plans, assembly-data reconciliation, file hashes, independent CAM evidence, exceptions, and human approval boundaries. Use for fab packages, Gerber or artwork review, NC drill checks, BOM and pick-place handoff, factory EQ preparation, or release-readiness reviews.
---

# Allegro Manufacturing Release

Treat every output as a candidate until an authorized person approves a named version. Never submit an order, accept a factory substitution, approve payment, or declare production release on the user's behalf.

## Freeze the candidate

1. Identify the exact `.brd`, Constraint Manager state, stackup, library state, variant, export settings, Allegro version, and revision.
2. Work in a dedicated D-drive release directory. Do not mix outputs from different runs.
3. Record native DRC, unconnected items, dynamic copper update, design exceptions, and unresolved constraints.

## Generate and inspect

Read `references/release-checks.md`. Export only the required artwork, drill/route, fabrication and assembly deliverables from the frozen candidate. Build an explicit `release-plan.json`, then run:

```powershell
python scripts/release_gate.py <release-root> <release-plan.json> --output <manifest.json>
```

Independently open the generated CAM/drill data and inspect layer polarity/order, unique board outline and cutouts, copper, masks, legend, drills, slots, plated intent, scale, origin and orientation. Reconcile BOM, pick-place, DNP and assembly drawing by reference designator.

## Report the gate

Use `assets/release-record.md`. State exact source and output hashes, checks executed, observed results, exceptions, factory questions, and owner. Label the outcome as one of:

- `INCOMPLETE` — required evidence missing;
- `CANDIDATE` — package generated but not fully reviewed;
- `CAM_REVIEWED` — independent file review recorded;
- `ENGINEER_APPROVED` — named engineer approved the exact candidate;
- `PRODUCTION_RELEASED` — only after the organization's authorized release action.

Do not infer later states from earlier ones.

