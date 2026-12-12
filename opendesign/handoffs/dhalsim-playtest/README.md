# Dhalsim playtest handoff

## Overview

Continue the existing Dhalsim specials ticket from the owner's Rehearsal feedback. Work in the existing Windows worktree and retain its uncommitted implementation.

## About the design files

No HTML or design prototype is supplied. This is a gameplay and code handoff for the existing repository.

## Fidelity

Compare gameplay against the owner's SVC reference and the existing ticket measurements.

## Screens / views

The owner tests through the root `Jogar-Ensaio.cmd`, currently pointing at `private/work/special-ops-specials/cand-dhalsim-ensaio-jbgz4l`.

## Interactions and behavior

The owner reports missing burn effects on fire attacks, inability to use normal aerial commands following an aerial teleport, running D failing to knock down, down-forward+C missing multiple hits, and back+C headbutt missing its second hit. Reproduce on both sides and verify against SVC. The prior 58/58 replay checks do not prove these details.

Review imported damage against the KOF roster. Ticket 04 records the existing concern, preliminary estimates and owner decision requirements.

## State management

Ticket 02 remains open and assigned to Claude. Start from `private/worktrees/special-ops-specials-02`, branch `impl/special-ops-specials-02`. Eleven implementation files are already modified there. Read the ticket and preserve these changes. Six unrelated modified files in the main checkout belong to another task. Use Windows PowerShell via desktop-commander for Git, Python and pytest.

## Design tokens

None.

## Assets

No game data or derived assets are included. User-supplied resources and candidate builds remain under ignored `private/`.

## Files

- `docs/specs/special-ops-specials/issues/02-dhalsim-specials-aerial-commands-and-yoga-teleport.md` contains the owner feedback and implementation context.
- `docs/specs/special-ops-specials/issues/04-convert-imported-damage-to-kof-2003-scale.md` covers the broader damage review.
- `docs/agents/parallel-work.md` governs shared resources and the Rehearsal shortcut.
- `AGENTS.md` contains the repository's workflow and data rules.
