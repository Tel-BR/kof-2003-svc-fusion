---
title: "Chun-Li's specials, aerial command attacks and stage approval"
triage: ready-for-agent
status: open
assignee:
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 03 Chun-Li's specials, aerial command attacks and stage approval

[Parent specification](../spec.md) · Delivery 4 of 4, closes the stage

## What to build

When the player enters one of Chun-Li's special commands, Chun-Li performs the SVC move: Kikoken, her charge specials by Ash's rule and every other special in her SVC inventory, aerial ones included, on both sides. In the air, Youshi Ken (diagonal jump C,C) and Yousou Kyaku (down+B stomp) work as in SVC, including first C into the stomp and the follow-ups after the stomp hits, is blocked or misses (ADR 0003). Then the whole Specials and Projectiles stage is approved with the full battery and its records for the next Import Round.

Start from ticket 02's approved candidate. Moves are Fighter Declaration rows on top of the existing patterns. The aerial command attacks come here from [Basic Combat ticket 12](../../special-ops-basic-combat/issues/12-aerial-commands-and-throws.md); her neutral-hop adjustment and wall jump stay there.

_PT-BR: Quando o jogador faz um comando de especial da Chun-Li, ela executa o golpe do SVC: Kikoken, especiais de carga pela regra do Ash e todos os outros especiais do inventário, inclusive aéreos, nos dois lados. No ar, Youshi Ken (C,C no pulo diagonal) e Yousou Kyaku (pisada com baixo+B) funcionam como no SVC, inclusive a passagem do primeiro C para a pisada e as continuações quando a pisada acerta, é defendida ou erra (ADR 0003). Depois, a etapa inteira de especiais e projéteis é aprovada com a bateria completa e os registros para a próxima rodada de importação. Partir do candidato aprovado do ticket 02. Os ataques aéreos de comando vêm do ticket 12; o ajuste do hop neutro e o salto na parede ficam lá._

## Blocked by

- [02 Dhalsim's specials, aerial command attacks and Yoga Teleport](02-dhalsim-specials-aerial-commands-and-yoga-teleport.md)

## Acceptance criteria

- [ ] **One measurement pass.** A single MAME 0.289 capture of Chun-Li, both sides, records her whole special and aerial-command inventory and every value the build needs into one private record with verification labels. Supers and the Exceed are noted only if the same capture shows them.
- [ ] **Red first:** the specials runner gains one scenario per special, strength, aerial command attack and side, generated from the declaration rows, plus Kikoken clash controls with Kyo. They fail on ticket 02's candidate.
- [ ] Each special: KOF 2003 command reading, priority and charge (Ash's rule), SVC drawings, timing, boxes and trajectory, `VERIFIED` matrix rows with requesting SVC addresses. Kikoken spawn point and anchors match SVC frame by frame on both sides, and its interaction follows stock KOF 2003.
- [ ] Youshi Ken and Yousou Kyaku: input windows, jump eligibility and priority over ordinary aerial normals; first C into the stomp; follow-ups after hit, block and whiff, all as SVC data allows (ADR 0003).
- [ ] Damage by SVC's fraction; chip, gauge and properties as stock comparable specials; Route F cues one at a time; Chun-Li always returns to a controllable state, also with the CPU.
- [ ] Owner proof: one clip sheet with every move, then the owner plays Chun-Li in Rehearsal.
- [ ] **Full tier at stage approval:** every native battery, every Route F runtime test, `idle_proof`, `intro_proof` and the full suite green; two builds with 20 identical ROM hashes. The shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] The three Fighter Declarations record the verified specials, measurements, Route F sounds and their evidence.
- [ ] A Specials Stage Playbook with the canonical sections, including corrected facts and banned shortcuts found in tickets 01–03, and a stage skill with progressive disclosure and clickable `file://` links.
- [ ] The central stage counts ledger records this stage's T/E/R/I per fighter and for shared work, summed from the tickets' Resolutions, sourced for the Shotos round.
- [ ] The Special Operations trio map records the stage as complete and links the playbook, the skill and the ledger.
- [ ] **Ground command attacks** (direction + button), added by the owner on 2026-12-10: every one Chun-Li has in SVC, measured in this ticket's capture, with KOF 2003's reader and priority and SVC drawings, timing, boxes, movement and sound, a scenario and a clip each, built as in ticket 01.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] **Uma passada de medição** da Chun-Li nos dois lados, num registro privado com rótulos de verificação._
- _[ ] **Vermelho primeiro:** um cenário por especial, força, ataque aéreo de comando e lado, mais controles de choque com o Kyo; falham no candidato do ticket 02._
- _[ ] Cada especial com leitura, prioridade e carga do KOF 2003 e golpe do SVC; Kikoken com ponto de criação e âncoras do SVC e interação pelas regras do KOF 2003._
- _[ ] Youshi Ken e Yousou Kyaku com janelas, pulos permitidos, prioridade, passagem do C para a pisada e continuações conforme a ADR 0003._
- _[ ] Dano pela fração do SVC, raspão e barra como os originais, sons pela Rota F, volta ao controle também com a CPU._
- _[ ] Prova do dono: folha de clipes e depois o Ensaio com a Chun-Li._
- _[ ] **Nível completo no aceite da etapa:** todas as baterias, testes da Rota F, `idle_proof`, `intro_proof` e suíte completa verdes; 20 hashes iguais em duas montagens; atalho reapontado conforme o passo 5._
- _[ ] As três Declarações do lutador registram os especiais, medidas, sons e evidências._
- _[ ] Roteiro da etapa de especiais e skill da etapa (com links `file://` clicáveis)._
- _[ ] Livro central de contagens com o T/E/R/I da etapa por lutador e compartilhado._
- _[ ] Mapa do trio com a etapa concluída e links para roteiro, skill e livro._
- _[ ] **Golpes de comando no chão**, acrescentados pelo dono em 10/12/2026: todos os que Chun-Li tem no SVC, feitos como no ticket 01, cada um com cenário e clipe._
- _[ ] Nada dos jogos versionado fora de `private/`._

## Comments

### 2026-12-10 — Early SVC measurement from ticket 01 (claude)

MAME 0.289, against an idle Guile: Kikoken is **half-circle back to forward** + A/C (not a charge move; the charge input gives normals), animations `$08C`/`$08D`. Damage 15 of 224 (A at 49 px) and 13 (C). Kikoken A did not reach an opponent 248 px away while C did: `HYPOTHESIS` that the weak version has a short range, a projectile shape the base does not have yet. Close heavy punch: 14 of 224.

_PT-BR: Medição antecipada no SVC: o Kikoken é meia-lua de trás para frente + A/C (não é de carga), animações `$08C`/`$08D`, dano 15 (A, de perto) e 13 (C) em 224. O fraco não alcançou o adversário a 248 px: hipótese de alcance curto, uma forma de projétil que a base ainda não tem._

### 2026-12-10 — Kikoken's vanishing effect and range (claude)

Owner (2026-12-10): each imported projectile brings its own vanishing frames from SVC; the shared impact spark stays KOF 2003's. Kikoken has its own (MAME 0.289, `VERIFIED RUNTIME`): a purple burst with a ring of particles, about 15 frames, on a hit and on a clash. It looks much like King's burst in KOF 2003; that is only a fallback if importing SVC's fails, and needs the owner's word. The short range noted above is confirmed: Kikoken A from the starting distance thins into a trail and ends short of the opponent. Capture: `private/work/special-ops-specials/measure/vanish_chunli.py`.

_PT-BR: O Kikoken tem o próprio sumiço (estouro roxo com anel, no acerto e no choque), a importar do SVC; o da King é só reserva, e depende do dono. Confirmado que o Kikoken fraco tem alcance curto: se desfaz antes de chegar ao adversário._

### 2026-12-10 — Ground command attacks in scope (claude)

Owner (2026-12-10): Chun-Li's ground command attacks belong to this ticket, besides the aerial ones. Inventory them in the same SVC capture.

_PT-BR: Os golpes de comando no chão também são deste ticket; levantar na mesma captura._

### 2026-12-11 — Two phases (ADR 0012) (claude)

This ticket runs in the two phases of [ADR 0012](../../../adr/0012-every-ticket-has-a-high-and-a-low-reasoning-phase.md). **High-reasoning phase:** the measurement pass, the inventory and every owner decision (Kikoken clash height, the Youshi Ken and Yousou Kyaku follow-ups), ending with a `Low-reasoning plan` comment here. Ticket 02's measurement tools (`private/work/special-ops-specials/measure/dhalsim/`) and its KOF 2003 reader facts are the starting point. **Low-reasoning phase:** declaration rows, red scenarios, installation, sounds, clips, the full tier, the playbook, skill and counts ledger from that plan.

_PT-BR: Este ticket roda nas duas fases da ADR 0012. **Raciocínio alto:** medição, inventário e todas as decisões do dono (altura de choque do Kikoken, continuações do Youshi Ken e do Yousou Kyaku), terminando com um comentário `Low-reasoning plan` aqui; as ferramentas de medição e os fatos do leitor do KOF do ticket 02 são o ponto de partida. **Raciocínio baixo:** linhas da declaração, cenários vermelhos, instalação, sons, clipes, nível completo, roteiro, skill e contagens, pelo plano._

### 2026-12-12 — Approved Dhalsim baseline from ticket 02 (codex)

Start from the owner-approved `private/work/special-ops-specials/cand-dhalsim-codex-flame-blast` on `impl/special-ops-specials-02` (implementation `a12d1b5`). Program SHA-256 `42f084f4120a289823b92fd3720f319340a9d0fe90ca51e10360825bd184c178`, Route F SHA-256 `0d7f57d2b8cb75b7821f7b76508859ba5896427fc67c2458d6ec6b72f42727d4`, 20/20 ROM hashes matched across two builds. The [ticket 02 resolution](02-dhalsim-specials-aerial-commands-and-yoga-teleport.md#resolution) records 104 passing Dhalsim replays, 20 passing Guile replays, and six pre-existing Yoga Fire rule failures with identical results on the prior build. Use these to distinguish regressions when running this ticket's full-stage tier. The native wait for an attached projectile's contact is already available in the compiler and runtime. This delivery did not complete any Chun-Li acceptance criteria.

_PT-BR: A base aprovada pelo dono para a Chun-Li é `cand-dhalsim-codex-flame-blast` na branch `impl/special-ops-specials-02` (implementação `a12d1b5`). A resolução do ticket 02 traz os hashes, os replays verdes e as seis falhas anteriores do Yoga Fire a comparar na bateria completa. A espera nativa pelo contato de um projétil preso ao lutador já está disponível._
