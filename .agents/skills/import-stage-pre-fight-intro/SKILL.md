---
name: import-stage-pre-fight-intro
description: Execute or verify an imported fighter's Pre-fight & Intro Import Stage with the clean ADR 0005 pipeline. Covers Order Select leader registration, match HUD name plates and life-bar leader highlight, template-free match composition, the authentic SVC round entrance ($0C0/$0370) with release to neutral, intro voices on safe Route B pages, the Rehearsal candidate and stage counts. Use for pre-fight/intro tickets, a new fighter's round entrance or voice, and Rehearsal rebuilds after Selection, HUD or intro changes. Combat stages need their own specification.
---

## Operational Procedure

1. Run `python tools/roadmap/build_roadmap.py --agora <ticket>`, then claim the
   ticket. Read the playbook's section 1, including the banned list, and the
   fighter's declaration. If the fighter, voice placement or proof level is not
   yet decided by the owner, stop and take it through `/wayfinder` → `/to-spec`.
   Ask about voice placement only when the sample is larger than every free safe run.
2. Establish the donor facts. The entrance animation must end on a held pose.
   Identify the voice by ear from a decoded WAV under `private/`. Check its page
   count against a free Route B run. Use an M1 row outside `$00/$01/$03` and a
   step at index 1 or later.
3. Prepare declarations with the per-fighter `*_round.py`, chaining the chips. Apply
   `match_hud.py` to the approved Selection, then compose with
   `match_install.py --round-intro` and install voices with `intro_voice.py`.
   Follow playbook section 2. Run the focused battery in section 3. Read tool or
   test internals only when something fails or must be extended.
4. Run `prepare.py` twice and require identical hashes. Build the probe/trace
   player and run the runtime tests and the integration checks. Capture and
   **look at** every proof (section 5). Repoint `Jogar-Ensaio.cmd` only when the
   set passes and no other ticket holds `rehearsal`, then run `-Smoke` and tell
   the owner how to test.
5. Update the declaration using playbook section 6. Record T/E/R/I in the ticket
   and the ledger, counting shared work once, with `?` and `≥` used honestly.
   Run the full active suite and `/code-review`, commit only task files and update
   the map. Speak to the owner in Brazilian Portuguese and ask questions through
   the interactive tool.

```powershell
$env:PYTHONPATH = 'tools/kof2003'
python tools/kof2003/import_slot/match_install.py --help
python tools/kof2003/import_slot/intro_voice.py --help
python -m pytest -q tools/kof2003/import_slot/tests/test_intro_voice.py tools/kof2003/import_slot/tests/test_match_install.py
python -m pytest -q tools/kof2003/match/tests/test_round_intro_runtime.py
```

## Context Pointers

Paths use this owner's workspace for clickable desktop access. After moving the
checkout, resolve the same repository-relative suffixes from its actual root.

- **Before starting:** [Pre-fight & Intro playbook](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/playbooks/pre-fight-intro.md),
  [Rehearsal integration checks](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/playbooks/rehearsal-integration.md).
- **For the assigned fighter:** [Declarations](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/fighters/).
- **For a changed requirement:** [Stage spec](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-pre-fight-intro/spec.md),
  [Composition spec](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-trio-composition/spec.md),
  [ADR 0005](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/adr/0005-curated-tier-and-template-free-architecture.md).
- **On declaration or composition failure:** [round_fighter.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/round_fighter.py),
  [match_install.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/match_install.py),
  [round_intro.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/round_intro.py),
  [import_slot tests](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/tests/).
- **On HUD failure:** [match_hud.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/match_hud.py),
  [HUD ticket 02](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-pre-fight-intro/issues/02-match-hud-name-plates-and-leader-indicator.md),
  [life-bar ticket 11](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-pre-fight-intro/issues/11-restore-leader-marker-to-life-bar.md).
- **On voice or announcer change:** [intro_voice.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/intro_voice.py),
  [YM2610 trace](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/ym_trace.py),
  [Guile voice record](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-pre-fight-intro/issues/04-guile-intro-animation-and-voice.md),
  [split voice record](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-pre-fight-intro/issues/10-dhalsim-intro-voice-placement.md).
- **On lifecycle or proof failure:** [Runtime tests](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/tests/test_round_intro_runtime.py),
  [intro_proof.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/intro_proof.py),
  [Lifecycle ticket 07](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-pre-fight-intro/issues/07-announcer-sync-and-neutral-transition.md).
- **At closure:** [Stage counts](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/playbooks/stage-counts.md),
  [Trio map](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/wayfinder/special-ops-trio/map.md).
