---
title: "Fighter Declarations, Stage Playbook, Stage Skill and Stage Counts"
triage: ready-for-agent
status: open
assignee:
touches: [docs]
---

# 11 Fighter Declarations, Stage Playbook, Stage Skill and Stage Counts

[Parent specification](../spec.md) · Stage closure

## What to build

Close Basic Combat so the next Import Round can reuse it. Update the Fighter Declarations of Guile, Dhalsim and Chun-Li with their verified Basic Combat states, measurements, sounds and evidence. Write the Stage Playbook with the six canonical sections, following the previous stages' playbooks. Write the Stage Skill. Record the four stage counts. Mark the stage complete on the Special Operations trio map. Document only the clean path (ADR 0005).

_PT-BR: Fechar o Combate Básico para a próxima Rodada de Importação reaproveitar. Atualizar as Declarações dos Lutadores de Guile, Dhalsim e Chun-Li com estados, medidas, sons e evidências do Combate Básico. Escrever o Roteiro da etapa com as seis seções canônicas, seguindo os roteiros das etapas anteriores, e a Skill da etapa. Registrar as quatro contagens e marcar a etapa como concluída no mapa do trio Operações Especiais. Documentar só o caminho limpo (ADR 0005)._

## Blocked by

- [10 Standing and crouching defense, guarding KO and stage approval](10-standing-and-crouching-defense-guarding-ko-and-stage-approval.md)
- [02 Last-fighter KO, round end and SVC win pose](02-last-fighter-ko-round-end-and-svc-win-pose.md)

## Acceptance criteria

- [ ] The three Fighter Declarations record the verified Basic Combat states, measurements, Route F sounds and their evidence.
- [ ] The Basic Combat Stage Playbook has the six canonical sections and lists the corrected facts and banned shortcuts found in tickets 01–10.
- [ ] The Stage Skill uses progressive disclosure and clickable `file://` links.
- [ ] The central stage counts ledger records the Basic Combat T/E/R/I for each fighter and for shared work, summed from the tickets' Resolutions.
- [ ] The Special Operations trio map records the stage as complete and links the playbook, the skill and the ledger.

_PT-BR:_

- _[ ] As três Declarações dos Lutadores registram estados, medidas, sons da Rota F e evidências do Combate Básico._
- _[ ] O Roteiro do Combate Básico tem as seis seções canônicas e lista os fatos corrigidos e os atalhos proibidos encontrados nos tickets 01–10._
- _[ ] A Skill da etapa usa revelação progressiva e links clicáveis `file://`._
- _[ ] O registro central de contagens traz T/E/R/I do Combate Básico por lutador e do trabalho compartilhado, somados das resoluções dos tickets._
- _[ ] O mapa do trio Operações Especiais marca a etapa como concluída, com links para o roteiro, a skill e o registro._

## Comments

### 2026-12-06 — Hit-reaction facts for the declarations (from ticket 07)

Evidence for the Fighter Declarations lives in ticket 07's Resolution: reaction states `$0E0`, `$0E2`, `$0E6`, `$0E8`, `$0EC`, `$0EE`, `$0F0`, `$122`, `$123` (hit-hop air) per fighter, the SVC animation ids behind them, the three Route F hit voices per fighter (`sample_id` 14..22: light `$3102`, heavy `$3103`, hard `$3104`) and `$0FE` left guarded for ticket 08. Findings to carry into the playbook: the stun gauge fills after about 7 rapid hits and stops reactions until ticket 08's dizzy state exists; SVC animation `$134` is a candidate for a future Emergency Evasion; the SVC air flip lasts about six frames longer than the KOF 2003 air reaction (measured `50f` vs `44f` on Guile, see ticket 07's clips telemetry).

_PT-BR: A evidência para as Declarações dos Lutadores está na Resolução do ticket 07: estados de reação `$0E0`, `$0E2`, `$0E6`, `$0E8`, `$0EC`, `$0EE`, `$0F0`, `$122`, `$123` (golpe no ar durante hop) por lutador, as animações do SVC por trás deles, as três vozes de apanhar da Rota F por lutador (`sample_id` 14..22: leve `$3102`, forte `$3103`, duro `$3104`) e o `$0FE` deixado guardado para o ticket 08. Achados para o roteiro: a barra de tontura enche após cerca de 7 golpes seguidos e interrompe as reações até o estado tonto do ticket 08 existir; a animação `$134` do SVC é candidata a uma futura Esquiva de Emergência; o salto mortal aéreo do SVC dura cerca de seis quadros a mais que a reação aérea do KOF 2003 (medido `50q` contra `44q` no Guile, veja a telemetria dos clipes no ticket 07)._

### 2026-12-10 — Inputs from ticket 02

[Ticket 02](02-last-fighter-ko-round-end-and-svc-win-pose.md#resolution--resolução) closed with the owner's approval and adds to what this ticket records: the `$0C3` win and `$0C4` time-over/draw rows, the `win_poses` count in each Fighter Declaration, Route F samples 25–30 (win sounds, by `svc_row`), the replay `match.last_fighter_replay` (42 cases) and T = 24, E = 3, R = 0, I = 1. Its regression battery was stopped by the owner before it finished; the resolution says how far it got.

_PT-BR: O [ticket 02](02-last-fighter-ko-round-end-and-svc-win-pose.md#resolution--resolução) fechou com o aceite do dono e acrescenta ao que este ticket registra: as linhas `$0C3` (vitória) e `$0C4` (fim de tempo e empate), a contagem `win_poses` em cada Declaração do Lutador, as amostras 25–30 da Rota F (sons de vitória, por `svc_row`), o replay `match.last_fighter_replay` (42 casos) e T = 24, E = 3, R = 0, I = 1. A bateria de regressão foi interrompida pelo dono antes do fim; a resolução diz até onde chegou._

### 2026-12-10 — Partial work, paused (handoff)

Done and committed: the Basic Combat sections of the three [Fighter Declarations](../../../fighters/), the six-section [playbook](../../../playbooks/basic-combat.md), the [stage skill](../../../../.agents/skills/import-stage-basic-combat/SKILL.md) and the matrix row in [stage-counts.md](../../../playbooks/stage-counts.md) (rows renumbered to the map's stage order). Still to do: (1) the `## Basic Combat closing ledger (2026-12-10) / Registro de fechamento do Combate Básico` section in `stage-counts.md` (the declarations and the playbook already link its anchor), one row per ticket: fighters 01 T=3 each; shared 01 3/4/2/0; 02 24/3/0/0 plus Chun-Li I=1; 03 43/≥6/0/0; 04 47/≥7/0/0; 05 ?/?/?/? (closed without counts); 06 9/3/0/0 (its itemized list sums 13; stated T kept); 07 31/4/0/0; 08 8/4/0/0, hard knockdown 4/?/?/?, P2 keys 4/?/?/?; 09 research n/a; 10 3/≥4/0/0; 11 0/0/0/0; round ≥185/≥35/≥2/≥1, native replay counts in the source column; (2) the trio map note and "Decisions so far" line; (3) this ticket's Resolution and ticked criteria; (4) link and anchor check, `python tools/roadmap/build_roadmap.py`, `/code-review`, commit. Finding: the ground, air and normals clips cited by tickets 03–05 are no longer under `private/` (the scripts beside each candidate regenerate them).

_PT-BR: Pausado por limite de uso. Feitos: declarações, roteiro, skill e linha da matriz. Falta: a seção do registro de fechamento em `stage-counts.md` com os valores acima, o mapa, a resolução deste ticket, a checagem de links, a revisão e o commit final. Os clipes de movimento e normais dos tickets 03–05 não estão mais em `private/`._
