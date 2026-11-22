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
- [ ] Inspect crash dump / session log under `private/work/from-scratch-fighter/cand-t05-hugo/logs/`.
- [ ] Verify Hugo tile extraction in `hugo-svc.c13`/`c14` vs frame directory bit 19 shift in `svc_solo_slice.py`.
- [ ] Trace name plate display condition in `tools/kof2003/import_slot/name_plate.py` (check slot $30 active bit check vs tag-out logic).
- [ ] Neutralize Ash intro states ($014..$01F / $003) in `neutral_template.py` to prevent engine crash on match start.
- [ ] Audit `kof2003_hooks.c` register state and dispatcher protocol before invoking `$026F50` / `$026A3C`.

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
- [ ] Analisar os logs de sessão em `private/work/from-scratch-fighter/cand-t05-hugo/logs/`.
- [ ] Verificar a extração de tiles em `hugo-svc.c13`/`c14` vs bit 19 no diretório de frames em `svc_solo_slice.py`.
- [ ] Revisar a lógica de exibição da placa de nome em `tools/kof2003/import_slot/name_plate.py` (condição ativo vs reserva).
- [ ] Neutralizar estados de intro do Ash ($014..$01F / $003) no `neutral_template.py` para evitar quebra no início da luta.
- [ ] Auditar registradores e fluxo de retorno dos hooks em `kof2003_hooks.c`.
