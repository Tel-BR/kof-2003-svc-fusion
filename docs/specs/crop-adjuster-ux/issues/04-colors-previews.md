---
title: "Colors previews: thumbnails, animation and saved or generated badge"
triage: ready-for-agent
status: open
touches: [import-tools]
---

# 04 Colors previews: thumbnails, animation and saved or generated badge

[Parent specification](../spec.md)

## What to build

In the Colors tab the owner sees the Standing Idle in A, B, C and D thumbnails side by side, clicks one to open that variant, plays the Standing Idle animated with a pause control, and reads a badge saying whether the open C or D is a palette the owner saved or the color the build generates.

## Blocked by

- [01 Tabs and plain labels](01-tabs-and-plain-labels.md)

## Acceptance criteria

- [ ] Four Standing Idle thumbnails (A, B, C, D) sit side by side. Their colors match the hardware RGB the editor already uses, and C and D follow the current unsaved edits.
- [ ] Clicking a thumbnail opens that variant, with the same pending-adjustment handling as any other change of variant.
- [ ] The Standing Idle animates through the frames the editor already renders for the palette library, with a pause control. Edits show on the moving sprite.
- [ ] A badge says "saved" when the open C or D comes from the owner's private palette store and "generated" when it is what the build generates. It follows Save, Reset and undo of a color edit.
- [ ] Editor tests with synthetic stores cover the thumbnail pixel colors in hardware RGB, clicking a thumbnail, the animation frames and pause, and the badge in each state.

## Português (Brasil)

Na aba Cores o dono vê a pose parada em miniaturas A, B, C e D lado a lado, clica numa para abrir a variante, assiste à pose animada com pausa e lê um selo que diz se a C ou D aberta é uma paleta que ele salvou ou a cor que o build gera.

- Quatro miniaturas com as cores em RGB de hardware; C e D acompanham as edições ainda não salvas.
- Clicar numa miniatura abre a variante, com o mesmo tratamento de ajuste pendente.
- Pose parada animada com os quadros que o editor já desenha para a biblioteca, com pausa.
- Selo "salva" ou "gerada", atualizado por Salvar, Restaurar e desfazer.
- Testes do editor com dados sintéticos cobrem cores das miniaturas, clique, quadros, pausa e selo.
