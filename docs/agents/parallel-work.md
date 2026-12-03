# Parallel work

_PT-BR: protocolo para quando mais de um agente trabalha ao mesmo tempo neste repositório. Arquivo operacional para agentes, só em inglês._

The owner may run several agent conversations at once (Claude, Codex, Antigravity, Qwen and others). Assume another agent may be working right now, even if your prompt does not say so. Every pointer prompt from the roadmap dashboard ends with a line sending you here.

## 1. Check who else is active, before anything

```
python tools/roadmap/build_roadmap.py --agora <path or id of your ticket>
```

It reads the tracker in the main checkout and in every git worktree on this disk, and prints:

- every open ticket that has an `assignee:` (a claim), where it is, and how long since its file changed;
- which tickets can run together right now and which wait for a shared resource;
- a verdict for your ticket: `LIVRE` or `CONFLITO`.
- for an open ticket, how many of its acceptance criteria are already ticked, with a warning when any are (usually ticked by Sibling reconciliation, `issue-tracker.md`).

Then compare each acceptance criterion of your ticket with its `## Comments` and with the Resolution of every ticket it was blocked by. When criteria are already met, tell the owner which ones and their evidence, and ask whether to close the ticket on that evidence or do only what remains; wait for the answer.

`LIVRE`: go on to step 2. `CONFLITO`: do not start. Tell the owner what the report says (which ticket holds the resource, who, where) and ask whether to wait or proceed. A claim marked as old may be abandoned, but only the owner can release it.

## 2. Claim

Set `assignee:` in your ticket's frontmatter to your agent name (`claude`, `codex`, ...) and save, before any other work. Keep `status: open`. If you stop without finishing, clear `assignee:` again so the ticket shows as free.

## 3. Isolate

- Research tickets: the throwaway branch `research/<NN>-<slug>` in a worktree under `private/research-wt/`, as `issue-tracker.md` describes.
- Any other ticket, when the report shows another active agent: your own worktree at `private/worktrees/<map-or-spec>-<NN>` on a branch `impl/<map-or-spec>-<NN>`, cut from the owner's current branch. Claim in that worktree; the dashboard and `--agora` read it there. When nobody else is active, work on the current branch as usual.
- Edit only the files your ticket owns. Shared files (`AGENTS.md`, `GLOSSARY.md`, `docs/adr/`, a map's "Decisions so far", a `spec.md`) get small additions; re-read them right before saving.

## 4. Shared resources (`touches:`)

Two tickets that hold the same resource never run together. A ticket may declare its resources in frontmatter:

```
touches: [rehearsal, sound-rom]
```

| Resource | What it covers |
|---|---|
| `rehearsal` | the owner's Rehearsal candidate and `Jogar-Ensaio.cmd` |
| `selection-build` | the approved Selection build that Rehearsal candidates start from |
| `program-rom` | patches to the KOF 2003 program ROM and `src/kof2003_hooks.*` |
| `graphics-rom` | C ROM layout, Added Space, the Graphics Set |
| `sound-rom` | the M1 driver and the V sample regions |
| `fix-layer` | S1 fix-layer text and HUD tiles |
| `import-tools` | `tools/kof2003/import_slot` and its tests |
| `docs` | documentation only |

When a ticket declares nothing, the dashboard applies the default:

- research tickets hold nothing (they run on a throwaway branch);
- other wayfinder tickets hold their map, so a map resolves one ticket at a time, as the wayfinder flow already says;
- spec issues hold their whole spec.

The default is conservative. Declaring `touches:` is what lets two issues of the same spec run side by side. `/to-tickets` declares `touches:` on every new implementation ticket; add it to an older ticket when you claim it and know what it touches. Add a new resource name to this table in the same commit that first uses it.

## 5. Rehearsal shortcut

Repoint `Jogar-Ensaio.cmd` (see "Rehearsal shortcut" in `AGENTS.md`) only when `--agora` shows no other active ticket holding `rehearsal`. Otherwise finish, report the candidate's path, and let the owner choose which candidate the shortcut opens.

## 6. Finish

Reconcile sibling tickets (`issue-tracker.md`, Sibling reconciliation). Commit on your own branch. Do not merge into the owner's branch, push, or rebase another agent's branch: report your branch and worktree, and the owner decides the merge order. The pre-commit hook regenerates the dashboard (ADR 0006).
