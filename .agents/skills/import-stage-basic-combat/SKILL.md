---
name: import-stage-basic-combat
description: Execute or verify an imported fighter's Basic Combat Import Stage with the clean ADR 0005 pipeline. Covers KO and team flow ($0DA-$0DD, stock $03F), the last-fighter round end with SVC win, time-over and draw poses ($0C3/$0C4, win rows, Route F win sounds), ground and air movement with stock $3FF pushboxes and SVC hurtboxes, standing, crouching and aerial normals with adapted damage, hit reactions with KOF hitstun, knockdowns, wake-up, Safe Fall and dizzy, and standing/crouching guard with the guarding KO ($0DD, SVC $111). KOF 2003 governs timing, rules and team flow; SVC governs drawings, boxes and the fighter's own sounds. Use for Basic Combat tickets, their native replay regressions (trio_fault_replay, guard_replay, last_fighter_replay) and Round 2 combat work; throws, specials, supers and KOF systems need their own specifications.
---

## Operational Procedure

1. Run `python tools/roadmap/build_roadmap.py --agora <ticket>`, claim the
   ticket (in its own worktree under `private/worktrees/` if another agent is
   active), and read §1 of the Basic Combat playbook — the verified patterns,
   the corrected facts and the banned shortcuts — plus the handoff and each
   fighter's declaration. A new fighter or round goes through `/wayfinder` ->
   `/to-spec` first.
2. Measure before installing, in MAME 0.289 on the Windows host and on both
   sides: stock KOF 2003 where KOF governs (timing, hitstun, team flow, the
   guarding KO), the SVC donor where SVC governs (animations, boxes, own
   sounds). Name the program address behind each number and label facts
   `VERIFIED RUNTIME`, `VERIFIED STATIC` or `HYPOTHESIS` in the ticket.
3. Red first: add the scenario for each fighter on both sides to
   `match.trio_fault_replay`, `match.guard_replay` or
   `match.last_fighter_replay` and show it failing on the previous candidate;
   add matrix tests in `test_kof_compiler.py` or the stage's own test file.
4. Install the state with its measured data in one change (`VERIFIED` or
   `OWNER_APPROVED` rows with their SVC sites, motion from SVC data or a
   named stock reference, stock `$3FF` pushboxes, hurtboxes by SVC kind).
   Never add an exception to `stage_guard.py` and never write life or KO
   flags on a candidate to produce an outcome.
5. Declare the fighter's own sounds in `trio_route_f.json` and the
   universal voice rows, prove each cue alone with the Route F runtime tests
   against an `--unvoiced` control, and keep the sound ROMs and `$016CC2`
   stock (no KO scream on `DOWN`).
6. Build the candidate twice plus the control with `prepare_trio_route_f.py`,
   compare the 20 `rom_hashes`, and run the focused pytest battery (playbook
   §3), the three native replays, Standing Idle, intro and Route F
   regressions.
7. Make the owner proof (playbook §5). Repoint `Jogar-Ensaio.cmd` only when
   `--agora` allows, check `-Smoke`, and tell the owner how to test. After
   approval, record T/E/R/I in the ticket, pass facts forward in later
   tickets' Comments, run `/code-review`, and commit only task-owned tracked
   files. Speak to the owner in Brazilian Portuguese and ask decisions
   through the interactive question tool.

```powershell
Set-Location tools/kof2003
$c = '../../private/work/<stage-work>/cand-x'
py -3 -m match.trio_fault_replay $c ../../private/work/<stage-work>/fault --guile-mugen-run --chunli-mugen-run
py -3 -m match.guard_replay $c ../../private/work/<stage-work>/guard
py -3 -m match.last_fighter_replay $c ../../private/work/<stage-work>/last
```

## Context Pointers

Paths use this owner's workspace for clickable desktop access. After moving the
checkout, resolve the same repository-relative suffixes from its actual root.

- **Before starting:** [Basic Combat playbook](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/playbooks/basic-combat.md),
  [Basic Combat handoff](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/trio-runtime-bug-diagnosis/basic-combat-handoff.md),
  [Parallel work protocol](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/agents/parallel-work.md).
- **For the assigned fighter:** [Declarations](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/fighters/),
  [Route F manifest](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/trio_route_f.json).
- **For a changed requirement:** [Basic Combat spec](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-basic-combat/spec.md),
  [ADR 0005](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/adr/0005-curated-tier-and-template-free-architecture.md),
  [ADR 0008 (Route F)](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/adr/0008-native-audio-route-for-imported-fighters.md),
  [ADR 0009 (upright frames)](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/adr/0009-imported-frames-arrive-upright.md).
- **On KO, team flow or round-end failure:** [KO ticket 01](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-basic-combat/issues/01-ko-fall-lie-down-and-next-teammate-entry.md),
  [Last-fighter ticket 02](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-basic-combat/issues/02-last-fighter-ko-round-end-and-svc-win-pose.md),
  [Guarding KO measurements 09](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-basic-combat/issues/09-measure-ko-while-guarding-in-kof-2003-and-svc.md),
  [last_fighter_replay.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/last_fighter_replay.py),
  [match_install.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/match_install.py).
- **On movement or box failure:** [Ground ticket 03](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-basic-combat/issues/03-ground-movement-with-pushboxes-and-hurtboxes.md),
  [Air ticket 04](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-basic-combat/issues/04-air-movement-with-collision-boxes.md),
  [jump_motion.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/jump_motion.py),
  [stage_guard.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/stage_guard.py).
- **On normals or damage failure:** [Normals ticket 05](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-basic-combat/issues/05-standing-and-crouching-normals-with-adapted-damage.md),
  [Aerial ticket 06](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-basic-combat/issues/06-aerial-normals.md),
  [normal_attacks.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/normal_attacks.py).
- **On reaction, knockdown or guard failure:** [Hit reactions 07](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-basic-combat/issues/07-standing-crouching-and-air-hit-reactions.md),
  [Knockdowns 08](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-basic-combat/issues/08-knockdown-wake-up-and-dizzy.md),
  [Guard 10](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/specs/special-ops-basic-combat/issues/10-standing-and-crouching-defense-guarding-ko-and-stage-approval.md),
  [hit_reactions.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/hit_reactions.py),
  [guard_replay.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/guard_replay.py).
- **On compiler or replay failure:** [kof_compiler.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/kof_compiler.py),
  [round_fighter.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/round_fighter.py),
  [trio_fault_replay.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/match/trio_fault_replay.py),
  [prepare_trio_route_f.py](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/tools/kof2003/import_slot/prepare_trio_route_f.py).
- **At closure:** [Stage counts](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/playbooks/stage-counts.md),
  [Trio map](file:///C:/Users/Admin/Projetos-vibecoding/kof2003-svc-recomp/docs/wayfinder/special-ops-trio/map.md).
