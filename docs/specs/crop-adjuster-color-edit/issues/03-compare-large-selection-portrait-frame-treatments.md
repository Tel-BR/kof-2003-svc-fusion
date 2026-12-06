---
title: "Compare large Selection portrait frame treatments"
triage: ready-for-human
status: closed
touches: [docs]
---

# 03 Compare large Selection portrait frame treatments

[Parent specification](../spec.md)

## What to build

Prepare a side-by-side comparison of the two frame treatments on the same crop. The owner picks which one should appear in the Crop Adjuster and in Selection.

## Blocked by

- None. The comparison and choice can happen independently of the palette deliveries.

## Acceptance criteria

- [x] Compare both options using the same position and scale and a synthetic two-layer image crossing the 106 × 113 px inner frame and the outer bounds of the 112 × 128 px portrait.
- [x] Show the clipped option with artwork confined to the frame interior and the border visible. Show the overflow option with foreground art covering the border where they cross, the remaining border visible and the art clipped at the portrait's outer bounds.
- [x] Record the owner's choice and the relevant comparison evidence in the Resolution for ticket 04 to apply.

## Resolution / Resolução

**Owner choice, 2026-12-06: Option 1, clip inside the frame.** In the Crop Adjuster preview and on the Selection screen, the artwork shows only inside the 106 × 113 px inner frame, and the border stays whole. Ticket 04 applies this treatment. Evidence: a synthetic two-layer comparison at the same position and scale, `private/work/crop-adjuster-frame-compare/molduras-lado-a-lado.png` (script `compare.py` beside it); the frame drawn there is a stand-in, not the game's border art.

_**Escolha do dono em 06/12/2026: Opção 1, recortar por dentro da moldura.** No Ajustador de Recorte e na Seleção a arte aparece só dentro da moldura interna de 106 × 113 px, com a borda inteira. O ticket 04 aplica esse tratamento. Evidência: a comparação sintética de duas camadas em `private/work/crop-adjuster-frame-compare/`; a moldura desenhada ali é só referência._

## Português (Brasil)

Prepare uma comparação lado a lado dos dois tratamentos no mesmo enquadramento. O dono escolhe qual deve aparecer no Ajustador de Recorte e na Seleção. A comparação e a escolha podem acontecer independentemente das entregas de paleta.

- Use a mesma posição e escala e uma imagem sintética de duas camadas que atravesse a moldura interna de 106 × 113 px e o limite externo do retrato de 112 × 128 px.
- Na opção contida, a arte fica dentro da moldura e a borda aparece inteira. Na opção com extravasamento, a arte da frente cobre a borda no cruzamento, o restante da moldura fica visível e a figura só é cortada no limite externo do retrato.
- Registre a escolha do dono e a evidência relevante na seção `Resolution` para o ticket 04 aplicar.
