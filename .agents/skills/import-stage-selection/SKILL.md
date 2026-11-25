---
name: import-stage-selection
description: Execute or verify an approved fighter selection import using the clean ADR 0005 pipeline, including native artwork, ROM installation, runtime proof and stage counts. Use for selection-stage tickets and candidate rebuilds; later combat stages require their own specification.
---

## Operational Procedure

1. Claim the supplied ticket. Read the playbook's overview and the fighter declaration
   before executing. If a new fighter, palette reservation or grid row is requested,
   establish the missing facts and obtain owner decisions through `/wayfinder` →
   `/to-spec`; the current CLI supports only IDs `0x30`, `0x31`, `0x32`.
2. Follow playbook section 2 to install shared machinery and chain per-ID CLI calls.
   Carry program **and** Added Space outputs forward; pass `--team special_ops` for
   the approved trio styling. Run focused tests from section 3 and per-ID identical
   reinstall checks. Consult source/test internals only on failure or extension.
3. Follow sections 4–5 to prepare and rebuild the clean private native candidate,
   capture and inspect runtime proof, then verify the repointed Rehearsal shortcut
   opens a visible game window. A successful PNG check or smoke run alone does not
   establish visual acceptance. All game-derived output stays under `private/`.
   Archived `presentation_assets.py`, template borrowing and per-name letter-splicing
   are banned; use the declared Name Alphabet and clean per-ID pipeline.
4. Record current parameters, evidence and remaining inferences in the declaration;
   record T/E/R/I counts in the ticket and central ledger, counting shared work once.
   Run the active suite from section 3, review standards/spec, update the map and
   commit only task-owned files. Speak to the owner in Brazilian Portuguese.

```powershell
$env:PYTHONPATH = 'tools/kof2003'
python tools/kof2003/import_slot/selection_install.py --help
python -m pytest tools/kof2003/import_slot/tests/test_selection_install.py -q
python -m match.selection_runner --candidate private/work/special-ops-trio/cand-selection --generate-lua
```

## Context Pointers

Paths below use this owner's workspace for clickable desktop access. After moving
the checkout, resolve the same repository-relative suffixes from its actual root.

- **Before starting:** [Selection playbook](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/playbooks/selection.md).
- **For the assigned fighter:** [Declarations](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/fighters/).
- **For a changed requirement:** [Selection spec](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-selection/spec.md),
  [ADR 0005](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/adr/0005-curated-tier-and-template-free-architecture.md).
- **On installation failure:** [Installer](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/selection_install.py),
  [ROM tests](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/tests/).
- **On extraction/font/styling failure:** [Decoder](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/selection_source.py),
  [Alphabet](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/selection_alphabet.py),
  [Theme](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/selection_theme.py).
- **On runtime proof failure:** [Capture runner](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/selection_runner.py),
  [Runner tests](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/tests/test_selection_runner.py),
  [Approved candidate record](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-selection/issues/07-visual-proof-and-candidate.md).
- **At closure:** [Stage counts](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/playbooks/stage-counts.md),
  [Trio map](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/wayfinder/special-ops-trio/map.md).
