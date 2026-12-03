---
name: import-stage-idle-stance
description: Execute or verify an imported fighter's Standing Idle Import Stage with the clean ADR 0005 pipeline. Covers Standing Idle ($000) cycle parity against SVC Chaos (using step counter +$48 alongside drawn pose +$64), compiled silence, stationary velocity braking (CMD_VELOCITY_ZERO) and unilateral/simultaneous normal-switch recovery, verified standing-turn index ($18 from SVC $028CB6, never $1A guard start), post-countdown side-by-side SVC comparison clips (.webp + .html Light Table), cumulative Route F Rehearsal rebuilds, and stage counts. Use for Standing Idle tickets, switch-return or posture-index regressions, and Round 2 idle parity work; movement, boxes and combat stages need their own specifications.
---

## Operational Procedure

1. Run `python tools/roadmap/build_roadmap.py --agora <ticket>`, claim the
   ticket (using an isolated worktree under `private/worktrees/` if another
   agent is active), and read section 1 of the Standing Idle playbook,
   including the banned anti-patterns, plus each fighter's declaration. If a
   new fighter or round is not yet approved, route decisions through
   `/wayfinder` -> `/to-spec`.
2. Confirm donor facts from the owner's private SVC dumps and live
   post-countdown MAME summary: Standing Idle (`$000` / SVC Animation `$00`,
   verified by live SVC measurement) step count, ordered holds, single
   final-step `END_RESTART`, zero sound words, any repeated donor pose records
   (requiring step counter `obj +$48`), and verified posture/turn indices in
   `kof_compiler.SVC_ENGINE_ANIMATION_SITES` (`$15`–`$19`, including standing
   turn `$18` at `$028CB6`, never `$1A`). Ensure `round_tables` keeps
   `CMD_VELOCITY_ZERO` (`$02`) on stationary actions + `$064` and refuses
   `UNVERIFIED` rows.
3. Build the cumulative Route F candidate twice into fresh `private/` paths
   with `prepare_trio_route_f.py` and verify identical `rom_hashes` across all
   ROMs and `route-f.bin` (plus an `--unvoiced` control when running audio
   regressions). Run the focused pytest battery (playbook section 3) and the
   Stage 2 / Route F regressions.
4. Run `match.idle_native_replay` (two full cycles + restart on both sides)
   and `match.idle_proof` (unilateral and simultaneous normal switches).
   Generate the paired lossless `.webp` + interactive `.html` Light Table
   clips under `private/` with `match.idle_clips`, confirm post-countdown SVC
   and KOF release anchors in `summary.json`, and inspect every clip. Repoint
   `Jogar-Ensaio.cmd` only after all checks pass and `--agora` permits it,
   verify `-Smoke` exits 0, and present the clips to the owner.
5. After owner approval, update each Fighter Declaration, record sourced
   T/E/R/I counts in the closing ticket and central ledger, update the trio
   map, run `python -m pytest tools` and `/code-review`, and commit only
   task-owned tracked files. Speak to the owner in Brazilian Portuguese and
   ask decisions through the interactive question tool.

```powershell
# Run the 9-file Stage 3 pytest battery listed in playbook §3, then from tools/kof2003:
Set-Location tools/kof2003
py -3 -m match.idle_native_replay ../../private/work/special-ops-trio/cand-idle-integrated ../../private/work/special-ops-idle-stance/integrated-idle-battery
py -3 -m match.idle_proof "../../private/work/special-ops-trio/cand-idle-integrated/build/KOF 2003.exe" ../../private/work/special-ops-trio/cand-idle-integrated/roms ../../private/work/special-ops-idle-stance/integrated-switch-proof
py -3 -m match.idle_clips ../../private/work/special-ops-trio/cand-idle-integrated ../../private/work/special-ops-idle-donor ../../private/work/special-ops-idle-stance/clips
```

## Context Pointers

Paths use this owner's workspace for clickable desktop access. After moving the
checkout, resolve the same repository-relative suffixes from its actual root.

- **Before starting:** [Standing Idle playbook](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/playbooks/idle-stance.md),
  [Rehearsal integration checks](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/playbooks/rehearsal-integration.md),
  [Parallel work protocol](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/agents/parallel-work.md).
- **For the assigned fighter:** [Declarations](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/fighters/).
- **For a changed requirement:** [Standing Idle spec](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-idle-stance/spec.md),
  [ADR 0005](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/adr/0005-curated-tier-and-template-free-architecture.md),
  [Standing turn $1A->$18 fix (diagnosis 02)](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/trio-runtime-bug-diagnosis/issues/02-fix-crouch-mapping-and-audit-svc-indices.md).
- **On compiler, posture-index or velocity-brake failure:** [kof_compiler.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/kof_compiler.py),
  [round_fighter.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/round_fighter.py),
  [idle_cycle.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/idle_cycle.py),
  [test_svc_posture_indices.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/tests/test_svc_posture_indices.py),
  [test_idle_cycles.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/tests/test_idle_cycles.py).
- **On native idle parity or switch-return failure:** [idle_replay.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/idle_replay.py),
  [idle_native.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/idle_native.py),
  [idle_native_replay.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/idle_native_replay.py),
  [idle_proof.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/idle_proof.py),
  [trio-switches.txt](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/scripts/trio-switches.txt).
- **On candidate rebuild or comparison-clip failure:** [prepare_trio_route_f.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/prepare_trio_route_f.py),
  [idle_clips.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/idle_clips.py),
  [test_idle_clips.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/tests/test_idle_clips.py),
  [Ticket 03 clip record](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-idle-stance/issues/03-comparison-clips-candidate-and-rehearsal.md).
- **At closure:** [Stage counts](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/playbooks/stage-counts.md),
  [Trio map](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/wayfinder/special-ops-trio/map.md).
