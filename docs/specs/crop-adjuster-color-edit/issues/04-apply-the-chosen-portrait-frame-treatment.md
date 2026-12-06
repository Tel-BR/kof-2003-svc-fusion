---
title: "Apply the chosen portrait frame treatment"
triage: ready-for-agent
status: open
touches: [rehearsal, selection-build, program-rom, graphics-rom, import-tools]
---

# 04 Apply the chosen portrait frame treatment

[Parent specification](../spec.md)

## What to build

Apply the owner's chosen large portrait treatment through the same composition in the Crop Adjuster preview and in the artwork installed on the Selection screen. A saved crop keeps its position and scale and is shown within the existing portrait area on either side.

## Blocked by

- [03 Compare large Selection portrait frame treatments](03-compare-large-selection-portrait-frame-treatments.md), with the owner's choice recorded in its Resolution.

## Acceptance criteria

- [ ] The preview and installed large portrait use the selected treatment at the saved position and scale, with the existing dimensions and placement on P1 and P2. Verify the border, foreground/background stacking and outer portrait bounds using the synthetic comparison case and the private candidate.
- [ ] Compare the Selection grid thumbnails, team-slot icons and Order Select strips with the approved baseline. Confirm that the treatment affects only the large portraits.
- [ ] Build the normal candidate for the current approved stage and pass its applicable regression checks. When the shared Rehearsal is available, repoint `Jogar-Ensaio.cmd`, verify its target and run `-Smoke`. Keep game-derived assets and visual evidence private.

## Português (Brasil)

Aplique a escolha do dono para o retrato grande pela mesma composição na prévia do Ajustador de Recorte e na arte instalada na Seleção. O enquadramento salvo mantém posição e escala na área atual do retrato, nos dois lados.

- Confira na prévia e no retrato grande instalado o tratamento escolhido na posição, escala e dimensões atuais, em P1 e P2. Use tanto o exemplo sintético quanto o candidato privado para verificar a moldura, a ordem das camadas e o limite externo.
- Compare as miniaturas da grade, os ícones de time e as faixas da Seleção de Ordem com o candidato aprovado. Confirme que o tratamento afeta apenas os retratos grandes.
- Monte o candidato normal da etapa aprovada e rode as verificações de regressão aplicáveis. Quando o Ensaio estiver livre, reaponte `Jogar-Ensaio.cmd`, confira seu destino e rode `-Smoke`. Mantenha a arte derivada do jogo e as provas visuais em área privada.
