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

- [ ] Click to select one swatch and Ctrl-click to add or remove it by index. The selected swatches are visibly marked. Keep per-swatch RGB editing and copying A or B into C or D. A and B are read-only.
- [ ] Apply relative HSB shifts from the start of the current adjustment for each selected color. Hue wraps, saturation and brightness clamp, and the Standing Idle preview shows the quantized Neo Geo result live. Preserve the dark bit, transparency, unselected swatches and the other variant. A neutral adjustment preserves the exact words and moving the controls repeatedly avoids cumulative rounding.
- [ ] Apply commits the group adjustment to the open variant in memory. Cancel restores its starting values. Save writes applied values to the private store from ticket 01. Reset reloads the saved variant. Make any pending adjustment clear before changing the fighter, variant or group.
- [ ] With synthetic colors, exercise multiple selection, different starting tones, hue wraparound, saturation and brightness limits, neutral input, apply and cancel, context changes, and save and reopen. Verify that the reopened values and live preview match hardware precision.
- [ ] Verify a group edit saved to an isolated private store through the normal candidate build and the matching variant in play. Run the current stage's regression checks. If the Rehearsal candidate changes, verify and publish its shortcut after the shared resource is available.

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
