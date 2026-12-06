---
title: "Crop Adjuster colors in the Rehearsal"
status: closed
---

# Crop Adjuster colors in the Rehearsal / Cores do Ajustador de Recorte no Ensaio

> **Historical specification.** [Crop Adjuster and Color Edit usability](../crop-adjuster-ux/spec.md) now carries the color behavior and the remaining work on the large portrait. The original tickets continue to track [owner validation of group HSB](issues/02-edit-palette-swatches-together-with-hsb.md) and [implementation of the chosen frame treatment](issues/04-apply-the-chosen-portrait-frame-treatment.md).

## Problem Statement

The owner can preview and save custom C and D colors in Color Edit, but the Special Operations Trio build still generates these variants from SVC palettes using automatic hue shifts. Selecting C or D in the Rehearsal therefore does not apply what the owner saved. Editing related colors one RGB component at a time also makes it cumbersome to adjust highlights and shadows together. The large Selection portrait has a decorative frame inside its rectangular crop, and the owner wants to compare two treatments for artwork that extends beyond the frame.

## Solution

1. **First, apply the saved C and D palettes in the Rehearsal.** Carry Guile's and Dhalsim's existing edits into a playable candidate, using the same saved values the editor reads. Keep the current runtime fallback for variants with no saved edit, including Chun-Li's current C and D.
2. **Then, add HSB group editing to Color Edit.** Select related swatches and shift their hue, saturation, or brightness together, with a live preview of the quantized Neo Geo colors. Keep the single-swatch RGB controls for precise edits.
3. **The owner chooses how the large portrait treats overflow.** Compare clipping at the inner edge of the frame with allowing the artwork to extend outside that frame within the existing portrait area. The first two deliveries can proceed while this choice is open.

## User Stories

1. As the owner, I want to use the C and D colors I already saved for Guile and Dhalsim, so that I can judge them in a fight without entering them again.
2. As a player, I want buttons C and D to select the corresponding saved variant for each fighter, so that I can choose those colors reliably.
3. As a player, I want the same mapping on both sides, so that the color I choose follows my fighter on P1 or P2.
4. As a player, I want A and B to retain their current appearance, so that I can still play with the existing colors.
5. As a player, I want a fighter with no custom edit to retain its current runtime colors, so that an absent edit leaves a playable result.
6. As the owner, I want saving to say whether my changes were written to disk or installed in a candidate, so that I know which result I can test.
7. As the owner, I want to reopen the editor and find each fighter's saved variants, so that I can continue where I left off.
8. As the owner, I want to test the first candidate through the usual Rehearsal shortcut, so that I can compare C and D in play.
9. As the owner, I want to select one swatch or several related swatches, so that I can retouch one color or a whole set of tones.
10. As the owner, I want the selected swatches to be clearly marked, so that I can see which colors will change.
11. As the owner, I want to shift hue together across the selected colors, so that I can recolor an outfit while retaining its shading.
12. As the owner, I want separate saturation and brightness adjustments for that group, so that I can tune intensity or shading.
13. As the owner, I want to see the result on the Standing Idle preview as I adjust, so that I can judge the actual hardware-precision colors.
14. As the owner, I want swatches outside the group and transparency to stay intact, so that adjustments affect only the intended parts.
15. As the owner, I want to apply or cancel a pending group adjustment, so that I can compare it with the colors I started with.
16. As the owner, I want to copy A or B into C or D and keep precise RGB editing, so that familiar workflows remain available.
17. As the owner, I want malformed saved data identified by fighter and variant when possible, so that I can recover my edits before a candidate is published.
18. As the owner, I want to compare a clipped portrait and a portrait that extends past the decorative frame at the same crop, so that I can choose based on the artwork itself.
19. As the owner, I want the chosen treatment in the adjuster's preview and the Selection screen to match, so that I can trust the preview when saving a crop.

## Implementation Decisions

- The first delivery uses the clean Special Operations Trio candidate build under ADR 0005. Use the editor's existing fighter identity and the verified in-match palette slot that corresponds to the edited swatches. A saved variant is one 16-entry palette. Write its visible entries directly to the matching slot, with no additional hue shift. Preserve index zero, keep the current palettes in other slots, and verify the slot mapping using the compiled Standing Idle frame and the installed tables. If a pose uses other palette slots, check it separately and keep those colors until a corresponding edit is deliberately supported.
- Resolve saved C and D independently. Missing entries use the current build fallback. A present but invalid fighter/variant entry or unreadable store produces a diagnostic and stops candidate publication. Validate 16 unsigned Neo Geo words per variant, preserving valid hex strings and integers from the current format. The editor and builder should use the same mapping and saved source, and the editor should preview the effective fallback when an edit is missing.
- Carry the owner's working copy of the existing palette edits over to a private store without re-entering colors. Preserve both fighters' edits when updating either one. Treat game-derived palette values, candidate outputs, and visual evidence as private under the repository rules. Read a consistent snapshot of the palette store for each candidate build.
- Color Edit reports a successful save independently of candidate publication. Build from the approved current stage through its normal candidate pipeline with the saved input. Publish and check the root shortcut only after the playbook checks pass and the shared Rehearsal resource is available. Use the active stage's candidate as the baseline for comparison.
- Proposed HSB behavior: select swatches by index, using a click for one and Ctrl-click to add or remove swatches. Apply relative shifts to each color from the start of the current group adjustment. Hue wraps around the color wheel. Saturation and brightness clamp to their valid range. Convert to Neo Geo RGB555 for preview and save, preserving the dark bit. Neutral adjustments preserve exact words. Holding an unquantized baseline during one adjustment avoids repeated rounding as the sliders move.
- Apply commits the group adjustment to the current in-memory variant. Cancel restores the values at the start of that adjustment. Save writes committed values and Reset reloads the saved ones. Changing fighter, variant, or group should make pending changes clear before switching context. A and B stay read-only in the editor.
- The decorative border occupies 106 × 113 px inside the 112 × 128 px large Selection portrait. **Option 1, clip inside the frame.** Mask artwork outside the frame interior, keep the border visible and retain the crop position and scale. This keeps the silhouette inside the border and can remove details near the edges.
- **Option 2, allow overflow within the portrait area.** Let the artwork cross the decorative border at its current scale and crop it only at the outer 112 × 128 px boundary. Draw foreground artwork over the border where they meet, keeping the rest of the border visible. This preserves more of the silhouette and allows the frame line to be interrupted. After the owner chooses, share the treatment between the preview and the Selection artwork preparation.

## Testing Decisions

- Use two existing user-facing entry points: the Crop Adjuster for edit, preview, and persistence, and the clean candidate build followed by the Rehearsal for installed results. Reuse the Crop Adjuster and custom-palette tests, the Fighter Declaration and match installation tests, and the existing Selection replay checks. Assert saved and visible outcomes through those entry points.
- With synthetic palettes, build with distinct C and D values for two fighters and inspect the installed variants and palette slot referenced by Standing Idle. Cover one missing variant, an entirely missing store, malformed data, zero-index transparency, the dark bit, and repeatable builds. Compare A/B, effect palettes, and unrelated slots to the baseline.
- Exercise Ctrl-click selection, a relative HSB change across different starting tones, hue wraparound, saturation/brightness limits, neutral input, apply/cancel, switching context, and save/reopen. Check that the preview shows hardware-precision colors and that the other variant, unselected swatches, and index zero keep their values. Keep color cases runnable with generated data.
- In the private Rehearsal candidate, select Guile and Dhalsim with C and D and compare the actual Standing Idle colors to Color Edit. Exercise both sides, an A/B control and Chun-Li's fallback. Run the stage's candidate acceptance checks, including full-frame RGB comparisons of the Selection grid and Order Select on the same inputs. Verify that the published shortcut resolves to the intended candidate and starts successfully with `-Smoke`.
- For the portrait decision, compare both treatments at the same crop using a synthetic two-layer image crossing the internal border and outer bounds. Once selected, verify the border and layer stacking in both the preview and installed portrait, including P1/P2 placement and the outer bounds. Compare the grid thumbnails, team-slot icons and Order Select strips with their baseline.

## Out of Scope

- Multi-slot palette authoring, per-effect color editing, and recoloring the portraits, grid, team-slot icons, or Order Select strips with fight palettes.
- A visual redesign of Selection, changes to portrait dimensions or slot layout, and gameplay or sound changes.

## Further Notes

- The observed local store has 16 entries in each saved C and D variant for Guile and Dhalsim. Chun-Li has no entry. The agreed order starts with publishing a playable candidate using these saved edits, then HSB. The portrait treatment is an owner decision.
- Related references: [Selection playbook](../../playbooks/selection.md), [Rehearsal integration](../../playbooks/rehearsal-integration.md), [ADR 0005](../../adr/0005-curated-tier-and-template-free-architecture.md), [Selection visual verification](../special-ops-selection/verification.md).

## Português (Brasil)

> **Especificação histórica.** [Usabilidade do Ajustador de Recorte e do Color Edit](../crop-adjuster-ux/spec.md) passa a reunir o comportamento das cores e o trabalho restante do retrato grande. Os tickets de origem continuam acompanhando a [validação do HSB em grupo pelo dono](issues/02-edit-palette-swatches-together-with-hsb.md) e a [implementação do tratamento escolhido para a moldura](issues/04-apply-the-chosen-portrait-frame-treatment.md).

### Problema

O Color Edit permite pré-visualizar e salvar as cores C e D, mas a montagem do trio de Operações Especiais ainda gera essas variantes com ajustes automáticos de matiz. Ao escolher C ou D no Ensaio, aparecem as cores geradas pelo build. Ajustar luzes e sombras em conjunto também dá trabalho, porque o editor altera um componente RGB de cada vez. No retrato grande da Seleção, a moldura decorativa fica dentro de um recorte maior. O dono quer comparar dois tratamentos para a arte que passa dessa moldura.

### Solução

1. **Primeiro, aplicar no Ensaio as paletas C e D já salvas.** Levar os ajustes de Guile e Dhalsim a um candidato jogável com os mesmos valores lidos pelo editor. Quando faltar uma variante salva, manter a cor que o Ensaio já usa, inclusive nas variantes atuais de Chun-Li.
2. **Depois, propor HSB em grupo no Color Edit.** Selecionar várias amostras e deslocar matiz, saturação ou brilho em conjunto, com prévia na precisão de cor do Neo Geo. Os controles RGB continuam disponíveis para ajustar uma amostra por vez.
3. **O dono escolhe o tratamento do retrato grande.** Comparar o recorte pela borda interna com a arte passando da moldura dentro da área atual do retrato. As duas primeiras entregas podem avançar enquanto a escolha estiver aberta.

### Histórias de usuário

1. Como dono, quero usar as cores C e D que já salvei para Guile e Dhalsim, para avaliá-las na luta sem refazer os ajustes.
2. Como jogador, quero que C e D selecionem a variante salva correspondente para cada lutador, para escolher minhas cores com confiança.
3. Como jogador, quero o mesmo mapeamento nos dois lados, para que a cor escolhida acompanhe meu lutador em P1 ou P2.
4. Como jogador, quero que A e B mantenham a aparência atual, para continuar usando essas cores.
5. Como jogador, quero que uma variante sem ajuste salvo use a cor atual do Ensaio, para manter o resultado jogável.
6. Como dono, quero que o editor informe se o ajuste foi salvo no disco ou instalado em um candidato, para saber qual resultado posso conferir.
7. Como dono, quero reabrir o editor e encontrar as variantes salvas de cada lutador, para retomar meus ajustes.
8. Como dono, quero abrir o primeiro candidato pelo atalho de sempre, para comparar C e D no Ensaio.
9. Como dono, quero selecionar uma ou várias amostras relacionadas, para editar uma cor isolada ou um conjunto de tons.
10. Como dono, quero ver quais amostras estão selecionadas, para saber exatamente o que será alterado.
11. Como dono, quero deslocar o matiz das cores selecionadas juntas, para mudar a cor da roupa preservando o sombreamento.
12. Como dono, quero ajustar saturação e brilho do grupo separadamente, para controlar a intensidade e as sombras.
13. Como dono, quero ver o resultado na pose parada enquanto ajusto, para julgar as cores na precisão do Neo Geo.
14. Como dono, quero preservar as amostras fora do grupo e a transparência, para alterar só as partes escolhidas.
15. Como dono, quero poder aplicar ou cancelar o ajuste em andamento, para compará-lo com as cores iniciais.
16. Como dono, quero continuar copiando A ou B para C ou D e fazendo ajustes finos em RGB, para manter os fluxos que já uso.
17. Como dono, quero saber qual lutador e variante têm dados salvos inválidos sempre que possível, para recuperar meus ajustes antes de publicar o candidato.
18. Como dono, quero comparar o retrato contido e o retrato que passa da moldura com o mesmo enquadramento, para escolher olhando a própria arte.
19. Como dono, quero ver na prévia o mesmo tratamento usado pela Seleção, para confiar no enquadramento ao salvar.

### Decisões de implementação

- A primeira entrega usa a montagem limpa do trio conforme a ADR 0005. Mapear cada lutador e confirmar no quadro compilado da pose parada qual slot da luta corresponde às amostras do editor. Cada variante salva cobre um slot de 16 entradas. Aplicar os valores visíveis diretamente nesse slot, sem novo ajuste de matiz. Preservar o índice zero, as cores dos demais slots e os efeitos. Se outra pose usar slots diferentes, verificá-la separadamente e manter suas cores até haver edição correspondente.
- Resolver C e D de forma independente. Para uma variante ausente, usar a cor que o build já gerava. Se houver dados inválidos ou o arquivo estiver ilegível, diagnosticar e interromper a publicação do candidato. Validar 16 palavras Neo Geo de 16 bits sem sinal e aceitar os formatos hexadecimal e inteiro já usados. Editor e build leem a mesma fonte salva, e a prévia mostra a cor usada na ausência de ajuste.
- Levar os ajustes da cópia de trabalho para armazenamento privado sem redigitar valores. Ao salvar um lutador, preservar os ajustes dos demais. Manter paletas derivadas do jogo, builds e provas visuais em área privada. Montar cada candidato a partir de uma leitura consistente das paletas.
- Informar separadamente o sucesso de salvar e o sucesso de publicar o candidato. Usar a montagem normal do estágio aprovado e sua versão atual como base de comparação. Atualizar e verificar o atalho depois das verificações do playbook, quando o recurso compartilhado do Ensaio estiver livre.
- A proposta de HSB usa clique para selecionar uma amostra e Ctrl+clique para acrescentar ou remover amostras por índice. Cada controle aplica um deslocamento relativo ao valor inicial de cada cor. Matiz dá a volta no círculo. Saturação e brilho respeitam seus limites. Converter a prévia e a gravação para RGB555 do Neo Geo, preservando o bit de escurecimento. Um ajuste neutro preserva o valor exato. Durante o ajuste, usar a base anterior à quantização para evitar arredondamento repetido.
- Aplicar incorpora o ajuste à variante em memória. Cancelar volta aos valores do começo do ajuste. Salvar grava os valores aplicados e Restaurar recarrega os salvos. Ao mudar de lutador, variante ou grupo, indicar o ajuste pendente antes da troca. A e B continuam apenas para consulta.
- A moldura decorativa mede 106 × 113 px dentro do retrato de 112 × 128 px. **Opção 1, recortar por dentro da moldura.** Exibir a arte só na área interna, com a borda visível, na posição e escala do recorte atual. O contorno fica contido e detalhes nas extremidades podem sumir.
- **Opção 2, deixar a arte passar da moldura.** A arte cruza a borda na escala atual e só é cortada no limite externo de 112 × 128 px. Onde a figura passar na frente, ela cobre o traço da moldura. Mais detalhes da silhueta aparecem, e a linha da moldura pode ficar interrompida. Depois da escolha, usar o mesmo tratamento na prévia do ajustador e na preparação da arte da Seleção.

### Decisões de teste

- Usar as entradas já existentes. Pelo Ajustador de Recorte, verificar edição, prévia e persistência. Pela montagem limpa e pelo Ensaio, verificar o resultado instalado. Reaproveitar os testes do ajustador, das paletas, das Declarações dos Lutadores, da instalação da luta e dos replays de Seleção. As verificações observam o que foi salvo, instalado e exibido.
- Com paletas sintéticas, montar C e D diferentes para dois lutadores e conferir as variantes instaladas no slot usado pela pose parada. Cobrir variante ausente, arquivo ausente, dados inválidos, índice zero, bit de escurecimento e builds repetíveis. Comparar A/B, efeitos e outros slots com a base.
- Exercitar seleção múltipla, deslocamento relativo entre tons diferentes, a volta do matiz, os limites de saturação e brilho, valor neutro, aplicar/cancelar, troca de contexto e salvar/reabrir. Verificar na prévia a precisão do hardware e preservar a outra variante, as amostras fora do grupo e o índice zero. Usar cores geradas nos testes que podem rodar sem ROMs.
- No candidato privado do Ensaio, escolher Guile e Dhalsim com C e D e comparar a pose parada com o Color Edit. Exercitar os dois lados, A/B como controle e a cor atual de Chun-Li. Rodar as verificações do estágio, incluindo comparação RGB dos quadros inteiros da grade e da Seleção de Ordem com os mesmos comandos. Conferir o destino do atalho publicado e a abertura com `-Smoke`.
- Para decidir sobre o retrato, comparar os dois tratamentos no mesmo enquadramento com uma imagem sintética de duas camadas que cruze a moldura e os limites externos. Depois da escolha, conferir borda, sobreposição das camadas e limite externo na prévia e no retrato instalado em P1/P2. Comparar miniaturas, ícones de time e faixas da Seleção de Ordem com a versão de referência.

### Fora do escopo

- Edição de vários slots de paleta, edição de efeitos e aplicação das cores de luta a retratos, grade, ícones de time ou faixas de ordem.
- Redesenho da Seleção, mudanças no tamanho dos retratos ou na disposição dos slots, e mudanças de jogabilidade ou som.

### Observações

- O arquivo local observado contém 16 entradas em cada variante C e D de Guile e Dhalsim. Chun-Li ainda não tem entrada. A prioridade é publicar um candidato jogável com esses ajustes; HSB vem depois. O tratamento do retrato fica para decisão do dono.
- Referências: [playbook da Seleção](../../playbooks/selection.md), [integração do Ensaio](../../playbooks/rehearsal-integration.md), [ADR 0005](../../adr/0005-curated-tier-and-template-free-architecture.md), [verificação visual da Seleção](../special-ops-selection/verification.md).
