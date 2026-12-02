# Chun-Li — Fighter Declaration

## Current selection parameters (2026-11-24)

Owner crop tuning after the extraction record below is authoritative in
`selection_chunli.py`: head `(40,17,22,14)`, portrait x=64, order x=118;
team `special_ops`. The [selection playbook](../playbooks/selection.md) defines
current themed geometry and rebuilding; the [stage ledger](../playbooks/stage-counts.md)
records T/E/R/I and shared work. The extraction table and 153-tile budget below
precede these crop adjustments and the themed icon canvas.

_PT-BR: Os ajustes posteriores do dono estão no perfil: cabeça `(40,17,22,14)`,
retrato x=64, faixa x=118 e tema `special_ops`. O roteiro define geometria temática
e recompilação; o registro central traz contagens e trabalho compartilhado.
A tabela de extração e o orçamento de 153 tiles abaixo antecedem esses ajustes
e o canvas temático do ícone._

Selection stage, Slot `$32`, donor SVC Table 18. Combat, voices and intros are
outside this declaration's current stage. [Specification](../specs/special-ops-selection/spec.md),
[ticket 06](../specs/special-ops-selection/issues/06-chunli-selection-assets.md).

## Selection sources and destinations

| Asset | Source / geometry | Destination |
|---|---|---|
| Grid cell | Standing idle animation 0, first displayed frame; head window `(42,15,22,14)` in the `80×112` idle canvas, inside a colour-15 border | `24×16`, Row 11 col 2, cell 35, 2 Added Space tiles; selection palette 231 |
| Portrait | Table 40, animation `$CE` held record 235, L1 descriptor `$3ED618` (`15×8`); L2 animation `$CF` held record 237, descriptor `$3ED630` (`8×8`), `dx=+39` | `112×128`; L1 crop x=64, L2 crop x=25; selection palettes 144/145 |
| Order strip | Same held illustration; L1 crop x=96, L2 crop x=57, y=0 | `32×112`; order palettes 120/121 |
| Team icon | SVC grid `$2AFCA0`, Pair 0; TL `$0C201`, TR `$0C20D`, BL `$0C202`, BR `$0C20E`; source palette `$26C2` at `$5AFD78` | `32×32` in a `3×2` frame with first column empty; selection palette 152 |
| Name | Reusable KOF 2003 selection Name Alphabet plus authored hyphen | `CHUN-LI`, `112×16`, native palette 19, origin `(12,145)` on P1 |

Illustration colours use the default A/C pair `$23E8`/`$23E9` at `$5AA238` and
`$5AA258`. Palette data is read from private ROMs. Added graphics begin at tile
`$80200`; the current install allocates 153 tiles, four unique palette records,
zero VROM pages and zero M1 rows. Shared code dispatches all four presentation
families through lookup tables; no Ash template, tag sniffing or legacy methods
participate in this stage.

## Verified corrections to the original specification

The owner authorized corrections to demonstrably wrong source parameters on
2026-11-24. The original icon tiles `$0C1FF` onward depict Ryu, while the original
Dhalsim-listed icon tiles depict Chun-Li. The corrected grid identity and quadrant
order were checked against the native SVC selection screen and the full grid
montage under `private/work/special-ops-selection/dhalsim/`.

Following Table 40 animation `$CE` to its held step identifies `$3ED618`, not the
originally specified `$3ED5AC`. Step 0 uses record 234 at `$3ED608`; step 1 uses
record 235 at `$3ED618`. The original file offset is therefore not the required
held illustration. Full-frame extraction and sub-tile alignment use the held
descriptor; they do not stretch the slide-in crop.

The Name Alphabet declares one reusable glyph specimen per letter from native
Group `$2C` labels; each name is spelled from that dictionary. Source glyph
coordinates are metadata, and all extracted pixels stay private. The short
hyphen is new project art. Native label specimens have varying letter spacing,
so using one assumed advance for every source word cuts glyphs incorrectly.

## Validation and remaining acceptance

Ten real-ROM tests passed for Chun-Li and the shared alphabet, including exact
icon quadrant sources, held-pose crops, the `+39` pixel overlay, required name
spellings and byte-identical reinstallation. `selection_install.py --id 0x32`
generated `private/work/special-ops-selection/chunli-build/`; compilation checks
passed. Source-rendered previews were inspected privately. These previews do not
replace the specification's native-player/MAME P1/P2 and order-screen screenshots;
that final acceptance is coordinated by the integration session.

---

# Chun-Li — Declaração da lutadora

Etapa de seleção, Slot `$32`, Tabela 18 do SVC. Luta, vozes e introduções ficam fora
da etapa atual. A tabela acima registra as fontes e destinos sem guardar dados de
jogo: miniatura da cabeça do primeiro quadro da pose parada, retrato e faixa da
ilustração de vitória sustentada, ícone verdadeiro da grade do SVC e nome escrito
pelo Alfabeto de Nomes do KOF 2003 com hífen próprio.

A miniatura usa a janela `(42,15,22,14)` da pose parada de `80×112`, com borda na
cor 15 e paleta 231. O retrato usa `$3ED618`/`$3ED630`, compactação `dx=+39` e
paletas 144/145; a faixa usa as mesmas fontes com paletas 120/121. O ícone usa
`$0C201/$0C20D/$0C202/$0C20E`, nas posições superior esquerda/direita e inferior
esquerda/direita, com origem `$26C2` e destino 152. O nome `CHUN-LI` usa a paleta 19.

O dono autorizou corrigir parâmetros comprovadamente errados em 24/11/2026: o
ícone originalmente indicado para Chun-Li era de Ryu; o indicado para Dhalsim era
de Chun-Li. A ordem correta dos quadrantes foi conferida na tela nativa do SVC.
Seguir a animação `$CE` da Tabela 40 também comprovou o descritor sustentado em
`$3ED618`, em lugar do `$3ED5AC` original. O passo 0 usa o registro 234 em `$3ED608`;
o passo 1 usa o registro 235 em `$3ED618`. Esses aprendizados evitam repetir
identidades trocadas ou usar a ilustração de entrada em vez da pose sustentada.

O alfabeto é declarado uma vez, com um glifo por letra extraído dos rótulos nativos
do Grupo `$2C`, e reutilizado por qualquer nome. Não há receita de fragmentos por
nome importado. Os rótulos originais têm espaçamento variável; supor um único
avanço para todas as palavras cortava glifos. O hífen é arte nova do projeto.

Passaram dez testes com ROMs reais para Chun-Li e o alfabeto, incluindo recortes,
quadrantes, deslocamento e reinstalação idêntica. A CLI `--id 0x32` gerou
`private/work/special-ops-selection/chunli-build/`. A alocação atual usa 153 tiles a
partir de `$80200`, quatro paletas únicas e nenhum recurso de áudio. Os previews
de fonte foram inspecionados em `private/`; a aceitação visual final depende das
capturas do player/MAME em P1/P2 e na ordem, coordenadas pela sessão de integração.

## Integrated candidate verification (2026-11-24)

The earlier extraction-only status above is superseded by the
[native integration record](../specs/special-ops-selection/verification.md).
The owner approved the source preview; native captures now cover P1/P2 names and
portraits, picked icons and Order Select. All three CLI IDs passed final idempotence.
The candidate uses the owner-approved raised grid and footer clock. Full per-box
screenshot-matrix automation remains in ticket 07.

_PT-BR: O status intermediário de extração acima foi substituído pelo registro de
integração nativa. O dono aprovou a prévia; há capturas P1/P2, ícones na escolha e
ordem. As três CLIs passaram na idempotência final. A grade elevada e o relógio no
rodapé seguem a decisão do dono. A matriz automatizada por posição de caixa fica
no ticket 07._


## Round entrance and standing stance / Entrada de round e postura de luta

The pre-fight declaration uses Chun-Li's SVC Table 18. KOF action $0370 plays SVC animation 352 for 91 ticks (22 display steps) and holds the last pose until the announcer releases the round. Action $0000 then loops SVC animation 0, with eight poses in 32 ticks. [Pre-fight ticket 06](../specs/special-ops-pre-fight-intro/issues/06-chunli-intro-animation-and-voice.md)

_A declaração de pré-luta usa a tabela 18 da Chun-Li no SVC. A ação $0370 do KOF reproduz os 22 passos da animação 352 por 91 ticks e mantém a pose final até a liberação do round. A ação $0000 então repete a animação 0 do SVC, com oito poses em 32 ticks._

| Resource / Recurso | Source / Origem | Placement / Destino |
|---|---|---|
| Graphics / Gráficos | 656 pose records, 13,784 tiles across SVC C3/C4 and C5/C6 | Frame directory at $700000, tiles $8F597– in C9/C10 |
| Script and palettes / Script e paletas | Table 18 animations and colours | Steps at $709000, palette indices $7280– |
| Rival scans / Tabelas de rivais | Both native tables, 37 original rows each | $052C00 and $052D00, slot $32 selects the generic intro |
| Voice / Voz | SVC +9, V1 `$51BB00`, 7,936 bytes (31 pages), M1 `$5B1A`, sound `$0979` | Sample 3 in the candidate's `route-f.bin` |
| Trigger / Disparo | Sixth display step (index 5, after 20 ticks) | Route F word `$E003`, once at the existing timing |

The donor SHA-256 is `12d0222de765753ca9bf893c7b30b075483ee4c5e95eb724b9ea63c5499311ac`. The trio's Route B installation is retired. For rebuild and proof, use the [Pre-fight & Intro playbook](../playbooks/pre-fight-intro.md#2-stage-tools--ferramentas-da-etapa) and the [Route F migration ticket](../specs/native-audio-route-f/issues/03-migrate-trio-intros-and-restore-stock-audio.md).

_A voz +9 usa 31 páginas do SVC (SHA-256 acima). A palavra `$E003` da Rota F dispara uma vez no sexto passo de exibição (índice 5, após 20 ticks), no momento já usado na intro. A instalação pela Rota B foi aposentada no trio. Para reconstrução e provas, siga o roteiro e o ticket indicados acima._

The owner approved this Route F intro in `cand-route-f` on 2026-12-01. / _O dono aprovou esta intro pela Rota F no `cand-route-f` em 01/12/2026._ [Ear test / Teste de ouvido](../specs/native-audio-route-f/issues/04-approve-trio-route-f-intros-by-ear.md#resolution--resolução)

## Standing Idle Stage (2026-12-02)

Slot `$32`, SVC Table 18 ([spec](../specs/special-ops-idle-stance/spec.md), [tickets 01–04](../specs/special-ops-idle-stance/issues/04-declarations-playbook-skill-and-counts.md)), compiled template-free via `chunli_round.py`, `round_fighter.py` and `prepare_trio_route_f.py` (ADR 0005).

- **Standing Idle (`$000`):** SVC Animation `0`, **8 steps × 4 ticks = 32 ticks** (`[4, 4, 4, 4, 4, 4, 4, 4]`), restarting on step 7 (`END_RESTART`).
- **Silence:** 0 fighter-specific sound commands across all 8 steps (verified in the compiled script; runtime sound-queue silence during idle is carried as a Basic Combat check).
- **Switch recovery & standing turn (`$036`):** Uses the shared stationary `CMD_VELOCITY_ZERO` (`$02`) brake and one-shot `END_HOLD` turn pattern ([playbook §1](../playbooks/idle-stance.md#1-stage-overview--done-criteria--visão-geral-e-critérios-de-conclusão)), eliminating the earlier 522-tick standing-turn stall on P1 after the second simultaneous switch so incoming Chun-Li settles into Standing Idle in 21 ticks with 0 turn ticks ([issue 01](../specs/special-ops-idle-stance/issues/01-return-to-standing-idle-after-switches.md#resolution--resolução)). Standing turn `$036` was corrected from SVC `$1A` (standing guard start) to SVC `$18` (`$028CB6`) in [trio diagnosis ticket 02](../specs/trio-runtime-bug-diagnosis/issues/02-fix-crouch-mapping-and-audit-svc-indices.md#resolution).
- **Evidence & owner approval:**
  - `match.idle_native_replay`: 2 full 32-tick cycles + restart verified on P2 (`round-intro-30.txt`) and P1 (`round-intro-32.txt`) from combat-release anchor tick `4666`, palette word `0070` (default colour), floor height `0`, across `cand-intro`, `cand-idle-integrated` (`271-pd.bin` SHA-256 `def92aab0fd8463f8e663dee55fd98992fe92eb7d36258bcea90136c8551f82a`, `route-f.bin` SHA-256 `9076871beac3547a4274ead1db884e119908ec5eddd86dc765ab37f8d3f5ef6d`), and `cand-crouch-fix`.
  - `match.idle_proof`: 16/16 switch segments passed (21-tick return, 0 turn ticks, facing opponent).
  - Side-by-side SVC comparison clip: `private/work/special-ops-idle-stance/clips/postura-parada-chunli.html` / `.webp` — SVC `q.2737` (clock started `2724`) ↔ KOF `q.4666` (32 ticks, 8 steps, 48 frames, 3× Foot-Origin Light Table at `(80, 204)`).
  - Owner approved the clips and `cand-idle-integrated` on 2026-12-02 ([issue 03](../specs/special-ops-idle-stance/issues/03-comparison-clips-candidate-and-rehearsal.md#resolution--resolução)), and confirmed the trio's neutral crouch on `cand-crouch-fix` (which also carries the statically verified `$18` standing turn) on 2026-12-02.
- **Playbook, skill & counts:** [Standing Idle playbook](../playbooks/idle-stance.md), [stage skill](../../.agents/skills/import-stage-idle-stance/SKILL.md), [Stage 3 closing ledger](../playbooks/stage-counts.md#standing-idle-closing-ledger-2026-12-02--registro-de-fechamento-da-postura-parada).

_PT-BR: Etapa de Postura Parada (02/12/2026) — Slot `$32`, Tabela 18 do SVC, compilação limpa ADR 0005:_
- _**Postura Parada (`$000`):** Animação `0` do SVC, **8 passos × 4 ticks = 32 ticks** (`[4, 4, 4, 4, 4, 4, 4, 4]`), reiniciando no passo 7 (`END_RESTART`)._
- _**Silêncio:** 0 comandos de som próprios nos 8 passos do roteiro compilado (a checagem da fila de som em execução segue como nota para o Combate Básico)._
- _**Retorno após troca e virada em pé (`$036`):** usa o padrão compartilhado de frenagem (`CMD_VELOCITY_ZERO`) e virada única (`END_HOLD`) do roteiro §1, eliminando o travamento anterior de 522 ticks no J1 após a segunda troca simultânea e estabilizando a Postura Parada em 21 ticks e 0 ticks de virada. A virada em pé `$036` foi corrigida de `$1A` (defesa em pé) para `$18` (`$028CB6`) no [ticket 02 do diagnóstico](../specs/trio-runtime-bug-diagnosis/issues/02-fix-crouch-mapping-and-audit-svc-indices.md#resolução-em-português)._
- _**Evidências e aprovação:** `idle_native_replay` verde em P2 (`round-intro-30.txt`) e P1 (`round-intro-32.txt`) a partir da âncora `4666` (paleta `0070`, altura `0`; `cand-idle-integrated` com hashes SHA-256 acima), `idle_proof` 16/16 verde e clipe lado a lado `postura-parada-chunli.html` / `.webp` (SVC `q.2737` ↔ KOF `q.4666`, 48 quadros, Mesa de Luz 3× em `(80, 204)`). Clipes e `cand-idle-integrated` aprovados pelo dono em 02/12/2026; agachar neutro confirmado em `cand-crouch-fix` (que também traz a virada `$18` verificada estaticamente) em 02/12/2026._
