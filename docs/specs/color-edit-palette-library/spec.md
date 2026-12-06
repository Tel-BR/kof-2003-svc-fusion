---
title: "Color Edit palette library"
status: open
triage: ready-for-agent
---

# Color Edit palette library / Biblioteca de paletas do Color Edit

## Problem Statement

Color Edit gives each fighter two editable variants, C and D. The owner has a local XI Guile MUGEN package with more looks than those two slots can hold and wants to switch between them without re-entering colors or losing earlier edits.

## Solution

Add a private library to Color Edit. Import the supported XI Guile `.act` pack, preview its named palettes on Guile's Standing Idle, and load a copy of any entry into C or D. Let the owner save the current C or D as a named entry too. Use the existing save and candidate build flow to play with the selected pair in the Rehearsal.

## User Stories

1. As the owner, I want to import the local XI Guile pack in one operation so that its looks are available together.
2. As the owner, I want to see palettes by name for the selected fighter so that I can find a look again.
3. As the owner, I want a preview on the actual Standing Idle art so that I can judge the adapted colors before applying them.
4. As the owner, I want to save an edited C or D as a named palette so that I can return to it after trying another look.
5. As the owner, I want to load a palette into C or D independently so that I can choose any pair.
6. As the owner, I want to tweak the loaded copy with the existing controls so that the library entry remains available in its original form.
7. As the owner, I want saved library entries and saved C and D assignments to survive reopening Color Edit so that I can pick up where I left off.
8. As the owner, I want an invalid or incompatible import identified before anything is saved so that I can fix the input and retry.
9. As a Rehearsal player, I want the saved pair to appear on P1 and P2 after candidate publication so that I can play with the looks I previewed.
10. As the owner, I want to browse the library as a gallery of thumbnails, and save and delete entries from it, so that I can compare looks at a glance and keep the library tidy (added 2026-12-06).

## Implementation Decisions

- Keep the library keyed by the existing fighter identity in private storage. Store named entries in the editor's native palette format. Saving the current C or D to the library retains its exact words and leaves the other variant and other fighters' entries intact.
- Support the measured XI Guile profile for the first `.act` import. Read complete 768-byte inputs in MUGEN palette order. Map by the measured Standing Idle correspondence, quantize RGB to Neo Geo precision, and use the original Standing Idle palette as the reference for index zero and the dark bit. For the single shared destination index, use the tone from the region that occupies more pixels in the measured poses. The same rule applies to the whole pack.
- Name imported entries from their source files. Identify duplicates by the effective native palette for that fighter. A repeated import leaves existing entries intact and adds only new effective colors. A failed batch identifies the file and leaves the library intact.
- Preview uses the selected fighter and the effective native palette. Loading into C or D copies the selected entry into that variant's working colors. The regular Color Edit save makes the assignment persistent. Treat saving the library, saving C and D, and publishing a Rehearsal candidate as distinct actions.
- Use the saved C and D store and clean candidate build established by the [C and D Rehearsal delivery](../crop-adjuster-color-edit/issues/01-apply-saved-c-and-d-palettes-in-the-rehearsal.md). The builder continues to consume the active pair. Library entries become available in play when assigned, saved, and installed by that build.

## Testing Decisions

- Exercise the existing Color Edit entry point with synthetic palette files. Check batch import, stable names, duplicate and repeated imports, malformed inputs without partial writes, preview in native precision, saving a working variant under a name, loading into C and D independently, editing a copy, and reopening. Verify that unrelated variants and fighters retain their saved colors.
- Use synthetic mapping cases for transparency, the dark bit, MUGEN palette order, RGB quantization, and two donor tones sharing a single native index. Verify results through import and preview or through the saved native palette read by those flows.
- After the saved C and D build is available, check two distinct library choices through the normal candidate build and compare the Standing Idle colors with Color Edit on P1 and P2. Reuse the current stage's Rehearsal checks and publish only when the shared shortcut is available.
- Run the local XI Guile pack as private verification. The inspected package has 24 `.act` files and yields 23 distinct palettes under the measured mapping. Keep the inputs, palette values, and any visual evidence in private storage.

## Out of Scope

- Runtime browsing or palette reassignment from the Selection screen.
- Other MUGEN editions or fighters as import profiles, sprite or animation import, and new palette slots or changes to A/B, portraits, or effects.

## Further Notes

The measured Standing Idle correspondence covers all 15 visible SVC indices. Four of 12,633 visible pixels across four matched poses use the second MUGEN tone on the shared SVC index. A separate local evaluation corroborates the shared index in idle and walk poses. [Local MUGEN research](../../wayfinder/from-scratch-fighter/research/06-chun-li-guile-mugen-ikemen-assets.md)

## Português (Brasil)

### Problema

O Color Edit dá a cada lutador duas variantes editáveis, C e D. O pacote local de Guile XI para MUGEN tem mais opções do que cabem nesses dois espaços. O dono quer alternar entre elas sem redigitar cores nem perder ajustes anteriores.

### Solução

Adicionar uma biblioteca privada ao Color Edit. Importar o pacote `.act` compatível de Guile XI, pré-visualizar as paletas nomeadas na pose parada de Guile e carregar uma cópia em C ou D. Permitir também salvar a C ou D atual com um nome na biblioteca. Usar a gravação e a montagem do candidato para jogar com a dupla escolhida no Ensaio.

### Histórias de usuário

1. Como dono, quero importar o pacote local de Guile XI de uma vez para ter as opções juntas.
2. Como dono, quero ver as paletas por nome para o lutador selecionado, para reencontrar uma combinação depois.
3. Como dono, quero conferir a arte da pose parada com as cores adaptadas antes de aplicar uma paleta.
4. Como dono, quero guardar a C ou D editada com um nome para recuperá-la depois de experimentar outra combinação.
5. Como dono, quero carregar uma paleta em C ou D de forma independente para escolher qualquer dupla.
6. Como dono, quero retocar a cópia carregada com os controles atuais e conservar o original na biblioteca.
7. Como dono, quero encontrar a biblioteca e as escolhas salvas de C e D ao reabrir o Color Edit.
8. Como dono, quero identificar o arquivo inválido ou incompatível antes da gravação, para corrigi-lo e tentar de novo.
9. Como jogador, quero ver a dupla salva em P1 e P2 depois de publicar o candidato para jogar com as cores que conferi na prévia.
10. Como dono, quero ver a biblioteca como galeria de miniaturas e guardar e excluir entradas nela, para comparar as cores de relance e manter a biblioteca organizada (incluído em 06/12/2026).

### Decisões de implementação

- Guardar a biblioteca em área privada, por lutador, com a identidade já usada no editor. As entradas nomeadas usam o formato nativo. Guardar a C ou D atual preserva suas palavras exatas, a outra variante e as entradas dos demais lutadores.
- A primeira importação `.act` usa o perfil medido desse Guile XI. Ler arquivos completos de 768 bytes na ordem do MUGEN. Aplicar o mapeamento da pose parada e converter o RGB para a precisão do Neo Geo. Usar a paleta original da pose parada como referência para o índice zero e o bit de escurecimento. No único índice de destino que recebe dois tons, aplicar o da região que ocupa mais pixels nas poses medidas. Usar a mesma regra no pacote inteiro.
- Nomear as entradas importadas a partir do arquivo de origem. Identificar duplicatas pela paleta nativa efetiva do lutador. Repetir uma importação conserva as entradas existentes e acrescenta somente cores novas. Uma falha no lote identifica o arquivo e preserva a biblioteca.
- A prévia usa o lutador selecionado e a paleta nativa efetiva. Carregar em C ou D copia a entrada para a variante em edição. A gravação normal do Color Edit torna a escolha persistente. Guardar na biblioteca, gravar C e D e publicar o Ensaio são ações distintas.
- Usar o armazenamento das escolhas C e D e a montagem limpa previstos na [entrega de C e D no Ensaio](../crop-adjuster-color-edit/issues/01-apply-saved-c-and-d-palettes-in-the-rehearsal.md). A montagem recebe a dupla ativa. Uma entrada da biblioteca aparece no jogo depois de escolhida, gravada e instalada no candidato.

### Decisões de teste

- Exercitar o Color Edit com arquivos sintéticos. Conferir importação em lote, nomes estáveis, duplicatas, reimportação, dados inválidos sem gravação parcial, prévia na precisão nativa, salvar uma variante com nome, carregar em C e D separadamente, editar uma cópia e reabrir. Conferir as outras variantes e os demais lutadores.
- Usar casos sintéticos para testar transparência, bit de escurecimento, ordem do MUGEN, conversão de RGB e o encontro de dois tons num índice nativo. Observar o resultado pela importação e prévia ou pela leitura da paleta nativa salva usada nesses fluxos.
- Com a montagem de C e D disponível, escolher duas entradas distintas e comparar as cores da pose parada em P1 e P2 com a prévia. Reaproveitar as verificações da etapa atual do Ensaio e publicar quando o atalho compartilhado estiver disponível.
- Verificar o pacote local em área privada. Os 24 arquivos `.act` inspecionados produzem 23 paletas distintas com o mapeamento medido. Manter os arquivos, valores de cores e provas visuais em área privada.

### Fora do escopo

- Navegação pela biblioteca e troca de paletas na tela de Seleção durante o jogo.
- Perfis de outras edições ou lutadores do MUGEN, importação de sprites ou animações, novos espaços de paleta e mudanças em A/B, retratos ou efeitos.

### Observações

A correspondência da pose parada cobre os 15 índices visíveis do SVC. Em quatro de 12.633 pixels visíveis das quatro poses comparadas, o MUGEN usa o segundo tom no índice compartilhado do SVC. Uma avaliação local independente também encontrou esse índice na comparação de poses paradas e de caminhada. [Pesquisa local de MUGEN](../../wayfinder/from-scratch-fighter/research/06-chun-li-guile-mugen-ikemen-assets.md)
