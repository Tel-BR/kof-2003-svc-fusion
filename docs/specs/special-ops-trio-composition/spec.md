---
title: "Clean composition of the Special Operations Trio"
triage: ready-for-agent
status: closed
---

# Clean composition of the Special Operations Trio

## Problem Statement

The approved selection build lets the owner pick the trio, but its match setup cannot register all three fighters in the same image. Several match tools assume the shared tables are empty, which makes a second installation fail. Other tools try to write in areas already used by selection. The individual Guile proof also used a Template Fighter for parts of combat setup, which allowed unrelated commands and sounds into the match. A three-slot build needs a clean composition path before it can serve as acceptance evidence. [Composition probe](../special-ops-pre-fight-intro/issues/08-visual-proof-candidate-and-rehearsal.md) · [Guile test](../special-ops-pre-fight-intro/issues/04-guile-intro-animation-and-voice.md) · [ADR 0005](../../adr/0005-curated-tier-and-template-free-architecture.md)

## Solution

Set up the shared match structures once on top of the approved Selection Import Stage. Then register independently prepared inputs for slots `$30`, `$31` and `$32` in the same image. Validate all ownership and placement before publishing a result. Prove composition with synthetic fighter declarations and take the playable proof through the existing Pre-fight & Intro acceptance path when a prepared candidate is available. [Selection verification](../special-ops-selection/verification.md) · [Pre-fight & Intro specification](../special-ops-pre-fight-intro/spec.md)

## User Stories

1. As the owner, I want the approved selection and Order Select presentation to carry into the composed image so I can enter a match through the normal menus.
2. As the owner, I want each imported slot to use only its own declared commands, animation, palettes, and sound routing so I can tell whether its integration works.
3. As the owner, I want a single candidate for the trio so I can compare their intros without swapping the selected fighter through a timed memory edit.
4. As an implementer, I want shared tables and hooks set up once so that adding another slot can preserve the slots already configured.
5. As an implementer, I want the placement check to identify the conflicting resource and slot so that failures can be fixed without guessing.
6. As an implementer, I want a frame to reference two declared graphics ranges when necessary so that a multi-range input can be represented without assuming one graphics pair per fighter.
7. As an implementer, I want an invalid later slot to leave the inputs intact and produce no candidate so I can safely correct and retry.
8. As an implementer, I want identical inputs and declarations to produce identical outputs so that the build can be reproduced locally.
9. As a tester, I want synthetic inputs for three slots with distinct values so that I can detect cross-slot overwrite in automated tests.
10. As a tester, I want original fighter lookups and native announcer routing to retain their expected behavior so I can catch regressions in the shared setup.
11. As a tester, I want to reuse the intro replay for a prepared candidate so I can check active and reserve fighters, input lock, and the handoff to neutral in the same way as ticket 07.

## Implementation Decisions

- Compose from the unified Selection candidate input. Check for the expected selection configuration and validate existing hooks before reuse. A mismatched or unknown patch layout is a build error.
- Split setup by responsibility. Shared setup owns table relocation, lookup and presentation hooks, and the shared parts of palette and state routing. Per-slot registration owns that slot's entries and declared resources. A subsequent registration must preserve the earlier registrations and every original ID's behavior.
- Register `$30`, `$31` and `$32` from explicit inputs. Each input declares the resources needed for the stage. Incomplete state routing, a borrowed command table or audio fallback inherited from a Template Fighter cannot pass this stage. Common engine services remain available through their normal entry points.
- Validate the complete placement plan against the input image and the declared bank and table ranges. Validate fixed program ranges, the readable portion of banked windows, Added Space tile ranges, palettes, and table entries. Report both owners for conflicts between declared placements. The existing frame-bank extension and batch round registration are reusable parts of this flow. Synthetic addresses do not establish a placement plan for actual builds.
- A frame may refer to tiles from more than one declared graphics range. Resolve each reference against the declared ranges and reject missing or ambiguous references before writing output. Use synthetic ranges to prove this behavior.
- Reuse the public preparation commands where they can be composed safely. Validate all three slot declarations before publishing any resulting image. A failed build leaves the inputs intact and no output designated as a candidate. Record input and output identities, slot IDs, ranges and counts so a build can be compared without copying game data into git.
- Keep the native announcer sound setup as the baseline for this composition work. Fighter voice placement and sound changes are handled by the respective intro tickets and their audio checks.

## Testing Decisions

- Use the preparation command boundary with invented program structures and three distinct slot declarations. Start from a fixture with the selection setup already present. Verify the three slots can be resolved from the final output, their data stays distinct, the approved selection entries survive, and original IDs retain their expected values at shared lookup sites.
- Exercise duplicate slot IDs, conflicting or out-of-range placements, an unexpected selection hook, missing per-slot routing, and a missing second graphics range. Check the failing command identifies the cause, preserves the input and publishes no output. Rerun successful preparation on identical inputs and compare output hashes.
- Reuse the existing CLI frame-bank tests and round director tests as prior art. When the separate integration ticket has a playable candidate, use the existing trio replay and Ensaio acceptance steps to verify each slot through normal selection. A passing synthetic build proves composition. Playable verification still requires the evidence from tickets 07 and 08. [Round lifecycle and replay](../special-ops-pre-fight-intro/issues/07-announcer-sync-and-neutral-transition.md) · [Playable proof](../special-ops-pre-fight-intro/issues/08-visual-proof-candidate-and-rehearsal.md)

## Out of Scope

- Authoring or extracting game assets. This spec takes independently prepared inputs and uses synthetic graphics, scripts and audio references in tests.
- Approving individual intro animation and voice, choosing the placement route for Dhalsim's Pending Voice, or fixing Guile's reported audio and combat regressions.
- Designing full movesets, extending the roster, or publishing a playable candidate. The existing stage tickets own playable acceptance and any update to the Rehearsal shortcut.

## Further Notes

The composition probe recorded both repeat-install failures and collisions against the approved selection setup. It also identified the need for multi-range graphics references. The frame-bank and round registry changes already landed in `4954340` and `f199e1a`. [Composition probe](../special-ops-pre-fight-intro/issues/08-visual-proof-candidate-and-rehearsal.md) · [Slot inventory](../../wayfinder/special-ops-trio/tickets/01-what-slots-31-and-32-need.md)

---

# Montagem limpa do trio Operações Especiais

## Problema

A seleção aprovada permite escolher o trio, mas a montagem da luta ainda não registra os três lutadores numa mesma imagem. Várias ferramentas esperam encontrar as tabelas compartilhadas vazias e recusam a segunda instalação. Outras tentam escrever em áreas que a seleção já usa. A prova individual do Guile também usou um Lutador-molde em parte da configuração de luta, o que trouxe comandos e sons de outro lutador. A montagem dos três slots precisa de um caminho limpo antes de servir como prova de aceite. [Teste de composição](../special-ops-pre-fight-intro/issues/08-visual-proof-candidate-and-rehearsal.md) · [Teste do Guile](../special-ops-pre-fight-intro/issues/04-guile-intro-animation-and-voice.md) · [ADR 0005](../../adr/0005-curated-tier-and-template-free-architecture.md)

## Solução

Preparar as estruturas compartilhadas da luta uma vez, sobre a etapa de seleção aprovada. Depois, registrar na mesma imagem as entradas preparadas independentemente para os slots `$30`, `$31` e `$32`. Validar a responsabilidade por cada área e seu espaço antes de gravar o resultado final. Provar a montagem com declarações de lutador sintéticas e fazer a prova jogável pelo fluxo de aceite de Pré-luta e Intro quando houver candidato preparado. [Verificação da seleção](../special-ops-selection/verification.md) · [Especificação de Pré-luta e Intro](../special-ops-pre-fight-intro/spec.md)

## Histórias de usuário

1. Como dono, quero manter a apresentação aprovada da seleção e da escolha de ordem para começar uma luta pelos menus normais.
2. Como dono, quero que cada slot importado use seus próprios comandos, animações, paletas e sons declarados para avaliar a integração de cada lutador.
3. Como dono, quero um candidato único para o trio para comparar as intros sem trocar o lutador escolhido com uma edição de memória cronometrada.
4. Como implementador, quero preparar as tabelas e pontos de integração compartilhados uma vez para preservar os slots já configurados ao acrescentar outro.
5. Como implementador, quero que a validação de espaço indique o recurso e o slot em conflito para corrigir a montagem sem adivinhar.
6. Como implementador, quero que um quadro possa referenciar duas faixas gráficas declaradas para representar entradas que exigem mais de um par gráfico.
7. Como implementador, quero que um erro num slot posterior preserve as entradas e impeça a publicação do candidato para corrigir e tentar de novo com segurança.
8. Como implementador, quero obter saídas idênticas a partir das mesmas entradas e declarações para reproduzir a montagem localmente.
9. Como testador, quero usar três slots sintéticos com valores distintos para detectar gravações que sobrescrevem outro slot.
10. Como testador, quero preservar as consultas dos lutadores originais e o som nativo do narrador para detectar regressões na estrutura compartilhada.
11. Como testador, quero reaproveitar o replay de intro em um candidato preparado para conferir o lutador ativo, os reservas, o bloqueio dos controles e a transição para o neutro como no ticket 07.

## Decisões de implementação

- Partir da entrada usada pelo candidato unificado de seleção. Conferir a configuração esperada da seleção e validar os pontos de integração existentes antes de reutilizá-los. Uma disposição desconhecida ou incompatível deve interromper a montagem.
- Dividir a preparação por responsabilidade. A preparação compartilhada controla a realocação das tabelas, os pontos de consulta e apresentação e as partes comuns de paletas e estados. O registro por slot controla suas entradas e recursos declarados. Cada registro posterior preserva os registros anteriores e o comportamento dos IDs originais.
- Registrar `$30`, `$31` e `$32` a partir de entradas explícitas. Cada entrada declara os recursos necessários à etapa. Estados incompletos, comandos emprestados ou som herdado de Lutador-molde impedem o aceite. Os serviços comuns do motor continuam acessíveis pelos pontos de entrada normais.
- Validar o plano inteiro de alocação contra a imagem de entrada e as faixas declaradas de bancos e tabelas. Validar as áreas fixas do programa, a parte legível de cada janela de banco, as faixas de tiles do Espaço Acrescentado, as paletas e as entradas das tabelas. Informar os dois responsáveis em conflitos entre reservas declaradas. Reaproveitar a extensão de bancos de quadros e o registro de intros em lote. Os endereços de teste são sintéticos. A alocação real depende da validação da imagem usada.
- Permitir que um quadro use tiles de mais de uma faixa gráfica declarada. Resolver cada referência pelas faixas declaradas e recusar referências ausentes ou ambíguas antes de gravar a saída. Demonstrar o comportamento com faixas sintéticas.
- Reutilizar os comandos públicos de preparação que puderem ser combinados com segurança. Validar as três declarações antes de publicar a imagem resultante. Uma falha preserva as entradas e deixa o candidato sem saída publicada. Registrar identidades das entradas e saídas, IDs, faixas e contagens para comparar montagens sem colocar dados dos jogos no git.
- Usar o som nativo do narrador como referência desta montagem. A alocação de vozes e as mudanças de áudio ficam nos tickets das intros e em seus testes de som.

## Decisões de teste

- Testar pela linha de comando de preparação, com estruturas de programa inventadas e três declarações de slot distintas. Partir de uma imagem de teste que já tenha a estrutura de seleção. Conferir que as consultas na saída encontram os três slots, seus dados permanecem distintos, as entradas de seleção são preservadas e os IDs originais mantêm os valores esperados nas consultas compartilhadas.
- Exercitar IDs duplicados, áreas sobrepostas ou fora dos limites, ponto de integração de seleção inesperado, estados de slot ausentes e ausência da segunda faixa gráfica. Conferir que a mensagem identifica a causa, a entrada permanece intacta e o comando encerra sem publicar um candidato. Comparar os hashes de duas montagens bem-sucedidas com entradas idênticas.
- Usar os testes já existentes da CLI de bancos e do controlador de round como referência. Quando o ticket de integração tiver um candidato jogável, usar o replay do trio e o aceite do Ensaio já previstos, entrando na luta pela seleção normal. Os testes sintéticos comprovam a montagem. A prova jogável segue os tickets 07 e 08. [Ciclo do round e replay](../special-ops-pre-fight-intro/issues/07-announcer-sync-and-neutral-transition.md) · [Prova jogável](../special-ops-pre-fight-intro/issues/08-visual-proof-candidate-and-rehearsal.md)

## Fora do escopo

- Criação ou extração de recursos dos jogos. A montagem recebe dados preparados separadamente e usa referências gráficas, de scripts e de áudio sintéticas nos testes.
- Aprovar a animação e a voz de cada intro, escolher a rota da Voz Pendente do Dhalsim ou corrigir os problemas de áudio e combate relatados para o Guile.
- Projetar repertórios completos, ampliar o elenco ou publicar um candidato jogável. O aceite jogável e a atualização do atalho do Ensaio ficam nos tickets existentes da etapa.

## Notas

O teste de composição registrou falhas de instalação repetida e colisões com a seleção aprovada. Também identificou a necessidade de referências a mais de uma faixa gráfica. As mudanças nos bancos de quadros e no registro de intros já entraram em `4954340` e `f199e1a`. [Teste de composição](../special-ops-pre-fight-intro/issues/08-visual-proof-candidate-and-rehearsal.md) · [Inventário de slots](../../wayfinder/special-ops-trio/tickets/01-what-slots-31-and-32-need.md)
