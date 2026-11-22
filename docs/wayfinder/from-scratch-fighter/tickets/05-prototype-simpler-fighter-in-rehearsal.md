---
id: 05
title: "Prototype Hugo in the Rehearsal"
label: wayfinder:prototype
mode: HITL
status: open
assignee: "owner"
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
- Super flash, findings so far (2026-11-22): with stocks poked (`KOF_REHEARSAL_POKE=5300:0x2FE804=3`) and Kyo forced into P1 (`KOF_REHEARSAL_FORCE=0x30:0x1e`), Kyo's qcf×2+A enters state `$09C` and qcb-hcf+A state `$095`, both with the full flash (darkened screen, glow trail). The flash shows up as short-lived child objects: `TOOLTASK` (word `+$20 = $002C`) about 4 frames after the `$09C` state change, and `FIX WRIT`/`PALETTE` objects on the `$095` match frame. When the shared matcher accepts a record it also spends stocks from the command object's `+$15` bits 4–6 and runs `$029BA6`, which picks one of 8 routines by `+$15` bits 0–2 (four of them set `+$D6` bits 4–7). Hugo's native command check spends stocks but skips that path and has no move script, so neither source of the flash runs. The table at `$054940` that holds `$03DE46` is slot `$30`'s own state table (reaction states), not the flash spawner. Next: find the routine that creates the flash objects (RAM diff around the flash frame, or the move-script interpreter `$02A600`) and call it from the super hooks; blue for supers, red for the Leader Super.
- Paired capture scope (owner, 2026-11-22): first round covers intro, taunt, win pose, standing/crouching/jumping normals, standing and crouching guard, being hit standing/crouching/in the air, knockdown, and the KOF adaptations (run, evasive roll); specials come later. Both sides record **hitboxes, hurtboxes, guard and push boxes per frame**: SVC already through `tools/kof2003/match/svc_capture.lua`; the Rehearsal needs the monitor to print the active fighters' box slots (`+$A0` guard/throw, `+$A6`/`+$AC` hurt, `+$B2` attack, `+$B8` push, 6 bytes each) and a converter to KOF's coordinates. This matters now: Hugo's converted actions still carry the template's (Ash's) boxes ("mask/flags/boxes from source step" in the slice log).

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
- Tela do super, achados até agora (22/11): com barra colocada por poke e o Kyo forçado no P1, os supers dele (`$09C` e `$095`) mostram o efeito completo, que aparece como objetos filhos de vida curta (`TOOLTASK` com `+$20 = $002C`, `FIX WRIT`, `PALETTE`). O casador do motor, ao aceitar um registro, gasta a barra pelo `+$15` do objeto de comando e roda `$029BA6`; a checagem em C do Hugo gasta a barra mas pula esse caminho, e o Hugo não tem move script, então nenhuma das duas origens do efeito roda. Próximo passo: achar a rotina que cria esses objetos e chamá-la dos ganchos de super (azul no super, vermelho no Leader Super).
- Escopo da captura em par (dono, 22/11): a primeira rodada cobre intro, provocação, vitória, normais em pé/agachado/pulo, defesa em pé e agachado, ser atingido em pé/agachado/no ar, queda, corrida e esquiva; especiais depois. Os dois lados gravam **caixas de golpe, de corpo, de defesa e de empurrão por quadro**: o SVC já pelo `svc_capture.lua`; no Ensaio falta o monitor imprimir as caixas dos lutadores ativos (`+$A0`, `+$A6`/`+$AC`, `+$B2`, `+$B8`, 6 bytes cada) e um conversor de coordenadas. Isso importa já: as ações convertidas do Hugo ainda usam as caixas do molde (Ash).
