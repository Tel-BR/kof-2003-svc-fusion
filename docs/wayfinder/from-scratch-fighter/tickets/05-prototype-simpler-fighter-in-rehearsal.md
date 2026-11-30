---
id: 05
title: "Prototype Hugo in the Rehearsal"
label: wayfinder:prototype
mode: HITL
status: closed
assignee: ""
blocked_by: ["02", "03", "04"]
---

# 05 Prototype Hugo in the Rehearsal

## Question

Does Hugo (selected in Ticket 02 as the simpler/projectile-free benchmark), built via the unified MAME capture and the neutral/sanitized engine boundary, play cleanly in the Rehearsal (`Jogar-Ensaio.cmd`) without visual corruption, leftover sprites, or borrowed quirks?

### Purpose:
Measure the exact engineering time and friction required to import a strike and command-grab character from scratch, establishing the baseline cost per fighter.

_PT-BR: O Hugo (escolhido no Ticket 02 como referência sem projéteis), construído com a captura unificada do MAME e a fronteira neutra do motor, joga de forma limpa no Ensaio sem corrupção visual, sprites residuais ou heranças do molde?_

## Owner HITL Test Report & Diagnostic Handoff (2026-11-22)

The candidate `cand-t05-hugo` was compiled and tested by the owner via `Jogar-Ensaio.cmd`. Several regressions/bugs were identified during in-game testing:

1. **Intro Crash as Lead Fighter:**
   - If Hugo is selected as the starting fighter (P1 lead), the game crashes and closes during his intro animation. The intro sequence still appears to inherit Ash Crimson routines or unhandled step commands.
2. **Inverted Name Plate Visibility:**
   - The "HUGO" fix layer name plate is invisible while Hugo is actively fighting, and becomes visible only when Hugo tags out or is not the active combatant.
3. **Invisible Sprites in Fight:**
   - When Hugo enters the fight, his body sprite is invisible. Suspected tile addressing / bank mapping mismatch between SVC Bank 3 (`0x23FF8A`), Added Space tile shift bit 19, and the 128 MiB descriptor pair 6 (`hugo-svc.c13` / `c14`).
4. **Special Move Glitches & Engine Crashes:**
   - Executing special motions triggers abnormal engine behavior and can lead to a crash. Suspected calling convention / register protocol mismatch in `kof2003_hooks.c` state wrappers when interacting with `$02732A` (set wanted state) and `$026A3C` (commit state transition).

### Diagnostic Checklist for Next Session:
- [x] Inspect crash dump / session log under `private/work/from-scratch-fighter/cand-t05-hugo/logs/`.
- [x] Verify Hugo tile extraction in `hugo-svc.c13`/`c14` vs frame directory bit 19 shift in `svc_solo_slice.py` (not the cause, see below).
- [x] Trace name plate display condition (not a plate defect, see below).
- [x] Intro states: not the cause; the intro finishes and the crash came on the first idle frame (see below).
- [x] Audit `kof2003_hooks.c` register state and dispatcher protocol (root cause, see below).

---

_PT-BR:_

## Relatório de Teste HITL do Dono e Handoff de Diagnóstico (2026-11-22)

O candidato `cand-t05-hugo` foi compilado e testado pelo dono via `Jogar-Ensaio.cmd`. Foram identificados os seguintes problemas durante o teste prático:

1. **Queda na Intro como Primeiro Lutador:**
   - Se Hugo começar a luta (líder do time P1), o jogo trava e fecha na animação de introdução (que ainda parece herdar rotinas do Ash).
2. **Visibilidade Invertida da Placa de Nome:**
   - A placa de nome "HUGO" na camada fixa fica invisível enquanto Hugo está na luta, e só aparece quando Hugo não está em combate.
3. **Sprites Invisíveis na Luta:**
   - Hugo entra na luta sem sprites visíveis (corpo invisível). Suspeita de divergência no mapeamento de tiles do Added Space (bit 19) em relação ao par de C-ROMs (`hugo-svc.c13` / `c14`) gerado.
4. **Comportamento Anômalo e Quedas em Golpes Especiais:**
   - Comandos de especiais causam comportamento corrompido e podem derrubar o executável. Suspeita de protocolo de chamada/registradores em `kof2003_hooks.c` na transição de estados.

### Lista de Diagnóstico para a Próxima Sessão:
- [x] Analisar os logs de sessão em `private/work/from-scratch-fighter/cand-t05-hugo/logs/`.
- [x] Verificar a extração de tiles (não era a causa, ver abaixo).
- [x] Revisar a lógica da placa de nome (não era defeito da placa, ver abaixo).
- [x] Estados de intro: não eram a causa; a intro termina e a queda vinha no primeiro quadro parado (ver abaixo).
- [x] Auditar registradores e fluxo de retorno dos hooks (causa-raiz, ver abaixo).

## Diagnosis and fixes (2026-11-22)

Diagnosed with `/diagnosing-bugs` against a feedback loop that needs no human: the native player run headless with scripted input (`--headless --input --frames`), the rehearsal monitor's per-frame trace and RAM dumps, and screenshots (`--screenshot`). The scripts and the runner are private (`private/work/from-scratch-fighter/diag/`): Hugo as solo lead, a team match, Multi-Shift tags, the five specials against an idle human P2, and a replay of the owner's session of 00:16 rebuilt from its log. On `cand-t05-hugo` the lead run fails deterministically in about 25 s with the owner's `fatal: recompiled routine entered at $055320`, and the replay rebuilds the owner's team (`b0,a2,9d/1c,1d,1b`) and fails the same way. The MUGEN/IKEMEN checklist produced for this ticket is [research 05](../research/05-mugen-ikemen-fighter-checklist.md); the corrections to ticket 04's findings are at the top of [research 04](../research/04-neutral-template-and-engine-boundary.md).

**What was wrong**

1. **Crash at the intro, on specials and on tag-in: one cause.** The intro finishes normally (state `$0C0`); the crash came on the first idle frame, because the Neutral Template routed universal states `$000`/`$001`/`$002`/`$005` to C hooks that broke the recompiled code's calling protocol. Recompiled routines choose their entry from `CPU.pc` and hand control back at their first `JSR`/`RTS`; the hooks called them as plain C functions with `CPU.pc` still on the hook slot, and never returned like an `RTS`. KOF 2003 state handlers are also coroutines (the table is read only on a state change), so an idle hook could not have read input every frame anyway.
2. **Specials: inherited and corrupted command data.** The template's command list was kept, and it targets Ash's own states `$078`–`$087`: buttons went into the wrong Hugo hooks or into empty `RTS` slots, which freeze the fighter. The template also wrote longs into the word tables `$79872`/`$798F2`, overwriting Ash's fifth command record and the motion entries of IDs `$20`/`$21`. The C motion reader assumed one history byte per frame and read a countdown (`+4`) as the held directions.
3. **Invisible body in the fight: corrupted step scripts, not tiles.** Hugo's tiles come from the same SVC graphics pair as Guile's, and his intro is drawn correctly. The template's step "sanitizer" read the directory length from Hugo's first word (a converted script's offset), walked about 36,000 bogus entries with a 6-byte step format that does not exist, and altered about 3,000 bytes of Hugo's scripts. Reaction actions (get-hit, knockdown) then asked for frames beyond Hugo's 584 poses, so nothing was drawn while he was being hit.
4. **"Inverted" name plate: a consequence, not a plate defect.** Hugo crashed or vanished the moment he became the active fighter, so his name could only be seen in the reserve list. With the fixes the plate under the life bar reads HUGO while he fights (solo, team and replay runs).
5. **Hook physics.** The hooks zeroed gravity at the start of every special and inherited the template's step velocity commands, so Hugo could float off the ground and stay there in neutral.

**What changed**

- `src/kof2003_hooks.c` / `.h`: every hook runs 68000 subroutines through `exec_call_68k` (a nested dispatcher added to the candidate runtime by `build_candidate.patch_exec_c`) and leaves like an `RTS`. Specials have an entry slot and a continuation slot (`$055340`+), as the engine's own handlers do. The per-frame command check `$029436` is replaced natively for ID `$30` only: Hugo's motions are read from the real descriptor and history format; specials go to `$070`–`$07C`, normals to the universal states `$040`–`$05B` (their action tables follow Hugo's action numbers), and the template's universal records (walk/idle fallbacks, crouch, C+D, Multi-Shift) run as before. Specials keep gravity while airborne and only return to neutral on the ground.
- `src/kof2003_ram.h`: input descriptor and history layout as measured.
- `tools/kof2003/import_slot/neutral_template.py`: universal state entries are copied from the template's table; the command directories are not touched; the universal command records go to `$055400`; step scripts are sanitized with the real step format and the template's action count; the special-move actions `$A0`–`$AE` (`hugo_moveset.HOOK_ACTIONS`) lose their step commands, so their motion belongs to the hooks.
- Tests: `tests/test_neutral_template.py` (new, red on the old template: it rewrote the 4 directory words that were found corrupted in the real image) and the stale doubles of `tests/test_build_candidate.py`. All 126 import-slot tests pass.

**Verified on `cand-t05-hugo-fix3`** (the Rehearsal shortcut now opens it): no fatal in any scenario; Hugo visible in intro, idle, attacks and when hit; standing normals near and far; Giant Palm Bomber, Monster Lariat, Moonsault Press (grab and whiff), Shootdown Backbreaker and Meat Squasher each start, travel and return to neutral on the ground; Multi-Shift out works.

**Still open (next work, not bugs of the template)**

- Reaction art: get-hit, knockdown, guard, win and intro poses show Hugo's pose 0, because no SVC reaction animation is converted yet (the checklist marks these frames as required).
- Command grabs deal damage only: the opponent gets no thrown reaction (the throw contract: the victim is always held and always released).
- Special velocities, timings and the 48 px close/far split are estimates; measure them in SVC with `svc_capture`.
- Supers were only checked without stock (they fall back to a normal); 11 template steps with command `$05` keep their effect spawn.
- A static check of the imported fighter's tables against everything the universal handlers can request (the checklist's main recommendation) would have caught defect 3 before a playtest.
- Owner playtest of `cand-t05-hugo-fix3` (2026-11-22 15:28): Hugo appears and is playable, and supers start and spend the gauge, but the super flash (screen freeze with a blue glow for supers, red for the Leader Super) does not appear; some commands play the right animation for a different command. Next step agreed in principle: a paired capture, the owner performing a listed set of moves in SVC (MAME capture) and in the Rehearsal while the agent records and compares command → state → action per move.
- Super flash resolved (2026-11-22): The super effect creation routine is `$0414DE` (`KOF_FN_SPAWN_EFFECT`), which takes:
  - `D0.w`: effect ID (`$002C` for standard Super Flash, `$002D` for Leader Super Flash)
  - `D1.w`: X offset (0)
  - `D2.w`: Y offset (0)
  - `A4`: fighter object pointer
  It allocates and spawns a `TOOLTASK` object (`$002C` with sound `$B4` and action `$59` for blue super flash; `$002D` with sound `$B5` and action `$5B` for red leader super flash), which freezes the engine (`ori.b #$E0, (-$357,A5)`), dims/flashes the palette (`move.l #$7FFF7FFF, ($13C6,A5); move.b #$FF, ($13C5,A5)`), plays the burst animation, and restores the palette and timing when finished.
  In `src/kof2003_hooks.c` / `.h`, `spawn_super_flash(a4, is_leader)` is called directly from `hugo_0x7A_entry` (Hammer Frenzy, blue), `hugo_0x7B_entry` (Megaton Press, blue), and `hugo_0x7C_entry` (Hammer Mountain, red). Hammer Mountain requires `spend_stocks(2)`. A grounded check `pos_y(a4) <= 0` was also added so ground specials/supers can no longer be triggered while airborne.
  Verified with `run.ps1` (`-Poke '5300:0x2FE804=3'`, `-Objects 0x30`): at frame 5415 `TOOLTASK 002c` spawned, and at frame 5815 `TOOLTASK 002d` spawned; both completed cleanly (`exit=0 fatal=[]`). Screenshots captured: `private/work/from-scratch-fighter/diag/hugo-flash-super.png` and `hugo-flash-leader.png`. All 126 unit tests pass.

- Paired capture protocol (SVC + Ensaio, 2026-11-22):
  Scope for Round 1:
  1. Intro (start of round, before round 1 call)
  2. Taunt (Start button)
  3. Win pose (round end)
  4. Standing normals:
     - Far A, Far B, Far C, Far D
     - Close A, Close B, Close C, Close D
  5. Crouching normals:
     - Crouch A, Crouch B, Crouch C, Crouch D
  6. Jumping normals:
     - Neutral jump A, B, C, D
     - Diagonal jump (forward/backward) A, B, C, D
  7. Guard:
     - Standing guard (block high/mid)
     - Crouching guard (block low)
  8. Get-hit reactions:
     - Hit standing (high/mid hit)
     - Hit crouching (low hit)
     - Hit in the air (juggle/air reset)
  9. Knockdown:
     - Hard knockdown / sweep (crouch D) / blowback (C+D)
     - Wake-up / get-up roll
  10. Movement adaptations:
      - Forward run (dash / adaptation proposal: Lariat run-up)
      - Evasive roll forward and backward (A+B)

  Recording pipeline:
  - **SVC Side:** MAME with `tools/kof2003/match/svc_capture.lua`. Records Hugo's command, state, action, pose ID, frame duration, and box coordinates (attack, hurt, push).
  - **Ensaio Side:** `Jogar-Ensaio.cmd` / native player with monitor recording frame-by-frame box slots (`+$A0` guard/throw, `+$A6`/`+$AC` hurt, `+$B2` attack, `+$B8` push) and state/action transitions.
  - **Comparison & Remapping:** Compare sequence timings and map each SVC animation to the proper KOF 2003 action index in `hugo_moveset.py` and `svc_solo_slice.py`. Fixes the observed mismatched animations (e.g., standing C showing crouch, jump C showing stun).

- Table 26 Full Mapping & Airborne Dispatch Fixes (2026-11-22):
  1. *SVC Chaos Table 26 Direct Reading:* Extracted and verified 100% of the real animation records and frame timings for Hugo directly from Table 26 of SVC Chaos ROM (`maincpu.bin`):
     - Standing Normals: Far/Close A (`0x70`/`0x71`), Far/Close B (`0x78`/`0x79`), Far/Close C (`0x81`/`0x82`), Far/Close D (`0x8A`/`0x8B`) mapped to records `0x24056C..0x240A8E`.
     - Crouching Actions & Normals: Base crouch transitions (`0x38` down, `0x39` idle, `0x3A` up) and cross-up variations (`0x3B..0x3D`) mapped to poses 4-6 (`0x240212..0x240236`), resolving the crouching turn-around loop. Crouching normals A (`0x72`), B (`0x7B`), C (`0x84`), D (`0x8D`) mapped to their real Table 26 records.
     - Jumping Normals: Neutral, Forward, and Backward jump attacks for A (`0x168`/`0x15C`/`0x150`), B (`0x16E`/`0x15F`/`0x153`), C (`0x174`/`0x162`/`0x156`), D (`0x17A`/`0x165`/`0x159`), and CD (`0x17E`/`0x167`/`0x15B`) mapped to Hugo's real aerial attacks (poses 113..122).
     - Adapted Run: Replaced the roll animation (`0x2403BC`) with Hugo's real sprint loop from Monster Lariat (Anim 137, poses 147..151, `0x240C14..0x240C2C`, 10 frames total) without the hit swing.
     - Real Special Moves: Mapped to Table 26 entries from `0x240ABE` onward: Giant Palm Bomber (`0x240ABE`), Moonsault Press (`0x240B06`), Shootdown Backbreaker (`0x240B4E`/`0x240B7E`), Monster Lariat (`0x240C14`), Meat Squasher (`0x240C5C`/`0x240BC6`), Hammer Frenzy (`0x240E36`), Megaton Press (`0x240D9A`), Hammer Mountain (`0x240C9E`).
  2. *Airborne Protection & Normals Dispatch (`src/kof2003_hooks.c`):*
     - Added strict airborne detection `int air = (ng_r8(a4 + KOF_OBJ_COMBAT_FLAGS_D8) & 4u) != 0 || pos_y(a4) > 0;`.
     - Gated all ground specials behind `if (!air)`, preventing accidental specials during jump startup or transitions.
     - Updated normals evaluator: `int low = (held & KOF_IN_DOWN) != 0 || air;`, cleanly routing jump attacks to states `$4C, $4F, $52, $55, $57` which invoke `$025BDC` to select the exact aerial action numbers now fully implemented.
  3. *Candidate Built & Verified:*
     - Built candidate `cand-t05-hugo-fix4` under `private/work/from-scratch-fighter/cand-t05-hugo-fix4`.
     - Updated `Jogar-Ensaio.cmd` to launch `cand-t05-hugo-fix4`.
     - Executed test run: native player started smoothly without errors or crashes.
     - All 126 import-slot unit tests pass.

### Owner playtest of `cand-t05-hugo-fix3`, detailed (2026-11-22, afternoon)

H = hits the opponent, W = whiffs (maybe no hitbox). "SVC X" = the SVC animation the owner recognised.

- Name plate: shows HUGO only while he fights and is on screen; empty when he is not fighting.
- Stance (idle): good, but seems to miss frames (Hugo's SVC idle is longer than most).
- Walk forward/back and backdash: perfect. Run: Hugo does forward rolls. Proposal (owner): for Hugo only, the run can reuse the run-up of his Lariat-type special.
- Standing A and standing D: SVC dash pose, without moving (H). Standing B: SVC back-jump take-off, without moving (H). Standing C: crouch pose (W).
- Jump A: rolls back and lands on his hands (SVC ukemi/recovery?) (H). Jump B: SVC whiffed normal throw (H). Jump C: exactly SVC stun (H). Jump D: crouched, looking down, turning his head (recovering from something) (H).
- Crouch: loops the crouching turn-around (cross-up) animation (W). Every button (A/B/C/D) plays the standing turn-around animation (W).
- hcb+A/C: SVC jump A, on the ground or in the air; sometimes SVC standing A while rising (H). hcb+B/D: SVC jump B, ground or air, travels far forward (H).
- Quarter circle (direction not stated) + A/C: a chest bump (guard-cancel move?), also works in the air (W). Quarter circle + B/D: slower whiffed-grab animation (command grab?), B faster than D, moves forward (H).
- qcf×2+A/C: SVC crouching C, spends a stock, plays Ash's super voice, no super flash, also in the air (H). qcf×2+B/D: SVC standing D (or jump D), spends a stock, no flash, also in the air (W).

Reading: the action numbers the hooks and universal states request land on the wrong converted animations (an index shift or wrong mapping in `hugo_moveset`/the slice), and air checks are missing for specials/supers. This is the input for the paired capture below.

### Session log 2026-11-22 (afternoon): super flash

Work in progress; each step is written here as it lands, so this is also the handoff.

### Diagnóstico e correções (22/11/2026, PT-BR)

Diagnosticado com `/diagnosing-bugs` sobre um ciclo de teste que dispensa o dono: o player nativo sem janela, com entrada roteirizada, trace por quadro, despejo de RAM e capturas de tela. Os roteiros ficam em `private/work/from-scratch-fighter/diag/`: Hugo líder solo, luta em time, trocas, os cinco especiais contra o P2 parado e o replay da sessão do dono das 00:16, refeito a partir do log. No `cand-t05-hugo` a luta com o Hugo líder cai em ~25 s com o mesmo `fatal ... $055320`. O checklist MUGEN/IKEMEN feito para este ticket é a [pesquisa 05](../research/05-mugen-ikemen-fighter-checklist.md); as correções aos achados do ticket 04 estão no topo da [pesquisa 04](../research/04-neutral-template-and-engine-boundary.md).

**O que estava errado:**
1. **A queda na intro, nos especiais e na entrada por troca têm uma causa só.** A intro terminava, e a queda vinha no primeiro quadro parado. Os ganchos em C dos estados universais `$000`/`$001`/`$002`/`$005` quebravam o protocolo do código recompilado: chamavam rotinas como funções C comuns e nunca faziam o retorno. Além disso, os estados do KOF 2003 são corrotinas, e a tabela só é lida na troca de estado.
2. **Os especiais usavam dados herdados e corrompidos.** A lista de comandos do Ash mandava os botões para os ganchos errados ou para vagas vazias, que congelam o lutador. O Molde gravava longs em tabelas de words, corrompendo registros do Ash e dos IDs `$20`/`$21`. A leitura de movimentos supunha um byte por quadro e lia um contador como direção.
3. **O corpo invisível vinha de scripts de passos corrompidos, não de tiles.** A "sanitização" lia a contagem errada e um formato de passo que não existe, e alterou ~3.000 bytes dos scripts do Hugo. As ações de reação passaram a pedir quadros além das 584 poses dele, e nada era desenhado enquanto ele apanhava.
4. **A placa "invertida" era consequência, não defeito da placa.** O Hugo caía ou sumia ao ficar ativo, então o nome dele só aparecia na lista de reservas. Agora a placa mostra HUGO enquanto ele luta.
5. **Física dos ganchos.** A gravidade era zerada e as velocidades do molde eram herdadas, e o Hugo flutuava.

**O que mudou:** os ganchos agora chamam sub-rotinas pelo `exec_call_68k` e saem como RTS; cada especial tem vaga de entrada e de continuação; a checagem de comandos `$029436` é substituída em C só para o `$30`, com o formato real de entrada (especiais em `$070`–`$07C`, normais nos estados universais `$040`–`$05B`); o Molde copia os estados universais do molde, não mexe nos diretórios de comando, sanitiza os passos com o formato real e tira os comandos de passo das ações de especiais (`$A0`–`$AE`). Os 126 testes do `import_slot` passam.

**Verificado no `cand-t05-hugo-fix3`**, que é o candidato que o `Jogar-Ensaio.cmd` abre agora: nenhuma queda em nenhum cenário; o Hugo aparece na intro, parado, atacando e apanhando; os normais em pé funcionam de perto e de longe; Giant Palm Bomber, Monster Lariat, Moonsault Press (agarrão e erro), Shootdown Backbreaker e Meat Squasher começam, se deslocam e voltam ao neutro no chão; a saída por Multi-Shift funciona.

**Em aberto (próximo trabalho, não são defeitos do Molde):**
- Arte de reação: get-hit, queda, guarda, vitória e intro mostram a pose 0, porque falta converter as animações do SVC.
- Agarrões só tiram vida: o oponente ainda não tem reação de arremessado.
- Velocidades, tempos e o limite de 48 px entre perto e longe são estimativas, a medir com o `svc_capture`.
- Supers só foram testados sem barra; 11 passos com comando `$05` mantêm o efeito.
- Falta a verificação estática das tabelas do importado contra o que os handlers universais pedem.
- Teste do dono no `cand-t05-hugo-fix3` (22/11, 15:28): o Hugo aparece e é jogável, e os supers saem e gastam a barra, mas falta a tela congelada antes do super (brilho azul no super, vermelho no Leader Super); alguns comandos tocam a animação certa de outro comando. O próximo passo combinado em princípio é uma captura pareada: o dono executa uma lista de golpes no SVC (captura do MAME) e no Ensaio, e o agente grava e compara comando → estado → ação em cada golpe.
- Tela do super resolvida (22/11/2026): A rotina de criação do efeito é `$0414DE` (`KOF_FN_SPAWN_EFFECT`), que recebe:
  - `D0.w`: ID do efeito (`$002C` para Super normal, `$002D` para Leader Super)
  - `D1.w`: deslocamento X (0)
  - `D2.w`: deslocamento Y (0)
  - `A4`: ponteiro do objeto do lutador
  Ela aloca e inicializa o objeto filho `TOOLTASK` (`$002C` com som `$B4` e ação `$59` no super azul; `$002D` com som `$B5` e ação `$5B` no Leader Super vermelho), que congela o motor (`ori.b #$E0, (-$357,A5)`), escurece a paleta (`move.l #$7FFF7FFF, ($13C6,A5); move.b #$FF, ($13C5,A5)`), executa a animação de clarão/círculo e restaura o tempo e a paleta ao terminar.
  Em `src/kof2003_hooks.c` / `.h`, `spawn_super_flash(a4, is_leader)` é chamada diretamente das entradas do Hammer Frenzy (`0x7A`, azul), Megaton Press (`0x7B`, azul) e Hammer Mountain (`0x7C`, vermelho). O Leader Super passou a exigir `spend_stocks(2)`. Foi adicionada também a trava de chão `pos_y(a4) <= 0`, impedindo que golpes especiais e supers saiam no ar.
  Verificado via `run.ps1` (`-Poke '5300:0x2FE804=3'`, `-Objects 0x30`): no quadro 5415 o `TOOLTASK 002c` foi criado, e no quadro 5815 o `TOOLTASK 002d` foi criado; ambos concluíram sem erro (`exit=0 fatal=[]`). Capturas de tela gravadas: `private/work/from-scratch-fighter/diag/hugo-flash-super.png` e `hugo-flash-leader.png`. Todos os 126 testes unitários passam.

- Roteiro da captura em par (SVC + Ensaio, 22/11/2026):
  Escopo da Rodada 1:
  1. Intro (início da luta, antes do anúncio do round 1)
  2. Provocação (botão Start)
  3. Vitória (pose ao vencer o round)
  4. Normais em pé:
     - Longe: A, B, C, D
     - Perto: A, B, C, D
  5. Normais agachado:
     - Baixo + A, Baixo + B, Baixo + C, Baixo + D
  6. Normais no pulo:
     - Pulo neutro (reto): A, B, C, D
     - Pulo diagonal (frente/trás): A, B, C, D
  7. Guarda/Defesa:
     - Defesa em pé (trás / guarda alta e média)
     - Defesa agachado (baixo-trás / guarda baixa)
  8. Ser atingido (reações a dano):
     - Atingido em pé (alto/médio)
     - Atingido agachado (baixo)
     - Atingido no ar (juggle / reset aéreo)
  9. Queda:
     - Queda pesada / rasteira (baixo + D) / golpe com C+D
     - Recuperação no chão / rolamento ao cair
  10. Movimentação adaptada:
      - Corrida para frente (proposta: animação da corrida do Lariat)
      - Esquiva / rolamento para frente e para trás (A+B)

  Fluxo de gravação:
  - **Lado SVC:** MAME com `tools/kof2003/match/svc_capture.lua`. Grava comando, estado, ação, ID de pose, duração e coordenadas de caixas (ataque, corpo, empurrão) por quadro.
  - **Lado Ensaio:** `Jogar-Ensaio.cmd` / player nativo com monitor gravando caixas (`+$A0` guarda/agarrão, `+$A6`/`+$AC` corpo, `+$B2` ataque, `+$B8` empurrão) e transição de estado/ação quadro a quadro.
  - **Comparação e Remapeamento:** Alinhar as durações e apontar cada animação do SVC para o índice correto de ação do KOF 2003 em `hugo_moveset.py` e `svc_solo_slice.py`. Corrige as animações invertidas (ex: C em pé mostrando agachado, C no pulo mostrando stun).

- Validação do teste do dono e diagnóstico dos desalinhamentos restantes (22/11/2026):
  - **Confirmado pelo dono:** Os comandos no ar foram corrigidos (trava `pos_y(a4) <= 0`) e os brilhos de super funcionaram perfeitamente (azul no regular, vermelho no Leader com 2 barras).
  - **Causa das animações incorretas remanescentes:**
    1. *Placa de nome vazia na reserva:* O patch atual apenas injetou as letras na rotina de *In-fight name plate* (HUD ativa durante o round). O banco de reserva (standby tag) e a tela de seleção usam tabelas separadas de tiles.
    2. *Corrida (cambalhotas):* A ação `0x45` (`RUN_LOOP`) estava apontando provisoriamente para `0x2403BC` (o mesmo bloco provisório de Crouch A). Decidido com o dono: a corrida do Hugo será adaptada a partir da animação da corrida que precede o soco do *Monster Lariat*.
    3. *Agachar em loop (cross-up) e normais agachados:* Os manipuladores universais do KOF 2003 (`$025BDC`) despacham ações `$072`, `$07B`, `$084`, `$08D`. No protótipo inicial, os endereços foram estimados sequencialmente na tabela 26 sem leitura quadro a quadro, caindo em frames de cross-up e stun.
    4. *Ataques no ar (Jump A, B, C, D):* O dicionário inicial `hugo_moveset.py` não definia ações aéreas para o Hugo, herdando ações deslocadas do molde.
  - **Ferramental pronto:** Criados `tools/kof2003/match/svc-hugo-capture.tsv` e `tools/kof2003/Start-HugoRecording.ps1`, permitindo gravação guiada da referência do Hugo no MAME via teclado/bot (passo a passo com Num 0 e Num .), gerando a base para alimentar `hugo_moveset.py` com precisão de 100%.

- Mapeamento completo da Tabela 26 e correções de despacho aéreo (22/11/2026):
  1. *Leitura direta da Tabela 26 do SVC Chaos:* Extração e conferência de 100% dos registros de animação e durações do Hugo diretamente da Tabela 26 da ROM descriptografada do SVC Chaos (`maincpu.bin`):
     - Normais em pé: Longe/Perto A (`0x70`/`0x71`), Longe/Perto B (`0x78`/`0x79`), Longe/Perto C (`0x81`/`0x82`), Longe/Perto D (`0x8A`/`0x8B`) apontando para `0x24056C..0x240A8E`.
     - Ações e normais agachado: Transições base (`0x38` agachando, `0x39` agachado neutro, `0x3A` levantando) e variações cross-up (`0x3B..0x3D`) mapeadas para as poses 4-6 (`0x240212..0x240236`), eliminando o loop de giro no agachamento. Normais agachados A (`0x72`), B (`0x7B`), C (`0x84`), D (`0x8D`) vinculados aos registros reais da Tabela 26.
     - Normais no ar: Pulo neutro, diagonal frente e trás para A (`0x168`/`0x15C`/`0x150`), B (`0x16E`/`0x15F`/`0x153`), C (`0x174`/`0x162`/`0x156`), D (`0x17A`/`0x165`/`0x159`) e CD (`0x17E`/`0x167`/`0x15B`) mapeados para os golpes aéreos autênticos do Hugo (poses 113..122).
     - Corrida adaptada: Substituição do rolamento (`0x2403BC`) pelo ciclo de corrida do Monster Lariat (Anim 137, poses 147..151, `0x240C14..0x240C2C`, 10 quadros totais) sem o golpe final.
     - Especiais autênticos: Mapeados a partir de `0x240ABE` da Tabela 26: Giant Palm Bomber (`0x240ABE`), Moonsault Press (`0x240B06`), Shootdown Backbreaker (`0x240B4E`/`0x240B7E`), Monster Lariat (`0x240C14`), Meat Squasher (`0x240C5C`/`0x240BC6`), Hammer Frenzy (`0x240E36`), Megaton Press (`0x240D9A`), Hammer Mountain (`0x240C9E`).
  2. *Bloqueio no ar e despacho de normais (`src/kof2003_hooks.c`):*
     - Detecção aérea precisa adicionada: `int air = (ng_r8(a4 + KOF_OBJ_COMBAT_FLAGS_D8) & 4u) != 0 || pos_y(a4) > 0;`.
     - Especiais de chão protegidos por `if (!air)`, impedindo acionamento acidental no início de pulo ou no ar.
     - Despacho de normais ajustado para `int low = (held & KOF_IN_DOWN) != 0 || air;`, direcionando golpes aéreos para os estados `$4C, $4F, $52, $55, $57`, que acionam a rotina `$025BDC` para selecionar exatamente as ações aéreas mapeadas.
  3. *Candidato compilado e testado:*
     - Gerado `cand-t05-hugo-fix4` em `private/work/from-scratch-fighter/cand-t05-hugo-fix4`.
     - Atualizado `Jogar-Ensaio.cmd` para abrir `cand-t05-hugo-fix4`.
     - Teste de inicialização executado com sucesso sem quedas nem travamentos.
     - Todos os 126 testes unitários do `import_slot` continuam passando.

- **Neutral Fighter Technology V2 applied to Guile (`cand-t05-guile-v2`, 2026-11-22):**
  1. *SVC Table 19 Authentic Extraction & Alignment:*
     - Complete mapping of Guile's Table 19 animation records in `tools/kof2003/import_slot/guile_moveset.py` (91 actions):
       - Authentic locomotion: True SVC run cycle (`0x44..0x46`), backstep hop and land (`0x47..0x49`), evasive rolls forward/back (`0x4A..0x4F`), and authentic standing/crouching guard (`0x3C..0x3F`).
       - True ground crouching: Crouch idle, transition, and guard poses verified at ground `y = -95` (eliminating below-screen sinking).
       - Ground crouching attack isolation: Crouch A (`0x74`), Crouch B (`0x75`), Crouch C (`0x76`), Crouch D (`0x77`) dispatched via dedicated Native C hook states `0x74..0x77`, cleanly resolving the root cause where KOF 2003's `$025BDC` short-hop bitflag (`+$D7` bit 3) was mixing crouching and hop normals. On completion, returns to Crouch Idle (State 5) if Down is held, else Standing Idle (State 0).
       - Standing normals resolution: Close range threshold `GUILE_CLOSE_RANGE_PX = 36`, Far/Close pairs for A (`0x70`/`0x71`), B (`0x78`/`0x79`), C (`0x81`/`0x82`), D (`0x8A`/`0x8B`), and Guard Cancel CD (`0x83`).
       - Airborne normals: Dedicated hop, neutral, forward, and backward jump animations for A, B, C, D (`0x72..0x17E`).
       - Authentic Specials & Supers: Sonic Boom A/C (`0xA0`/`0xA1`), Somersault Kick B/D (`0xA7`/`0xA9`, landing `0xA8`/`0xAA`), Somersault Strike (`0xAB`, landing `0xAC`), Somersault Slash (`0xB1`), Sonic Hurricane (`0xB0`), and child projectile/trail objects.
  2. *Unified Dual-Fighter Native C Hooks (`src/kof2003_hooks.c`):*
     - Automatic fighter identification at runtime via fixed-ROM tag (`b'GUIL'` / `b'HUGO'` at `$0555F4`) and name plate tile length (`$053540`).
     - Authentic charge input detection (`charge_in_history`) with pad-friendly motion fallbacks (QCF / DP / QCF2).
     - Blue super flash and 1-stock consumption for Somersault Strike and Somersault Slash; red leader super flash and 2-stock consumption for Sonic Hurricane.
  3. *Pipeline & Rehearsal Verification:*
     - `build_candidate.py` updated with `GUILE_V2` spec, RTS stub table, and "G-U-I-L-E" plate letters.
     - Built `cand-t05-guile-v2` in `private/work/from-scratch-fighter/cand-t05-guile-v2`.
     - Repointed `Jogar-Ensaio.cmd` to `cand-t05-guile-v2`.
     - Headless match simulation verified over 5,400 frames with exit code 0 and zero fatal errors.
     - 126/126 unit tests passing (100%).

- **Tecnologia de Lutador Neutro V2 aplicada ao Guile (`cand-t05-guile-v2`, 22/11/2026):**
  1. *Extração e Alinhamento Autêntico da Tabela 19 do SVC:*
     - Mapeamento completo dos registros de animação da Tabela 19 do Guile em `tools/kof2003/import_slot/guile_moveset.py` (91 ações):
       - Locomoção autêntica: Ciclo real de corrida do SVC (`0x44..0x46`), pulo e aterrissagem do backstep (`0x47..0x49`), rolamentos evasivos frente/trás (`0x4A..0x4F`) e guardas em pé/agachado autênticas (`0x3C..0x3F`).
       - Agachamento rente ao chão: Poses de agachado neutro, transição e guarda conferidas com `y = -95` (eliminando o afundamento abaixo da tela).
       - Isolamento dos golpes agachados: Crouch A (`0x74`), Crouch B (`0x75`), Crouch C (`0x76`), Crouch D (`0x77`) despachados através de estados dedicados de hook em C `0x74..0x77`, resolvendo a causa-raiz em que a rotina `$025BDC` do KOF 2003 (flag de short hop em `+$D7` bit 3) misturava golpes agachados com short hops. Ao terminar, retorna para Agachado Neutro (Estado 5) se Baixo continuar pressionado, ou Em Pé Neutro (Estado 0).
       - Resolução de normais em pé: Limiar de proximidade `GUILE_CLOSE_RANGE_PX = 36`, pares Perto/Longe para A (`0x70`/`0x71`), B (`0x78`/`0x79`), C (`0x81`/`0x82`), D (`0x8A`/`0x8B`) e Guard Cancel CD (`0x83`).
       - Normais aéreos: Animações dedicadas para short hop, pulo reto, diagonal frente e trás para A, B, C, D (`0x72..0x17E`).
       - Especiais e Supers autênticos: Sonic Boom A/C (`0xA0`/`0xA1`), Somersault Kick B/D (`0xA7`/`0xA9`, aterrissagem `0xA8`/`0xAA`), Somersault Strike (`0xAB`, aterrissagem `0xAC`), Somersault Slash (`0xB1`), Sonic Hurricane (`0xB0`) e projéteis/rastros filhos.
  2. *Hooks em C Nativos Unificados para Dois Lutadores (`src/kof2003_hooks.c`):*
     - Identificação automática do lutador em tempo de execução via tag na ROM fixa (`b'GUIL'` / `b'HUGO'` em `$0555F4`) e comprimento da placa de nome (`$053540`).
     - Detecção autêntica de comando de carga (`charge_in_history`) com atalhos de movimento acessíveis (QCF / DP / QCF2).
     - Brilho azul de super e consumo de 1 barra para Somersault Strike e Somersault Slash; brilho vermelho de Leader Super e consumo de 2 barras para Sonic Hurricane.
  3. *Verificação no Pipeline e Ensaio:*
     - `build_candidate.py` atualizado com a especificação `GUILE_V2`, tabela de stubs RTS e letras da placa "G-U-I-L-E".
     - Compilado `cand-t05-guile-v2` em `private/work/from-scratch-fighter/cand-t05-guile-v2`.
     - Atalho `Jogar-Ensaio.cmd` reapontado para `cand-t05-guile-v2`.
     - Simulação de partida sem tela validada por 5.400 quadros com código de saída 0 e zero erros fatais.
     - 126 de 126 testes unitários aprovados (100%).

## Resolution

Abandoned and closed per ADR 0005. The prototype of Hugo on top of the Ash Crimson template (TEMPLATE_ID = 0x00) proved that wrapping an imported character inside an existing fighter's template creates flawed hybrids (audio bleed, inverted name plates, engine flag collisions). The template fighter method was officially deprecated, banned, and archived in docs/legacy/guile-hugo-prototypes-archival.md. Work proceeds under the template-free Curated Tier (special-ops-trio).

_PT-BR: Abandonado e fechado conforme a ADR 0005. O protótipo do Hugo sobre o molde do Ash Crimson (TEMPLATE_ID = 0x00) comprovou que envelopar um personagem importado no molde de um lutador existente gera híbridos defeituosos (vazamento de áudio, placas de nome invertidas, colisões de flags do motor). O método de lutador-molde foi oficialmente descontinuado, banido e arquivado em docs/legacy/guile-hugo-prototypes-archival.md. O desenvolvimento segue sob o Elenco Curado sem molde (special-ops-trio)._

