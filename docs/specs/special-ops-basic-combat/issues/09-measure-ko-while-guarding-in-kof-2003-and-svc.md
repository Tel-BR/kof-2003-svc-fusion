---
title: "Measure KO while guarding in KOF 2003 and SVC"
triage: ready-for-agent
status: closed
assignee: claude
touches: [docs]
---

# 09 Measure KO while guarding in KOF 2003 and SVC

[Parent specification](../spec.md) · Measurement for delivery 5

## What to build

Establish what happens when a fighter's life runs out while it is blocking. The owner observed that this KO differs slightly from the KO after a hit reaction. [Research 16](../../../wayfinder/special-ops-trio/tickets/16-ko-and-team-replacement-research.md#resolution) only measured the hit-reaction path (`$0F0`/`$0FE` → `$0DA`).

In stock KOF 2003, measure the states, actions and timing from the blocked lethal hit to `$0DC`, including the `$0DD` branch and the no-commit `$0DA` path research 16 left open, if they apply. Do this with a teammate available and on the last fighter. In stock SVC, observe the same case for Guile, Dhalsim and Chun-Li. Record versions, scenarios and how to reproduce, and separate verified facts from hypotheses. This ticket changes no ROM, tool or candidate. It can run now, alongside the implementation tickets.

_PT-BR: Estabelecer o que acontece quando a vida acaba com o lutador defendendo. O dono observou que esse KO é um pouco diferente do KO após uma reação a golpe. A pesquisa 16 só mediu o caminho da reação (`$0F0`/`$0FE` → `$0DA`). No KOF 2003 original, medir estados, ações e tempos do golpe fatal bloqueado até `$0DC`, incluindo o ramo `$0DD` e o caminho de `$0DA` sem commit que a pesquisa 16 deixou em aberto, se se aplicarem, com parceiro disponível e no último lutador. No SVC original, observar o mesmo caso para Guile, Dhalsim e Chun-Li. Registrar versões, cenários e reprodução, separando fatos verificados de hipóteses. O ticket não altera ROM, ferramenta nem candidato e pode rodar desde já, junto com a implementação._

## Blocked by

None (can start immediately).

## Acceptance criteria

- [x] Runs use MAME 0.289 or the native player, with versions and ROM hashes recorded. If either is unavailable, the ticket records why and which runtime was used instead.
- [x] Stock KOF 2003: the guarding-KO states, actions, frame counts and the routine that picks them are measured, with a teammate available and on the last fighter, and compared with the hit-reaction KO of research 16.
- [x] Stock SVC: the guarding KO of Guile, Dhalsim and Chun-Li is observed, with animation identifiers and timing through round end.
- [x] The Resolution states the fix contract for ticket 10: which states and actions the trio needs and what differs from tickets 01 and 02.
- [x] Raw captures and traces stay under `private/`. Only hashes, addresses, sizes and counts reach the ticket.

_PT-BR:_

- _[x] Medições no MAME 0.289 ou no player nativo, com versões e hashes. Se nenhum estiver disponível, registrar o motivo e o runtime usado._
- _[x] KOF 2003 original: estados, ações, contagens de quadros e a rotina que os escolhe no KO durante a defesa, com parceiro disponível e no último lutador, comparados ao KO após reação da pesquisa 16._
- _[x] SVC original: KO durante a defesa de Guile, Dhalsim e Chun-Li observado, com identificadores de animação e tempos até o fim do round._
- _[x] A resolução traz o contrato de correção para o ticket 10: estados e ações que o trio precisa e o que difere dos tickets 01 e 02._
- _[x] Capturas e traces brutos em `private/`; no ticket só hashes, endereços, tamanhos e contagens._

## Resolution

Raw runs, harnesses, inputs and summaries: `private/research-wt/09-guard-ko/` (`README.txt` has the commands; `baseline-mame0242.txt` and `mame0289.txt` hold the key numbers of both runtimes). Labels: **VERIFIED RUNTIME** (scripted run, trace under `runs/` or `runs0289/`), **VERIFIED STATIC** (read in the decrypted program, addresses only), **HYPOTHESIS**.

### Runtime and versions

- **MAME 0.289** on the owner's Windows host (`%USERPROFILE%\MAME\mame.exe`, BIOS `euro`, headless, non-debug), driven by `run_mame289.py`; and **MAME 0.242** (Ubuntu jammy package, Cowork Linux VM) for the debugger runs (watchpoints and breakpoints). The native player was not used: the stock games are what this ticket measures.
- ROMs: `kof2003.zip` SHA-256 `356f2db87d5b369cb63237513ebdb39bce36e53c01e1b6fd11ca7d956d460ce0`, `svc.zip` `7f84c14c2b5b4dd845ef4144984fff60b606215471d7083d36231d9d8b023a08`, `neogeo.zip` `bf05cc848e403f8ae457bfe26faa8135cf4725cfff956fa030f5c0a00a26adcc` (the same sets as research 16; `-verifyroms` good).
- **0.289 vs 0.242:** the two KOF 2003 traces are byte-identical (line endings aside). In SVC, the trio fighter's trace from H−5 to H+130 is identical in all six runs. Only the round timer phase and what follows round end differ: next round up to 1 frame earlier or later, and the winner's pose `$150` vs `$152`. Ticket 01 saw the same difference.

### Method

- **KOF 2003:** stock `kof2003`, P1 idle vs the CPU with research 16's team-match inputs. From 5240, P1 holds back (`inputs/stand-guard`) or down-back (`inputs/crouch-guard`). Only health is poked: while the active P1 fighter is in a guard state `$029`–`$02E`, its member HP is set to 0; otherwise it is refilled to 112. Only a blocked hit can kill, and the CPU knocks out all three members, which gives two KOs with a teammate available and one on the last fighter per run.
- **SVC:** stock `svc`, research 16's VS selections (P1 = Guile `$13`, Dhalsim `$14`, Chun-Li `$12`; P2 = ID `$10`). P1 holds back or down-back from 2860 with health capped at 1, and P2 repeats qcf+A. Six runs: three fighters, standing and crouching guard.
- Every KO in these runs comes from chip damage on a blocked special.

### KOF 2003 · guarding KO (VERIFIED RUNTIME: `runs/stand2`, `runs/crouch1` and their `runs0289` twins; PCs from `runs/stand2-dbg`, `runs/stand2-dbg2`)

- **KO rule (both games):** a fighter is KO'd only when health goes below 0. Chip damage that leaves exactly 0 does not kill; the fighter fights on at 0 (`runs/stand1`, and every SVC run).
- **Blocked lethal hit (frame H).** The hit is resolved as a block in the guard state: standing `$02A` (action `$03C`), crouching `$02D` (action `$042`). The guard state is committed again (blockstun). One frame earlier, the engine's hit resolution writes `+$D2` = `$1C` for standing guard or `$1D` for crouching guard (write PC `$0162FA`).
- **H+1:** KO bit (`$028056`). `$03CE68` finds `+$D2` in `$1C`–`$1E` and takes the **`$0DD` branch** (`$03CEB4`). `$0DD` is committed the same frame through `$026A3C` (return `$02434A`). There is no `$0DA` fall, no reaction script and no `$0DC`.
- **`$0DD` is the guarding KO collapse, not a lie-down variant.** Its handler `$03DC36` loads reaction `$0D` from `$0A408A`, which plays action `$234`, and joins the shared lie-down code `$03FFBC`. `$0DB` (reaction `$0B`, action `$199`) and `$0DC` (reaction `$0C`, action `$197`) share that code (VERIFIED STATIC). So the team logic is the same as for `$0DC`, but it starts on H+1:
  - **Teammate available:** on H+1, `$027CE6` sets Y = 1 and raises the team-change request (`+$DE` bit 3, write at `$027D04`). A 60-frame timer runs, then the body parks at `$04004C`. **Incoming `$03F` at H+2** (`$024536` → `$02461A` → `$024666`): 20 frames, `$384` ×17 then `$385` ×3. It starts at the defeated fighter's X − 320 and lands on it. `$000` at H+22; the fighter obeys input at H+23 (it guarded or crouched). Four KOs: (5491, 5492, 5493, 5513), (5517, 5518, 5519, 5539), (5858, 5859, 5860, 5880) and (6165, 6166, 6167, 6187), each giving H, H+1, H+2 and H+22.
  - **Last fighter:** on H+1, `$04002A` parks the body at `$040040` with no request and no `$03F`. The live flag `$107D60` is cleared at H+2. The winner commits `$0C3` the frame after it reaches `$000`: 28 and 86 frames after the KO in the two runs, depending on what the winner was doing. The body stays visible, lying through the K.O. banner (screenshot `runs/stand2-shots`).
- **Action `$234`:** 10 steps of 4, 4, 4, 4, 10, 6, 6, 6, 6 frames, then a 15-frame last step that repeats. The fighter collapses from standing to lying. Standing and crouching guard play the same action and poses. With a teammate, the body parks at frame 60, inside the last step. On the last fighter, the game's final-KO slow motion stretches the first five steps to 10, 12, 12, 12 and 20 frames.
- **`+$D2` value `$1E`** (the third value of the `$0DD` test) was not seen. HYPOTHESIS: another guard type, such as an air guard.

### KOF 2003 · the other open paths of research 16

- **No-commit `$0DA` (VERIFIED RUNTIME, once, `runs/stand1` member 1 at 6817):** it does not apply to the guarding KO. It occurred when a CPU super killed a P1 fighter that was in the throw-victim state `$207` (`+$D8` had bits of `$2002` set). `$03CF00` wrote `$0DA` into `+$20`/`+$140` without a commit. The hold's own script went on (action `$317` to its end, then `$22B` for 13 frames) and its word list committed **`$0DB`** (action `$199`). `$0DB` raised the request on its first frame, and `$03F` followed one frame later. Throw KOs therefore need `$0DB` and the hold's script; that belongs to throws, which are out of scope.
- **Correction to research 16:** its 98-frame fall on the last fighter is the final-KO slow motion, not a longer reaction script. The first step of `$1AA` lasted 55 frames there, against 13 for the same kind of step on the earlier KOs, and the later steps match. The slow-motion cause is a HYPOTHESIS: it was seen only on round-ending KOs.

### SVC · guarding KO (VERIFIED RUNTIME, six runs, identical on 0.242 and 0.289)

| Phase (H = health below 0, round timer frozen) | Guile `$13`, Dhalsim `$14`, Chun-Li `$12`, standing and crouching |
|---|---|
| Guard before the hit | standing `$01D` → hold `$01E`; crouching `$023` → hold `$024` |
| H … H+21 (22) | handler `$02BB98`; animation stays the guard hold (`$01E`/`$024`), frozen |
| H+22 … H+37 (16) | `$02BBFC`, still the guard hold |
| H+38 … H+58 (21) | `$02BC0A`, still the guard hold, sliding back about 9 px |
| H+59 | animation **`$111`** requested at `$02BC42` (handler `$02BC54`), the guarding KO collapse. Guile and Chun-Li have 10 poses (6, 6, 6, 6, 11, 9, 6, 6, 5, then held); Dhalsim has 9 (the last held from H+115). |
| H+121 … H+123 | round end: the loser is held on the last `$111` pose (`$01AFCC`), the winner goes to `$01AFE4`/`$01AFEA` |
| H+135 | winner pose (`$150` or `$152`) |
| H+215 … H+225 | next round |

There is no blow-away (`$11B`/`$11F`/`$135`/`$139`/`$148`), unlike the hit-reaction KO of research 16 (round end H+111, winner pose H+162, next round H+263). The three fighters share the sequence frame for frame. Only the pose records differ.

### Guarding KO vs hit-reaction KO (KOF 2003)

| | Hit-reaction KO (research 16, tickets 01/02) | Guarding KO (this ticket) |
|---|---|---|
| Frame H | `$0F0`/`$0FE` for 1 frame | guard state `$02A`/`$02D` committed again, `+$D2` = `$1C`/`$1D` |
| H+1 | KO bit, `$0DA` (fall script, 47–56 frames, longer with the final-KO slow motion) | KO bit, **`$0DD`** (action `$234`) |
| Team-change request | when `$0DC` starts, after the fall | on H+1, from `$0DD` |
| Incoming `$03F` | 49–56 frames after H | **H+2** |
| Lie-down action | `$197` (`$0DC`) | `$234` (`$0DD`), a collapse that ends lying |
| Last fighter | `$0DC` parks at `$040040`; live cleared at H+2 | `$0DD` parks at `$040040` on H+1; live cleared at H+2 |
| `$03F`, `$000`, control, `$0C3` | 20 frames, `$000` at entry +20, input at +21; winner `$0C3` the frame after its `$000` | same |

### Fix contract for ticket 10

1. **The guard must be resolved as a block by the engine.** With the stock guard handlers (`$026644`, `$026732`, `$026956` for `$029`–`$02E`), the engine writes `+$D2` = `$1C`/`$1D` on a blocked hit. That value is the only thing that sends a lethal blocked hit to `$0DD`. If `+$D2` holds a hit type instead, the KO takes the `$0DA` path. A replay check should read `+$D2` on the frame before the KO.
2. **`$0DD` keeps the stock handler `$03DC36`** (already out of the guard layer since ticket 01). It must never commit `$000`. It raises the team-change request on its first frame (teammate) or parks at `$040040` (last fighter). No new handler is needed.
3. **Action `$234` must show the fighter's SVC guarding KO collapse `$111`**: 10 poses for Guile and Chun-Li, 9 for Dhalsim. `tools/kof2003/import_slot/kof_compiler.py` currently maps `$0DD` ("KO Lie-Down Alt") to SVC `$148`, which is wrong for this state. The step timing is still open. KOF `$234` runs 4, 4, 4, 4, 10, 6, 6, 6, 6 then a repeating 15. SVC `$111` runs 6, 6, 6, 6, 11, 9, 6, 6, 5 then held. Both have 10 steps, so a one-to-one pose map fits Guile and Chun-Li; Dhalsim needs one pose repeated or the last one held. Ticket 10 follows ticket 01's precedent or asks the owner.
4. **KOF 2003 timing governs.** `$0DD` starts at H+1 and `$03F` at H+2. SVC's 59-frame frozen guard pose before `$111` is not reproduced, because the spec takes team flow and timing from stock KOF 2003.
5. **What differs from tickets 01 and 02:** no `$0DA` and no `$0DC` on this path; the request comes from `$0DD` on H+1 instead of after the fall; the incoming fighter starts at H+2. `$03F` (`$384`/`$385`), the last-fighter round end and the winner's `$0C3` are unchanged and reuse ticket 01's and 02's work. The final K.O. voice of `$0DD` is `$310F`, already wired by ticket 01; this ticket did not measure sound.
6. **Thresholds for ticket 10's replay scenarios.** For each fighter, both sides, standing and crouching:
   - Teammate available: guard state at H, `$0DD` and the KO bit at H+1, `$03F` at H+2, `$000` at H+22, input at H+23.
   - Last fighter: `$0DD` parked at `$040040`, live flag 0 at H+2, winner `$0C3` the frame after its `$000`.

Not run: P2-side guarding KOs (the code is side-independent), air guard, and the guarding KO on any candidate.

_PT-BR: **Runtime:** MAME 0.289 no Windows do dono (o mesmo de `run_mame289.py`) e MAME 0.242 na VM para as execuções com depurador, com as mesmas ROMs da pesquisa 16 (hashes acima). No KOF 2003 os traces dos dois MAMEs são idênticos byte a byte. No SVC a sequência do lutador do trio é idêntica de H−5 a H+130; só o relógio do round e o que vem depois do fim do round mudam um pouco, como no ticket 01. **KOF 2003:** na defesa, o golpe fatal bloqueado é resolvido como bloqueio no estado de guarda (`$02A` em pé, `$02D` agachado), e o motor grava `+$D2` = `$1C`/`$1D`. No quadro seguinte o jogo liga o bit de KO e, por causa desse valor, escolhe **`$0DD`**, não `$0DA`. Não há queda nem `$0DC`. O `$0DD` toca a ação `$234`, o lutador desabando de pé até deitar, e usa o mesmo código do `$0DC`. Com parceiro, pede a troca já no primeiro quadro, e o parceiro entra em `$03F` em H+2 (no KO por golpe, ~50 quadros depois). Depois vem `$000` em H+22 e o controle em H+23. No último lutador, o corpo fica deitado e visível, o round acaba em H+2 e o vencedor entra em `$0C3`. Só morre quem fica com vida abaixo de 0; o dano de bloqueio que deixa a vida em 0 não mata. O caminho de `$0DA` sem commit não vale para a defesa: aparece no KO durante um arremesso (`$207`) e termina em `$0DB`. A queda de 98 quadros da pesquisa 16 no último lutador é a câmera lenta do K.O. final. **SVC:** Guile, Dhalsim e Chun-Li têm a mesma sequência, em pé ou agachados. O relógio congela, o lutador fica 59 quadros na pose de guarda (congelado, depois deslizando para trás) e então desaba com a animação `$111`. O round acaba em H+121–123, a pose de vitória vem em H+135 e o próximo round em H+215–225. **Contrato para o ticket 10:** a guarda precisa ser resolvida pelo motor como bloqueio (handlers originais de `$029`–`$02E`, que levam a `+$D2` = `$1C`/`$1D`). O `$0DD` mantém o handler original `$03DC36`, já instalado no ticket 01. A ação `$234` deve mostrar a `$111` do SVC, não a `$148` que o `kof_compiler.py` mapeia hoje; a divisão do tempo dos passos fica para o ticket 10 decidir ou perguntar ao dono. O tempo segue o KOF 2003 (`$0DD` em H+1, `$03F` em H+2), sem os 59 quadros congelados do SVC. O resto (`$03F`, fim de round, `$0C3`) é o mesmo dos tickets 01 e 02._
