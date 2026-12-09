---
title: "Received grabs from every KOF 2003 throw"
triage: ready-for-agent
status: open
touches: [rehearsal, program-rom, graphics-rom, import-tools]
---

# 13 Received grabs from every KOF 2003 throw

[Parent specification](../spec.md) · After Basic Combat

## What to build

Guile, Dhalsim and Chun-Li can be grabbed by every throw, special grab and super grab of the stock KOF 2003 fighters. Each time, they are held under the attacker's choreography and released at the intended next state. KOF 2003 rules govern the mechanics: the victim state, the victim action chosen by the thrower, step timing, position offsets, release, fall and wake-up. SVC supplies only the drawings, taken from SVC's universal throw-victim poses. The method must scale: a future SVC import gets every received grab from the same declarative table with no per-fighter choice, and each throw imported later adds one row to that table.

_PT-BR: Guile, Dhalsim e Chun-Li podem ser agarrados por todos os agarrões normais, especiais e supers dos lutadores originais do KOF 2003. Em cada caso ficam presos à coreografia do atacante e saem no estado seguinte esperado. A mecânica segue as regras do KOF 2003: estado da vítima, ação de vítima escolhida pelo atacante, tempo de cada passo, posições, soltura, queda e levantar. Do SVC vêm só os desenhos, tirados das poses universais de vítima de agarrão do SVC. O método precisa escalar: um importado futuro do SVC recebe todos os agarrões sofridos pela mesma tabela declarativa, sem escolha por lutador, e cada agarrão importado depois acrescenta uma linha nessa tabela._

## Blocked by

- [08 Knockdown, wake-up and dizzy](08-knockdown-wake-up-and-dizzy.md)

## Acceptance criteria

- [ ] Inventory: every stock KOF 2003 throw, special grab and super grab, with its thrower, input, victim state, victim action (the `$270`-`$2C4` range plus character tail states), step timing, release and next state. Measured on stock fighters, both sides, and recorded with counts.
- [ ] Each victim action is mapped to SVC universal throw-victim poses (`$178`-`$1C6` range, starting at `$1A0`). When the thrower also exists in SVC, the mapping comes from the same throw measured in SVC. When the thrower exists only in KOF 2003 (for example Ash), the owner decides the rule before any such row is filled. The table cites its evidence and refuses unverified rows.
- [ ] Red first: native replay scenarios for each fighter on both sides. The existing `grab-c`/`grab-d` scenarios (Kyo against P1, Ash against P2) are the first ones; specials and supers are added as the inventory covers them.
- [ ] Normal throws pass: the victim is held for the measured time, cannot act, follows the attacker's position offsets, is released, falls, wakes up and returns to `$000` with no lock flags left. Damage follows KOF 2003.
- [ ] Special and super grabs pass with the same checks, including grabs that end in a knockdown family already installed by ticket 08.
- [ ] Throw escape: when the victim inputs KOF 2003's throw escape in its window, both fighters separate through the stock KOF escape states and timing, with the victim's escape animation drawn from SVC's throw-escape poses, and both return to control. Grabs that stock KOF 2003 makes unescapable stay unescapable. Red first, for each fighter on both sides.
- [ ] Release safety: a KO during the grab, a time-over during the grab, and the attacker being hit while holding all release the victim to a valid state, as stock KOF 2003 does.
- [ ] Owner proof: side-by-side clips (stock KOF 2003 victim against the imported victim) for a representative throw of each choreography family, plus play in Rehearsal with player 2 on the keyboard. Clips are kept under `private/`.
- [ ] The handoff regression battery stays green, two builds give 20 identical ROM hashes, and the Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] No game data or derived assets are committed outside `private/`.
- [ ] Bug (owner, 2026-12-08): sprites turned 90° in received grabs are badly placed; some are far off their stock position.
- [x] Bug (owner, 2026-12-08): Whip's half-circle back + A put the imported fighter in an unmapped state, leaving it in `$000`/the guard handler.
- [ ] Bug (owner, 2026-12-08): the imported fighters cannot be hit by the Quick Shift attack, neither by the fighter who triggers it nor by the incoming one.
- [ ] Bug (owner, 2026-12-08): pain and button voices do not follow KOF 2003. The imported fighters shout on every button press, which KOF does not do; the decision behind it read the stock data wrongly.

_PT-BR:_

- _[ ] Inventário: todos os agarrões normais, especiais e supers dos originais do KOF 2003, com atacante, comando, estado da vítima, ação de vítima (faixa `$270`-`$2C4` mais estados de cauda de cada personagem), tempos, soltura e estado seguinte. Medido nos originais, dos dois lados, com contagens._
- _[ ] Cada ação de vítima é mapeada para as poses universais de vítima do SVC (faixa `$178`-`$1C6`, começando em `$1A0`). Quando o atacante existe no SVC, o mapeamento vem do mesmo agarrão medido no SVC. Quando ele só existe no KOF 2003 (por exemplo o Ash), o dono decide a regra antes de preencher essas linhas. A tabela cita a evidência e recusa linhas não verificadas._
- _[ ] Teste vermelho primeiro: cenários de replay nativo para cada lutador nos dois lados. Os `grab-c`/`grab-d` existentes (Kyo contra o P1, Ash contra o P2) são os primeiros; especiais e supers entram conforme o inventário avança._
- _[ ] Agarrões normais passam: a vítima fica presa pelo tempo medido, sem controle, segue as posições do atacante, é solta, cai, levanta e volta a `$000` sem travas. O dano segue o KOF 2003._
- _[ ] Agarrões especiais e supers passam nas mesmas verificações, incluindo os que terminam numa queda já instalada pelo ticket 08._
- _[ ] Escape de agarrão: quando a vítima faz o escape de agarrão do KOF 2003 na janela certa, os dois se separam pelos estados e tempos do escape original, com a animação de escape da vítima tirada das poses de escape do SVC, e os dois voltam ao controle. Agarrões que o KOF 2003 não deixa escapar continuam sem escape. Teste vermelho primeiro, para cada lutador nos dois lados._
- _[ ] Soltura segura: KO durante o agarrão, tempo esgotado durante o agarrão e atacante atingido enquanto segura sempre soltam a vítima num estado válido, como no KOF 2003 original._
- _[ ] Prova do dono: clipes lado a lado (vítima original do KOF 2003 contra a vítima importada) de um agarrão representativo de cada família de coreografia, e jogar no Ensaio com o player 2 no teclado. Clipes em `private/`._
- _[ ] Bateria de regressão do handoff verde, 20 hashes de ROM iguais em duas montagens e atalho do Ensaio reapontado conforme o passo 5 do `parallel-work.md`._
- _[ ] Nada dos jogos versionado fora de `private/`._
- _[ ] Bug (dono, 08/12/2026): sprites girados 90° nos agarrões sofridos ficam mal posicionados; alguns ficam bem longe da posição do original._
- _[x] Bug (dono, 08/12/2026): a meia-lua para trás + A da Whip levou o importado a um estado não mapeado, deixando-o em `$000`/no tratador de guarda._
- _[ ] Bug (dono, 08/12/2026): os importados não estão preparados para levar o golpe do Quick Shift, nem do lutador que o aciona nem do que entra._
- _[ ] Bug (dono, 08/12/2026): os gritos de dor e de botão não seguem o KOF 2003. Os importados gritam a cada botão apertado, o que o KOF não faz; a decisão por trás disso leu errado os dados originais._

## Starting facts / Fatos de partida

See the [2026-12-07 received-grabs comment in ticket 08](08-knockdown-wake-up-and-dizzy.md#2026-12-07--received-grabs-red-scenarios-and-the-kofsvc-throw-victim-facts): stock victim states `$17C`/`$17D` and action `$28C` for Kyo's throw, one victim action per thrower, SVC throws on A+B or C+D, universal SVC victim poses identical across the three donors, and SVC Kyo's ten victim poses matching KOF `$28C` step for step. Diagnosis scripts: `private/work/basic-combat-kd/diag/stock_throw.py`, `probe_attacker.py` and `svc_throw.py`.

_PT-BR: Ver o comentário de 07/12/2026 sobre agarrões sofridos no ticket 08: estados `$17C`/`$17D` e ação `$28C` do agarrão do Kyo, uma ação de vítima por atacante, agarrão do SVC em A+B ou C+D, poses universais de vítima iguais nos três doadores e as dez poses do Kyo no SVC casando passo a passo com `$28C`. Scripts de diagnóstico em `private/work/basic-combat-kd/diag/`._

## Comments

### 2026-12-07 — Owner decisions before implementation

- **Throwers that exist only in KOF 2003.** Their victim choreographies are correlated with the SVC throw-victim sequence that already exists for the same kind of grab. The owner expects every KOF victim choreography to have an SVC equivalent. The correlation is part of the declarative table and cites its evidence.
- **Unclear cases.** The agent decides, records each case in this ticket, and shows it in the side-by-side clips for the owner's review, instead of stopping.
- **Throw escape.** The owner added the throw-escape animation to the scope (2026-12-07).
- **Scope.** All of it in one go: normal throws, special grabs and super grabs, split across subagents where useful.

_PT-BR: Decisões do dono antes de implementar. Atacantes que só existem no KOF 2003 são correlacionados com a sequência de vítima do SVC que já existe para o mesmo tipo de agarrão; o dono espera que toda coreografia do KOF tenha equivalente no SVC, e a correlação faz parte da tabela declarativa com evidência. Casos duvidosos: o agente decide, registra aqui e mostra nos clipes lado a lado para revisão. Escape de agarrão incluído no escopo pelo dono. Escopo: tudo de uma vez (normais, especiais e supers), dividido em subagentes quando útil._

### 2026-12-07 — Method: posture palette, not per-throw rows (owner direction)

The owner asked for scalability over redundancy and a KOF-first adaptation. The table is therefore keyed by body posture, not by throw:

- **KOF side (complete).** Every step of every stock victim choreography carries a posture class, derived from the stock victim frames (inventory in `private/work/received-grabs/kof/`: 241 grabs, 188 victim states, 203 choreography actions).
- **SVC side (small).** A palette maps each posture class to one SVC universal victim pose, plus SVC's throw-escape animation. Exhaustive SVC per-attacker sweeps were stopped as redundant.
- **Compile.** Each victim step keeps KOF timing, placement and flags and draws the SVC pose of its posture. Every future SVC import gets all received grabs from the same palette.
- **Imported throws reuse it.** When the trio's own throws are imported (ticket 12 and the specials stages), each one requests an existing KOF victim state. Stock fighters already have those states, and imported fighters get them from this palette. Whoever is thrown reacts with no extra work, and later imports inherit both the KOF and the imported throws.

_PT-BR: Método: paleta de posturas, não linhas por agarrão (direção do dono). Cada passo de cada coreografia de vítima do KOF tem uma classe de postura; uma paleta pequena liga cada postura a uma pose universal de vítima do SVC, mais a animação de escape do SVC. As varreduras exaustivas do SVC por atacante foram interrompidas por redundância. A compilação mantém tempo, posição e propriedades do KOF e desenha a pose do SVC da postura. Os agarrões do próprio trio, quando importados, pedem estados de vítima do KOF já existentes: originais e importados reagem sem trabalho extra, e importações futuras herdam tudo._

### 2026-12-07 — Implementation progress (candidate `cand-grab3`)

- **Compiler.** `throw_victim_layout.py` (generated by `build_throw_victim_layout.py` from the stock program and the private inventory) installs 188 victim states with their stock handlers, 201 victim choreographies, the escape `$0D0`/`$0D1` (`$05D` drawn with SVC `$04C`, 32f) and the wire knockdown `$130`. In 1,645 victim steps, 1,621 reuse the fighter's installed reactions with KOF's flips (205 mirrored, 193 upside down), and 24 are throw-only steps drawn from SVC posture groups. Agent decisions for review: Mary `$2E4`/`$2E5` → `$19C`; Mukai/Adelheid `$324`/`$33F`/`$340` → `$1A0`; guard-crush reel `$22F` → `$182`; Yamazaki `$1C8` installs only `$2D8`/`$32B`; 11 choreographies without a strict majority take the most common timing.
- **Upside-down victims (ADR 0009 addendum).** No frame word carries bit 13. Upright copies take the unflipped offsets, because KOF turns the victim over in place. The first placement, flipped around the anchor, made the victim vanish for 12 frames of Kyo's throw.
- **Red → green (native replay, Guile/Dhalsim/Chun-Li).** On `cand-grab1`/`cand-kd-p2` all new scenarios failed; on `cand-grab2`/`cand-grab3` all pass: `grab-c`/`grab-d` both sides (Kyo `$17C`/`$17D` 72f on P1, Iori `$17E`/`$17F` 38f then `$0FA` on P2), `escape-c`/`escape-d` both sides (`$05D` 32f, no damage), Iori command grabs `cmd-grab-a-p2` (`$20A` 45+32f) and `cmd-grab-b-p2` (`$209` 36+25+6+9f), and `ko-throw-p1`/`ko-throw-p2` (KO while held → KO path → next teammate). The stock Rehearsal opponents are only Kyo and Iori, so other throwers are covered by compiler tests against the stock program.
- **Determinism.** `cand-grab3` has 20/20 identical ROM hashes across two builds (`271-pd.bin` `562fa95a…`). `Jogar-Ensaio.cmd` opens `cand-grab3`.
- **Pending.** The full regression battery is running on `cand-grab2`. Still to do: side-by-side clips for the owner, the owner's play test, two-axis code review, time-over and attacker-hit release cases, and the thrower-side escape `$0D2`/`$0D3` for when the trio gets throws (ticket 12).

_PT-BR: Progresso da implementação no `cand-grab3`: 188 estados de vítima, 201 coreografias, escape e `$130` instalados; 1.621 dos 1.645 passos reaproveitam as reações do lutador com as viradas do KOF e 24 usam poses do SVC por grupo de postura (decisões do agente listadas acima para revisão). As cópias viradas ocupam a posição do quadro sem virar (complemento da ADR 0009). Vermelho → verde nos dois lados para agarrões, escapes, agarrões especiais do Iori e KO no meio do agarrão; 20/20 hashes; `Jogar-Ensaio.cmd` abre o `cand-grab3`. Pendente: bateria completa (rodando), clipes lado a lado, teste do dono, revisão de código, soltura por tempo esgotado e por atacante atingido, e o escape do lado de quem agarra para o ticket 12._

### 2026-12-08 — Owner play test of `cand-grab3`: not approved, four bugs

The owner played `cand-grab3` and recorded four bugs (new acceptance criteria above), to be fixed in a new conversation. Starting points:

- **90° sprites.** Victim steps whose source is a horizontal or diagonal reaction frame (knockdown airborne, lying) are placed with that frame's own offsets plus KOF's flips. Stock KOF places its own frames with the step's attacker-relative command `$04`; SVC frames have other anchors, so the same `(dx, dy)` can land far away. Compare per step against the stock contact sheets (`private/work/received-grabs/kof/mame/snapruns/grabs_XX.png`) and the native proof sheets (`private/work/received-grabs/proof/`). The in-place rule for upside-down steps (ADR 0009 addendum) is one case of this anchor problem.
- **Whip half-circle back + A.** The inventory lists Whip's grabs: command grab index 4 → victim state `$206` (never seen live) and grab-hits `$204`-`$208`. Find the state the trio actually enters (probe the replay) and why it is outside the installed set; the inventory's `pending_live` list (43 entries) is where similar gaps hide.
- **Quick Shift hits.** The Quick Shift attack of the outgoing and the incoming fighter puts the victim in reaction states that are not installed. Measure them on stock fighters and install them like the other reactions.
- **Voices.** `round_fighter.sound_declaration` states that every normal speaks through the `$7100`/`$7101` swing dispatcher (rows 0 and 1 of the `$3100` tables), as decided in tickets 05 and 07. The owner reports stock KOF does not shout on every press, so re-measure when stock KOF 2003 plays attack and pain voices (which moves, which probability or condition) before changing the universal voice slots.

The regression battery on `cand-grab2` (same mechanics, before the flip fix) finished with no failures.

_PT-BR: O dono jogou o `cand-grab3` e registrou quatro bugs (novos critérios acima), a corrigir numa nova conversa. Pontos de partida: (1) sprites girados 90°: passos cuja fonte é um quadro de reação deitado ou na diagonal usam os deslocamentos do próprio quadro mais as viradas do KOF; o KOF posiciona os seus quadros pelo comando `$04`, e os quadros do SVC têm outra âncora; comparar passo a passo com as folhas originais e as do Ensaio; (2) meia-lua para trás + A da Whip: o inventário lista `$206` (nunca visto ao vivo) e `$204`-`$208`; descobrir o estado em que o trio entra e por que está fora do conjunto instalado (ver também os 43 itens de `pending_live`); (3) golpe do Quick Shift: medir nos originais os estados de reação que ele causa e instalá-los; (4) vozes: `sound_declaration` faz todo normal falar pelo despachante `$7100`/`$7101`, decisão dos tickets 05 e 07; remedir quando o KOF 2003 toca vozes de ataque e de dor antes de mudar os slots universais. A bateria de regressão no `cand-grab2` terminou sem falhas._

### 2026-12-08 — Native validation of `cand-grab4`

- Re-ran `grab-c` and `grab-d` on both sides for Guile, Dhalsim and Chun-Li. All 12 passed, including hold, release, wake-up and return to idle. The handoff run also passed all 24 escape, Iori command grab and KO cases it covered. The targeted compiler and replay tests passed 121/121. The full `import_slot` and `match` run had 905 passes, 47 skips, the same six failures reported on clean HEAD in the handoff (four voice tests and two crop adjuster tests), and two Tcl/Tk setup errors in the crop adjuster.
- The visual criterion remains open. In Kyo's `$28C`, steps 5–7 put the trio below the stock victim's position relative to Kyo. The victim sprite is partially off-screen during the impact and rebound. The same replay on `cand-grab3` keeps the trio visible in those steps, confirming a clipping regression (`private/work/received-grabs/proof-grab3-comparison/`). In Iori's command grab B, `$319` steps 2–3 keep Guile and Dhalsim higher than the stock victim. Dhalsim still draws a diagonal pose at `$220` step 0, where the stock victim lies flat. These captures show in-game placement differences even though the compiler test for its calculated bounds passes.
- The 12 native contact sheets and the two stock comparisons are in `private/work/received-grabs/proof-grab4/` (`kyo-stock-vs-trio.png` and `iori-special-stock-vs-trio.png`). The comparisons mirror the stock captures horizontally to match the native attacker's side.
- The two builds matched on all 20 ROM hashes. The program hash starts with `91c6aac7`. `Jogar-Ensaio.cmd` now launches the tested `cand-grab4`, and `cmd /c Jogar-Ensaio.cmd -Smoke` exited 0.
- The six Quick Shift replays from the handoff still report 45 frames in `$132/$337` against the current 60–100 frame expectation. Whip and the voice behavior remain open. The next placement diagnostic should compare rendered layer positions and clipping against the stock frames at the steps above before changing the alignment rule.

_PT-BR: O replay nativo repetido aprovou 12/12 agarrões normais C/D para o trio nos dois lados, da retenção ao retorno ao controle. O replay do handoff também aprovou os 24 casos que cobriu de escape, especiais do Iori e KO, e os testes direcionados passaram 121/121. A suíte completa de `import_slot` e `match` teve 905 aprovados, 47 pulados, as mesmas seis falhas apontadas pelo handoff no HEAD limpo e dois erros de inicialização de Tcl/Tk no editor de recorte. A comparação em jogo mostrou o trio abaixo da posição original nos passos 5–7 de `$28C` do Kyo, com recorte no impacto e no rebote. No mesmo replay com `cand-grab3`, o trio permanece visível nesses passos sem o mesmo recorte pela borda inferior, o que confirma a regressão de recorte. No especial B do Iori, Guile e Dhalsim ficam acima da vítima original nos passos 2–3 de `$319`; no primeiro passo de `$220`, Dhalsim ainda fica na diagonal quando a vítima original está deitada. As 12 folhas e as duas comparações estão em `private/work/received-grabs/proof-grab4/`. As duas montagens tiveram 20/20 hashes iguais. O atalho abre `cand-grab4` e passou no `-Smoke`. Os seis replays de Quick Shift registram 45 quadros, abaixo dos 60–100 esperados. Whip e vozes seguem pendentes. Para investigar o posicionamento, comparar a posição das camadas desenhadas e o recorte com os quadros originais nesses passos antes de mudar a regra de alinhamento._

### 2026-12-08 — Corrected reflected placement in `cand-grab7`

- The importer takes the nearest frame of the same orientation when one exists in the corresponding reaction. It aligns the selected drawing to the horizontal center and bottom of the stock tile bounds after reflection. The old placement omitted the stock vertical reflection. The corrected rule is shared by every fighter and victim choreography. The compiled-step test checks both coordinates within one pixel, including poses exclusive to throws.
- The same replay showed Guile, Dhalsim and Chun-Li visible through the previously clipped inverted steps of Kyo's close throw. Replaying Iori's command grab B still shows a different pose during `$319` and `$220` for Dhalsim, so full visual approval remains open. `$220` is shared with hard knockdown. It needs a pose comparison starting at the shared action before changing its placement or frames.
- Guile's close-D control replay used the existing airborne-opponent input. With calculated draw placement matched within one pixel, the engine skipped 25 of 25 measured frames when the original frame carried bit 13, and 0 of 25 with the stored copy. The rule from ADR 0009 still applies.
- The final candidate passed all 36 native grab, escape, command grab and KO replays. Two builds matched 20/20 ROM hashes (`271-pd.bin` starts `6ce7b09d`). `Jogar-Ensaio.cmd` opens `cand-grab7` and passed `-Smoke`. The candidate contains the placement fix, with the experimental Quick Shift work still pending in the checkout.
- Repeat with `python private/work/received-grabs/verify-placement.py private/work/basic-combat-kd/cand-grab7 private/work/received-grabs/proof-grab7-new`. The side-by-side captures are in `private/work/received-grabs/proof-grab7/`. The close-D A/B probe and captures are in `private/work/received-grabs/guile-close-d-cand-grab7/`.

_PT-BR: O importador usa o quadro de orientação compatível mais próximo na reação correspondente, quando ele existe. Depois alinha o desenho ao centro horizontal e à base da área de tiles do KOF já refletida. A regra vale para todos os lutadores e coreografias. O teste confere os deslocamentos gravados com tolerância de um pixel, inclusive nas poses exclusivas de agarrão. O replay confirmou que o trio fica visível nos passos invertidos do agarrão do Kyo que antes estavam recortados. No especial B do Iori ainda há diferença de pose no Dhalsim em `$319` e na ação de queda compartilhada `$220`. No teste A/B do D de perto, com a posição de desenho calculada equivalente dentro de um pixel, o motor descartou 25/25 quadros de Guile com o bit 13 ligado e 0/25 com a cópia gravada. O `cand-grab7` passou em 36/36 replays, duas montagens deram 20/20 hashes iguais e `Jogar-Ensaio.cmd -Smoke` passou. A tentativa de Quick Shift segue pendente na árvore de trabalho. As capturas e o comando de repetição estão acima._

### 2026-12-08 — Whip follow-up and Rehearsal Player 2 controls

- The controlled replay used standing Kyo and each imported fighter at the same 31.98 px starting gap. Whip used the same motion and inputs. On `cand-grab7-p2` Kyo took 23 damage in two increments, held `$205/$315` for 24 frames, fell through `$11C` and woke through `$0D7`. The imports took the first 11 damage, held for 39 frames and exited to `$0FB`. The second contact missed because the import removed both stock defensive boxes and their activation mask. With the boxes present but the mask zero, the miss persisted. Restoring both reproduced the stock damage, hold and knockdown on Guile, Dhalsim and Chun-Li on both sides in `cand-grab9`.
- The compiler preserves defensive boxes and the full activation mask per victim step from the same stock choreography used for timing. Of the 1,642 steps across 201 actions, 39 define defensive boxes and 126 use a nonzero mask. The stock fighters with the selected timing agree on the boxes and masks. The tests check those fields in the encoded output and confirm that the observed records are defensive. The audit also found 213 nonterminal steps with upper `control_a` flags, 1,444 with bit 6 of `control_b` set, and five explicit sound entries. Those fields need focused stock-versus-imported replays before changing their handling. The `control_b` difference was irrelevant to the measured Whip follow-up.
- `cand-grab9` uses the approved two-player SDL runtime from ticket 08. The private candidate builder now defaults to that runtime. The optional `Jogar-Ensaio.cmd -Whip` uses the rehearsal monitor to put Whip first on the P2 team after team selection has initialized. P2 uses 6 for coin, 2 for Start, arrows for movement, and Z/X/C/V for A/B/C/D. The shortcut passed the startup smoke check. The owner is testing physical keyboard input.
- The Whip comparison logs and contact sheet are in `private/work/received-grabs/whip-green-grab9/`. Baseline and mirrored runs are in `whip-red-grab7-late/` and `whip-mirrored-grab9/`. The same 36 grab, escape, command grab and KO replays passed. The two builds matched 20/20 ROM hashes (`271-pd.bin` starts `b2ba4fdd`). The Quick Shift experiment remains in the working tree.

_PT-BR: Mesmo comando e distância de 31,98 px contra Kyo e o trio em pé. O candidato anterior dava os primeiros 11 de dano nos importados, segurava por 39 quadros e saía para `$0FB`. O Kyo levava 23, ficava preso por 24 quadros e caía via `$11C`. O importador descartava as caixas defensivas e a máscara que as ativa. Repor só as caixas não fez o segundo contato voltar. O `cand-grab9` repõe ambos e iguala o dano, a retenção e a queda para os três dos dois lados. A regra vale para os 1.642 passos das 201 ações, com 39 passos com caixas e 126 com máscara ativa. Os originais com a mesma coreografia concordam nesses campos. A auditoria também identificou 213 passos com controles não terminais, 1.444 com o bit 6 de `control_b` e cinco passos com comando de som. Faltam comparações direcionadas para medir o efeito desses campos. O atalho abre o `cand-grab9`, com o mapa de teclado aprovado do P2 e a opção `-Whip`. Passaram 36 replays de regressão, o teste de inicialização e a comparação dos 20 hashes em duas montagens. O teste físico das teclas ficou com o dono._

### 2026-12-08 — Owner play test of `cand-grab9`

The owner approved the physical Player 2 keyboard controls. Received grabs improved substantially in play, with differences still visible in Iori's special grabs. The owner suspects a small adjustment. The report covers Iori's specials as a group. The earlier B-grab comparison at `$319` and `$220` is a starting point, with captures in `private/work/received-grabs/proof-grab7/iori-placement-ab.png`.

Start from `cand-grab9` and run Iori's A and B specials on a stock victim and on the imported trio with equivalent input, distance and posture. Compare the rendered poses and positions from contact through release and compare the state, timing and damage traces. Apply the smallest correction supported by the comparison. Verify the Iori replays, the validated Whip and normal-grab cases, and the approved Player 2 configuration before updating the Rehearsal candidate.

_PT-BR: O dono aprovou os controles físicos do P2. Os agarrões sofridos melhoraram consideravelmente em jogo e ainda apresentam diferenças nos especiais do Iori. O dono suspeita de um ajuste pequeno. O relato abrange os especiais do Iori em conjunto. A comparação anterior do especial B em `$319` e `$220` é um ponto de partida, com capturas em `private/work/received-grabs/proof-grab7/iori-placement-ab.png`._

_PT-BR: Partir do `cand-grab9` e repetir os especiais A e B do Iori contra uma vítima original e contra o trio importado, com comando, distância e postura equivalentes. Comparar as poses renderizadas e suas posições do contato à soltura, além dos estados, tempos e dano. Aplicar o menor ajuste sustentado pela comparação. Validar os replays do Iori, os casos de Whip e agarrões normais já aprovados nos replays e os controles aprovados do P2 antes de atualizar o candidato do Ensaio._
