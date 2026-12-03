---
title: "Fighter Declarations, Stage Playbook, Stage Skill and Stage Counts"
triage: ready-for-agent
status: closed
assignee: antigravity
touches: [docs]
---

# 04 Fighter Declarations, Stage Playbook, Stage Skill and Stage Counts

[Parent specification](../spec.md)

## What to build

Close the Standing Idle Import Stage documentation so the next Import Round can reuse it without rediscovery. Update the Fighter Declarations for Guile, Dhalsim, and Chun-Li with their verified Standing Idle cycles (pose counts, tick holds, silence, and any fighter-specific notes and evidence). Author the canonical six-section Stage Playbook documenting the repeatable Standing Idle verification, switch-return checks, and side-by-side clip procedure, together with the lean three-section Stage Skill with progressive disclosure and clickable links. Record the four stage counts (tests written, edits after first green, owner rejections, facts inferred) for Stage 3 across the trio in the central stage-counts ledger, and update the Special Operations trio map marking the Standing Idle stage complete.

_PT-BR: Fechar a documentação da etapa de Postura Parada para que a próxima Rodada de Importação possa reaproveitá-la sem redescoberta. Atualizar as Declarações dos Lutadores (Guile, Dhalsim e Chun-Li) com os ciclos verificados de Postura Parada (contagem de poses, durações em ticks, silêncio e observações/evidências específicas de cada lutador). Escrever o Roteiro da etapa canônico de seis seções documentando o procedimento repetível de verificação da Postura Parada, checagens de retorno após troca e geração de clipes lado a lado, junto com a Skill enxuta da etapa em três seções com revelação progressiva e links clicáveis. Registrar as quatro contagens da etapa (testes escritos, edições após primeiro verde, reprovações do dono, fatos inferidos) da Etapa 3 para o trio no livro central de contagens e atualizar o mapa do trio Operações Especiais marcando a etapa de Postura Parada como concluída._

## Blocked by

- [03 Side-by-side SVC comparison clips, integrated candidate and Rehearsal shortcut](03-comparison-clips-candidate-and-rehearsal.md)

## Acceptance criteria

- [x] Fighter Declarations for Guile, Dhalsim, and Chun-Li record their verified Standing Idle cycles, silence, and evidence.
- [x] Stage Playbook is authored with the six canonical sections covering Standing Idle parity, unilateral/simultaneous switch recovery, and side-by-side SVC clip proof (ADR 0005 clean path only).
- [x] Stage Skill is authored with progressive disclosure and clickable `file://` links.
- [x] Central stage counts ledger records Stage 3 metrics (T/E/R/I) for Guile, Dhalsim, Chun-Li, and shared work, with sources.
- [x] Special Operations trio map records Standing Idle stage completion and links to the playbook, skill, and closing ledger.

_PT-BR:_

- _[x] As Declarações dos Lutadores (Guile, Dhalsim e Chun-Li) registram os ciclos verificados de Postura Parada, silêncio e evidências._
- _[x] O Roteiro da etapa é escrito nas seis seções canônicas cobrindo paridade da Postura Parada, retorno após trocas unilaterais/simultâneas e prova em clipes lado a lado contra o SVC (apenas caminho limpo ADR 0005)._
- _[x] A Skill da etapa é criada com revelação progressiva e links clicáveis `file://`._
- _[x] O livro central de contagens registra as métricas da Etapa 3 (T/E/R/I) para Guile, Dhalsim, Chun-Li e trabalho compartilhado, com fontes._
- _[x] O mapa do trio Operações Especiais registra a conclusão da etapa de Postura Parada com links para o roteiro, a skill e o registro de fechamento._

## Resolution / Resolução

### English

Closed Stage 3 (`special-ops-idle-stance`) documentation on 2026-12-02, including the standing-turn mapping fix (`$1A→$18`) from [trio diagnosis ticket 02](../../trio-runtime-bug-diagnosis/issues/02-fix-crouch-mapping-and-audit-svc-indices.md#resolution):

- **Fighter Declarations updated:** [guile.md](../../../fighters/guile.md), [dhalsim.md](../../../fighters/dhalsim.md), and [chunli.md](../../../fighters/chunli.md) record each fighter's verified Standing Idle (`$000`) cycle (Guile 8 × 5 = 40 ticks with the `obj +$48` step-counter note for repeated donor records 4–7; Dhalsim 14 steps = 35 ticks `[4] + [3]*5 + [2]*8`; Chun-Li 8 × 4 = 32 ticks), 0 fighter-specific sound commands, `CMD_VELOCITY_ZERO` switch recovery (21 ticks, 0 turn ticks), standing turn `$036` corrected from SVC `$1A` (standing guard start) to SVC `$18` (`$028CB6`), native replay anchors, private comparison clip paths, candidate hashes, and 2026-12-02 owner approvals.
- **Stage Playbook authored:** [docs/playbooks/idle-stance.md](../../../playbooks/idle-stance.md) with all six canonical bilingual sections covering the ADR 0005 clean path, banned anti-patterns, stage tools, red/green test battery, step-by-step procedure, side-by-side clip owner proof, and Fighter Declaration schema.
- **Stage Skill authored:** [.agents/skills/import-stage-idle-stance/SKILL.md](../../../../.agents/skills/import-stage-idle-stance/SKILL.md) with the three lean sections (frontmatter, Operational Procedure, Context Pointers with clickable `file://` links) following progressive disclosure.
- **Stage Counts & Trio Map updated:** [docs/playbooks/stage-counts.md](../../../playbooks/stage-counts.md#standing-idle-closing-ledger-2026-12-02--registro-de-fechamento-da-postura-parada) records the sourced Stage 3 closing ledger and updates the comparative matrix; [docs/wayfinder/special-ops-trio/map.md](../../../wayfinder/special-ops-trio/map.md) marks Stage 3 complete with pointers to the playbook, skill, and ledger; [parent spec](../spec.md) marked `status: closed`.
- **Stage 3 counts (dual record):**
  - Ticket 04 (documentation closure): `T = 0`, `E = 0`, `R = 0`, `I = 0`.
  - Stage 3 Round 1 totals: Guile `11 / ? / 0 / 0`, Dhalsim `8 / ? / 0 / 0`, Chun-Li `8 / ? / 0 / 0`, Shared `58 / ? / 0 / 2` → **Round 1 Stage 3 Total: `85 / ? / 0 / 2`**. (Cross-reference, not double-counted: `trio-runtime-bug-diagnosis` ticket 02 added 10 posture-index tests in `test_svc_posture_indices.py` covering the `$1A→$18` standing-turn fix and `MappingStatus` guard.)

### Português (Brasil)

Fechada a documentação da Etapa 3 (`special-ops-idle-stance`) em 02/12/2026, registrando também a correção da virada em pé (`$1A→$18`) feita no [ticket 02 do diagnóstico](../../trio-runtime-bug-diagnosis/issues/02-fix-crouch-mapping-and-audit-svc-indices.md#resolução-em-português):

- **Declarações dos Lutadores atualizadas:** [guile.md](../../../fighters/guile.md), [dhalsim.md](../../../fighters/dhalsim.md) e [chunli.md](../../../fighters/chunli.md) registram os ciclos verificados da Postura Parada (`$000`) de cada lutador (Guile 8 × 5 = 40 ticks com a nota do contador de passo `obj +$48` para os registros repetidos 4–7; Dhalsim 14 passos = 35 ticks `[4] + [3]*5 + [2]*8`; Chun-Li 8 × 4 = 32 ticks), silêncio de 0 comandos de som próprios, retorno após troca em 21 ticks e 0 ticks de virada com `CMD_VELOCITY_ZERO`, correção da virada em pé `$036` de `$1A` (defesa em pé) para `$18` (`$028CB6`), âncoras dos replays nativos, caminhos privados dos clipes, hashes e aprovações do dono em 02/12/2026.
- **Roteiro da etapa criado:** [docs/playbooks/idle-stance.md](../../../playbooks/idle-stance.md) nas seis seções canônicas bilíngues (apenas caminho limpo ADR 0005), incluindo antipadrões proibidos, ferramentas, bateria red/green, procedimento passo a passo, prova do dono por clipes lado a lado e esquema de Declaração do Lutador.
- **Skill da etapa criada:** [.agents/skills/import-stage-idle-stance/SKILL.md](../../../../.agents/skills/import-stage-idle-stance/SKILL.md) em três seções enxutas com revelação progressiva e links clicáveis `file://`.
- **Contagens e Mapa do trio atualizados:** [docs/playbooks/stage-counts.md](../../../playbooks/stage-counts.md#standing-idle-closing-ledger-2026-12-02--registro-de-fechamento-da-postura-parada) traz o livro-caixa da Etapa 3 com fontes e a matriz atualizada; [docs/wayfinder/special-ops-trio/map.md](../../../wayfinder/special-ops-trio/map.md) marca a Etapa 3 concluída com links para roteiro, skill e livro-caixa; [spec pai](../spec.md) fechada (`status: closed`).
- **Contagens da Etapa 3 (registro duplo):**
  - Ticket 04 (fechamento documental): `T = 0`, `E = 0`, `R = 0`, `I = 0`.
  - Totais da Etapa 3 (Rodada 1): Guile `11 / ? / 0 / 0`, Dhalsim `8 / ? / 0 / 0`, Chun-Li `8 / ? / 0 / 0`, Compartilhado `58 / ? / 0 / 2` → **Total da Etapa 3 na Rodada 1: `85 / ? / 0 / 2`**. (Referência cruzada sem dupla contagem: o ticket 02 do diagnóstico adicionou 10 testes em `test_svc_posture_indices.py` para a correção `$1A→$18` e a guarda de `MappingStatus`.)
