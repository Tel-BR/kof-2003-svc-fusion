---
title: "Edit palette swatches together with HSB"
triage: ready-for-agent
status: open
touches: [rehearsal, import-tools]
---

# 02 Edit palette swatches together with HSB

[Parent specification](../spec.md)

## What to build

In Color Edit, select related swatches and adjust hue, saturation or brightness together. See the result in the Standing Idle preview, apply or cancel the adjustment, and save it to a playable C or D variant through the same flow as an RGB edit.

## Blocked by

- [01 Apply saved C and D palettes in the Rehearsal](01-apply-saved-c-and-d-palettes-in-the-rehearsal.md)

## Acceptance criteria

- [x] Click to select one swatch and Ctrl-click to add or remove it by index. The selected swatches are visibly marked. Keep per-swatch RGB editing and copying A or B into C or D. A and B are read-only.
- [x] Apply relative HSB shifts from the start of the current adjustment for each selected color. Hue wraps, saturation and brightness clamp, and the Standing Idle preview shows the quantized Neo Geo result live. Preserve the dark bit, transparency, unselected swatches and the other variant. A neutral adjustment preserves the exact words and moving the controls repeatedly avoids cumulative rounding.
- [x] Apply commits the group adjustment to the open variant in memory. Cancel restores its starting values. Save writes applied values to the private store from ticket 01. Reset reloads the saved variant. Make any pending adjustment clear before changing the fighter, variant or group.
- [x] With synthetic colors, exercise multiple selection, different starting tones, hue wraparound, saturation and brightness limits, neutral input, apply and cancel, context changes, and save and reopen. Verify that the reopened values and live preview match hardware precision.
- [x] Verify a group edit saved to an isolated private store through the normal candidate build and the matching variant in play. Run the current stage's regression checks. If the Rehearsal candidate changes, verify and publish its shortcut after the shared resource is available.

## Português (Brasil)

No Color Edit, selecione amostras relacionadas e ajuste matiz, saturação ou brilho em grupo. Confira o resultado na pose parada, aplique ou cancele o ajuste e salve a variante C ou D pelo mesmo fluxo usado na edição RGB. O armazenamento privado e o caminho até o Ensaio vêm do ticket 01.

- Clique para selecionar uma amostra e use Ctrl+clique para acrescentar ou remover amostras por índice. Destaque a seleção. Preserve a edição RGB individual e a cópia de A ou B para C ou D. A e B ficam apenas para consulta.
- Desloque cada cor a partir do valor no início do ajuste. O matiz dá a volta no círculo e saturação e brilho respeitam seus limites. Mostre ao vivo as cores na precisão do Neo Geo. Preserve bit de escurecimento, transparência, amostras fora do grupo e a outra variante. Um ajuste neutro preserva as palavras exatas e mexer nos controles evita arredondamento acumulado.
- Aplicar incorpora o ajuste à variante aberta em memória, Cancelar restaura os valores iniciais, Salvar grava os ajustes aplicados e Restaurar recarrega a variante salva. Indique o ajuste pendente antes de trocar de lutador, variante ou grupo.
- Teste com cores sintéticas a seleção múltipla, os tons iniciais diferentes, a volta do matiz, os limites de saturação e brilho, o valor neutro, Aplicar e Cancelar, a troca de contexto e salvar e reabrir. Confira os valores reabertos e a precisão da prévia.
- Verifique um ajuste de grupo gravado em armazenamento privado isolado pela montagem normal e confira a variante na luta. Rode as verificações da etapa. Se mudar o candidato do Ensaio, confira e publique o atalho quando o recurso compartilhado estiver livre.

## Comments

### 2026-12-06 — Tools from ticket 01 (claude)

No criterion here is met yet. For the last one, [ticket 01](01-apply-saved-c-and-d-palettes-in-the-rehearsal.md) added `prepare_trio_route_f.py --palettes <store>` (build from an isolated private store) and `installed_palettes.py <candidate 271-pd.bin> --baseline <baseline 271-pd.bin> --palettes <store>` (checks the installed Standing Idle slot of each variant against the store). Color Edit edits slot 0, the slot of every Standing Idle frame.

_PT-BR: Nenhum critério cumprido ainda. Para o último, o ticket 01 criou `--palettes` na montagem do trio (arquivo privado isolado) e o `installed_palettes.py`, que confere o slot da pose parada instalado em cada variante._

### 2026-12-06 — Group HSB editing implemented and verified; awaiting the owner's hands-on check (claude)

All five criteria are met. The ticket stays open until the owner has tried the editor.

- **Code.** `tools/kof2003/import_slot/group_hsb.py` computes the shift. `shift_word` moves one word, and `GroupAdjustment` keeps the words from the start of the adjustment and builds every preview from them, so the values never drift. Hue wraps. Saturation and brightness are offsets in percentage points, clamped to 0–100 %. Results are quantized to RGB555, and the dark bit and index 0 are preserved. A neutral setting returns the exact words. In `crop_adjuster.py`, click selects one swatch and Ctrl+click adds or removes one (sprite clicks work too). The focused swatch has an amber border and `▶`; the others in the group are blue with `✓`. The panel has Matiz/Saturação/Brilho sliders, a before/now strip, Aplicar and Cancelar (Esc), and the yes/no/cancel prompt. That prompt appears before any change of fighter, variant, group, mode, copy A/B, library or Save while an adjustment is pending. While it is pending the per-swatch RGB sliders are disabled, and they return after Apply or Cancel. Reset drops the pending adjustment and reloads the saved values. A and B stay read-only.
- **Tests (Windows).** `tests/test_group_hsb.py` has 6 tests on synthetic colors that need no ROMs: neutral over all 65 536 words, wrap, limits, different tones with the dark bit, unselected swatches and index 0, and repeated slider moves. `tests/test_crop_adjuster.py` gains 6 editor tests on synthetic C/D stores, covering Ctrl-click and the marks, live preview pixels in hardware RGB, apply/cancel, context prompts (keep/discard/apply), A/B read-only, and save, reset and reopen with preview pixels. Full `import_slot` suite: 504 passed, 7 skipped. Tk start-up on this Windows Python fails at random about one run in three (`tcl_findLibrary` / `couldn't read file …tcl`), in old and new editor tests alike, and passes on rerun. This was already the case before this ticket.
- **Through the build and in play.** Private scripts are in `private/work/crop-adjuster-color-edit-02/`. `edit_store.py` used the editor to shift Guile C swatches 4, 5 and 15 by H+120/S+10 and saved the result to an isolated store; index 15 did not change after quantization. Reopening gave the same words and preview pixels, and the real store's hash did not change. `build_and_verify.py` ran the normal trio builder with `--palettes`-style input against the current Rehearsal candidate `mugen-run-guile/cand-run-chunli-cd`. It produced 20/20 repeatable ROMs, and only 4 bytes of `271-pd.bin` changed, all in Guile C slot 0 (SHA-256 `e6e0194d…`). `installed_palettes` passed. In the native player, Guile's Standing Idle matched the installed palette with 0 px off for C and D on P1 and P2. The old candidate's C differed by 724 and 747 px, as a negative control. Regressions on `cand-group`: `idle_native_replay` (all 6 cases) and `test_recovered_rehearsal` (Selection and Order RGB vs approved) both passed.
- **Rehearsal.** The owner's store did not change, so the Rehearsal candidate and `Jogar-Ensaio.cmd` were left as they were.
- **For the owner:** open `Editar-Cores-e-Cortes.cmd` → Color Edit → C or D, pick colors with click and Ctrl+click, move the sliders, then Aplicar or Cancelar. A group edit reaches the Rehearsal through the usual Save and candidate build.

_PT-BR: Os cinco critérios estão cumpridos e o ticket fica aberto até o dono experimentar o editor. Clique escolhe uma amostra e Ctrl+clique põe ou tira do grupo. Os sliders de matiz, saturação e brilho mostram a pose parada ao vivo, na precisão do Neo Geo. Há Aplicar, Cancelar (Esc) e uma pergunta antes de trocar de contexto com ajuste pendente. Testes: 6 sem ROMs e 6 do editor. A suíte inteira deu 504 aprovados. Um ajuste feito pelo editor num arquivo isolado foi montado duas vezes de forma idêntica (só 4 bytes em C do Guile) e conferido no player com 0 px de diferença em P1 e P2. As regressões da etapa passaram. O atalho do Ensaio não mudou, porque as cores salvas do dono não mudaram._
