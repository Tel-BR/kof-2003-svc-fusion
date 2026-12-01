---
name: import-stage-pre-fight-intro
description: Execute or verify an imported fighter's Pre-fight & Intro Import Stage with the clean ADR 0005 pipeline. Covers Order Select leader registration, match HUD name plates and life-bar leader highlight, template-free match composition, the authentic SVC round entrance ($0C0/$0370) with release to neutral, intro voices through Route F, the Rehearsal candidate and stage counts. Use for pre-fight/intro tickets, a new fighter's round entrance or voice, and Rehearsal rebuilds after Selection, HUD or intro changes. Combat stages need their own specification.
---

## Operational Procedure

1. Run `python tools/roadmap/build_roadmap.py --agora <ticket>`, then claim the
   ticket. Read the playbook's section 1, including the banned list, and the
   fighter's declaration. If the fighter, voice placement or proof level is not
   yet decided by the owner, stop and take it through `/wayfinder` → `/to-spec`.

2. Establish the donor facts. Confirm the held final pose and identify the
   intro voice by ear from a private WAV. Record the donor descriptor, sound
   word, offset, length and SHA-256. Assign the Route F sample ID and confirm
   its compiled display step.
3. Prepare the declarations and cumulative candidate from the approved
   Selection using playbook section 2. The trio CLI verifies V1/V2/M1 and the
   68000 sound table, and adds the private `roms/route-f.bin`. Prepare twice and
   compare hashes. Build a third set with `--unvoiced` as the replay control.
4. Build the probe and trace player, then run the checks in playbook sections
   3–5. Require one Route F play/end per intro and stock YM2610 equality
   against the unvoiced build. Inspect the lifecycle and visual proofs.
   Repoint `Jogar-Ensaio.cmd` only after the checks pass and the parallel-work
   report permits it. Run `-Smoke` and tell the owner how to reach each intro.
5. Update the declarations, record T/E/R/I in the ticket and ledger, and run
   the full active suite and `/code-review`. Commit the task files and update
   the map. Speak to the owner in Brazilian Portuguese and ask questions
   through the interactive tool.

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
- **On voice or announcer change:** [Route F spec](../../../docs/specs/native-audio-route-f/spec.md),
  [trio preparation](../../../tools/kof2003/import_slot/prepare_trio_route_f.py),
  [normal-menu audio proof](../../../tools/kof2003/match/tests/test_route_f_trio_runtime.py).
  The [migration ticket](../../../docs/specs/native-audio-route-f/issues/03-migrate-trio-intros-and-restore-stock-audio.md)
  records the trio's Route B retirement and links the candidate handoff.
- **On lifecycle or proof failure:** [Runtime tests](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/tests/test_round_intro_runtime.py),
  [intro_proof.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/intro_proof.py),
  [Lifecycle ticket 07](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-pre-fight-intro/issues/07-announcer-sync-and-neutral-transition.md).
- **At closure:** [Stage counts](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/playbooks/stage-counts.md),
  [Trio map](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/wayfinder/special-ops-trio/map.md).
