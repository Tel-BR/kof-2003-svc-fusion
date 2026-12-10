# Stage Counts: Comparative Metrics / Contagens das Etapas: Métricas Comparativas

_A sourced comparison between Import Round 1 (Guile, Dhalsim, Chun-Li) and future Round 2 (Ryu, Ken, Dan), to measure whether Stage Playbooks reduce rework, rejections and inferences. Round 2 has not started; no improvement is established yet._

_PT-BR: Comparação com fontes entre a rodada 1 e a futura rodada 2 para medir se os roteiros reduzem retrabalho, reprovações e inferências. A rodada 2 não começou; ainda não há melhora demonstrada._

---

## Metrics Key / Legenda das Métricas

For each stage and fighter, four metrics are recorded:

- **T (Tests / Testes)**: Total automated red/green tests written for the stage. / _Total de testes red/green automatizados escritos para a etapa._
- **E (Edits / Edições)**: Code edits made after the first green test pass (rework indicator). / _Edições no código após a primeira passagem em verde dos testes (indicador de retrabalho)._
- **R (Rejections / Reprovações)**: Stages/assets rejected by the owner during sensory proof (screenshot, clip, in-game). / _Reprovações pelo dono durante a prova sensorial (print, clipe ou jogo aberto)._
- **I (Inferences / Inferências)**: Facts or behaviors left assumed/inferred rather than verified from donor captures or code. / _Fatos ou comportamentos assumidos/inferidos em vez de verificados em capturas do doador ou código._

`?` means not recorded; `≥n` is a documented lower bound, not an exact total;
`—` means not started. Zero is used only for a verified zero. Shared tests,
corrections and rejection events are counted once in the round total, even when
they affect all fighters. Test counts are pytest cases including parameterization,
not executions or source functions. A snapshot of existing tests does not prove
each case's historical red/green sequence. Never infer edit counts from commits.

_PT-BR: `?` = não registrado; `≥n` = mínimo documentado, não total exato;
`—` = não iniciado. Zero só representa zero verificado. Trabalho compartilhado
entra uma vez no total da rodada, mesmo afetando todos. Testes são casos pytest,
incluindo parametrizações, não execuções ou funções. A bateria existente não
comprova o histórico red/green de cada caso. Commits não medem edições._

---

## Comparative Matrix / Matriz Comparativa

| Import Stage / Etapa de Importação | Metric | Guile ($30) | Dhalsim ($31) | Chun-Li ($32) | Round 1 Total | Ryu ($33) | Ken ($34) | Dan ($35) | Round 2 Total |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **01. Selection** (grid, names, portraits, icons & order) | T / E / R / I | 5 / ? / ≥1 / 1 | 5 / ? / ≥2 / 1 | 4 / ? / ≥1 / 1 | **32 / ≥4 / ≥2 / 3** | — / — / — / — | — / — / — / — | — / — / — / — | **— / — / — / —** |
| **02. Pre-fight & Intro** (order, leader, HUD, intro & voice) | T / E / R / I | ≥21 / ≥1 / ≥1 / ≥0 | 14 / 3 / 2 / 0 | 3 / 0 / 0 / 0 | **≥73 / ≥18 / ≥3 / ≥1** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **03. Idle Stance** (frame-by-frame) | T / E / R / I | 11 / ? / 0 / 0 | 8 / ? / 0 / 0 | 8 / ? / 0 / 0 | **85 / ? / 0 / 2** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **04. Basic Combat** (KO & team flow, movement & boxes, normals, reactions, knockdown & dizzy, guard, win & time-over pose) | T / E / R / I | ≥3 / ? / ≥0 / ≥0 | ≥3 / ? / ≥0 / ≥0 | ≥3 / ? / ≥0 / ≥1 | **≥185 / ≥35 / ≥2 / ≥1** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **05. Throws** (normal & command grabs, received grabs) | T / E / R / I | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **06. Specials & Projectiles** | T / E / R / I | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **07. Supers & Leader Super** | T / E / R / I | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **08. KOF Systems** (rolls, GC, shift, MAX) | T / E / R / I | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **09. Victory** (win screen) | T / E / R / I | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **RECORDED TOTALS / TOTAIS REGISTRADOS** | **T / E / R / I** | **≥40 / ≥1 / ≥2 / ≥1** | **≥30 / ≥3 / ≥4 / ≥1** | **≥18 / ≥0 / ≥1 / ≥2** | **≥375 / ≥57 / ≥7 / ≥7** | **— / — / — / —** | **— / — / — / —** | **— / — / — / —** | **— / — / — / —** |

Unfilled later-stage cells (`-`) also mean not started. Order **art** is already
part of selection; later pre-fight work concerns behavior, leader and intro. The rows
follow the map's stage order (owner, updated 2026-12-03): Basic Combat replaced the
planned movement, normals and reactions rows and took in the win pose, so the victory
row keeps only the win screen. Fighter cells of Basic Combat hold only counts recorded
for one fighter; most tickets recorded one total, counted in the round.

_PT-BR: Os `-` das etapas posteriores também significam não iniciado. A arte da
ordem já pertence à seleção; pré-luta futura cobre comportamento, líder e intro. As
linhas seguem a ordem das etapas do mapa (dono, atualizada em 03/12/2026): o Combate
Básico substituiu as linhas previstas de movimento, normais e reações e absorveu a
pose de vitória, então a linha de vitória fica só com a tela. As células por lutador
do Combate Básico trazem só contagens registradas para um lutador; a maioria dos
tickets registrou um total, contado na rodada._

## Round 1 Selection Ledger (2026-11-24) / Registro da seleção da rodada 1

| Attribution / Atribuição | T | E | R | I | Source / Fonte |
|---|---:|---:|---:|---:|---|
| Guile `$30` | 5 | ? | ≥1 shared grid rejection | 1 | [Closing ticket 04](../specs/special-ops-selection/issues/04-guile-selection-assets.md), `test_selection_guile.py` |
| Dhalsim `$31` | 5 | ? | ≥1 identity correction + ≥1 shared grid rejection | 1 | [Closing ticket 05](../specs/special-ops-selection/issues/05-dhalsim-selection-assets.md), `test_selection_dhalsim.py` |
| Chun-Li `$32` | 4 | ? | ≥1 shared grid rejection | 1 | [Closing ticket 06](../specs/special-ops-selection/issues/06-chunli-selection-assets.md), `test_selection_chunli.py` |
| Shared alphabet + installer | 8 | ≥4 shared integration corrections | 1 shared grid event, already attributed above | — | [Integration record](../specs/special-ops-selection/verification.md); `test_selection_alphabet.py` (6), `test_selection_install.py` (2) |
| Shared theme + proof runner | 10 | ? | ? | ? | [Ticket 07](../specs/special-ops-selection/issues/07-visual-proof-and-candidate.md); `test_selection_theme.py` (5), `test_selection_runner.py` (5) |

**T:** 5 + 5 + 4 fighter cases + 6 alphabet + 2 installer = the historical 22-case
selection battery. Five theme and five runner cases bring the current focused
battery to **32**, executed successfully during ticket 08. Chun-Li's historical
“10 tests” included the six shared alphabet cases; they are not ten exclusive
Chun-Li tests. The pre-existing `test_selection_table.py` is a separate regression,
not a newly written test charged to this stage.

**E:** the three closing tickets explicitly record four shared integration
corrections: directory index zero, held-step termination, foreground label and
bottom-anchored grid. They do not provide a complete per-fighter edit log, and
ticket 07 adds no exact edit count. Therefore `≥4` is the round's recorded minimum;
per-fighter E remains unknown. This is historical evidence, not a new counting
unit equating one correction to every individual edit it required.

**R:** one owner correction rejected the Sagat/Dhalsim source identity and one
rejected the inverted grid adjustment. The grid event affected all three, so
per-fighter lower bounds sum to four involvements but the round has **≥2 distinct
events**. Later owner crop/style requests were recorded without a rejection count;
do not relabel every request as a rejection or invent a final zero.

**I:** the closing tickets each retain one visual-coverage inference: the common
native icon frame is assumed correct at every picked-box position without a
separate still before the final-pick transition. This is one kind of gap with
three fighter instances. Ticket 07 records approval of its three PNGs, but no
per-fighter all-position matrix resolving that gap; keep **3 recorded inferences**.
No additional inferred-fact inventory was recorded for ticket 07, so this is not
a claim that every other selection behavior has been exhaustively verified.

Ticket 08 changes documentation only: no new behavior tests, no code-edit
red/green cycle and no new owner proof session. Its validation does not alter
the historical R/I ledger. Future work records actual counts at closure in each
ticket and mirrors them here with evidence and shared attribution.

_PT-BR:_

_T: 5 + 5 + 4 casos próprios, 6 do alfabeto e 2 do instalador explicam os 22
históricos. Tema e executor acrescentam 10, chegando aos 32 executados no ticket
08. Os “10 da Chun-Li” incluíam 6 compartilhados, não dez exclusivos. O teste
antigo da tabela de seleção fica na regressão, sem cobrança como teste novo._

_E: há quatro correções compartilhadas registradas: índice zero do diretório,
terminador, primeiro plano do nome e âncora da grade. O histórico não traz o total
de edições por lutador nem o total posterior do ticket 07. Portanto a rodada fica
com mínimo `≥4`, e cada lutador com `?`; correção não equivale a cada edição individual._

_R: o dono corrigiu a identidade Sagat/Dhalsim e reprovou o deslocamento invertido
da grade. A grade afetou os três; há quatro participações, mas só dois eventos
distintos documentados. Pedidos posteriores de recorte e estilo não receberam
contagem de reprovação e não foram reclassificados silenciosamente._

_I: cada ticket conserva uma inferência sobre todas as posições das caixas antes
da última escolha: três instâncias da mesma lacuna. O ticket 07 aprovou três PNGs,
sem registrar uma matriz de todas as posições por lutador que encerre essa lacuna.
Mantêm-se 3 inferências registradas; isso não afirma cobertura exaustiva dos demais
comportamentos. O inventário adicional do ticket 07 não foi registrado._

_O ticket 08 só altera documentação: nenhum teste novo de comportamento, ciclo de
edição de código ou prova nova do dono. Sua validação não muda R/I históricos.
Trabalhos futuros anotam as contagens reais no fechamento do ticket e nesta tabela,
sempre com evidência e atribuição compartilhada._


## Partial pre-fight work (2026-11-25) / Trabalho parcial de pré-luta

| Attribution / Atribuição | T | E | R | I | Source / Fonte |
|---|---:|---:|---:|---:|---|
| Order Select & leader registration | 5 | 0 | 0 | 0 | [Closed ticket 01](../specs/special-ops-pre-fight-intro/issues/01-order-select-and-leader-registration.md); `test_order_leader_registration.py` (5) |
| Match object allocation & standby setup | 5 | 1 | 0 | 0 | [Closed ticket 03](../specs/special-ops-pre-fight-intro/issues/03-match-object-allocation-and-standby-setup.md); `test_match_object_allocation.py` (5) |
| Guile ($30) intro animation & safe VROM voice | 5 | 0 | 0 | 0 | [Closed ticket 04](../specs/special-ops-pre-fight-intro/issues/04-guile-intro-animation-and-voice.md); `test_guile_intro_animation_voice.py` (5) |
| Dhalsim ($31) intro animation (voice deferred to ticket 10) | 6 | 0 | 0 | 0 | [Closed ticket 05](../specs/special-ops-pre-fight-intro/issues/05-dhalsim-intro-animation-and-voice.md); `test_dhalsim_intro_animation.py` (6) |
| Chun-Li ($32) intro animation & safe VROM voice | 3 | 0 | 0 | 0 | [Closed ticket 06](../specs/special-ops-pre-fight-intro/issues/06-chunli-intro-animation-and-voice.md); `test_chunli_round.py` (2), `test_intro_voice_runtime.py` (1) |
| HUD alphabet, not yet installed | 0 | 1 | — | ? | [Open ticket 02](../specs/special-ops-pre-fight-intro/issues/02-match-hud-name-plates-and-leader-indicator.md) |

The 3 new parametrized cases for ticket 02 were not confirmed red/green: the initial run
failed during collection. Tickets 01, 03, 04, 05 and 06 are verified closed; ticket 05's animation
half adds 6 (voice transferred to ticket 10), ticket 06 adds 3, 24 red/green tests total. Dhalsim's E=0 counts
production-code rework after first green (none); the code review's extra coverage test is
counted in T. Its visual inference resolved to I=0 upon the owner's playable Rehearsal confirmation.
Chun-Li's owner confirmation of salute, voice and stance closes ticket 06 with E=0, R=0 and I=0.
These are partial counts, not a completed stage total; sensory proof and
remaining behavior have not been evaluated. / _Os 3 novos casos parametrizados do ticket 02 não foram confirmados red/green: a execução inicial falhou durante a coleta. Os tickets 01, 03, 04, 05 e 06 estão verificados e fechados; a metade da animação do ticket 05 acrescenta 6 (voz transferida para o ticket 10), o ticket 06 acrescenta 3, 24 testes red/green no total. O E=0 do Dhalsim conta retrabalho de código de produção após o primeiro verde (nenhum); o teste extra de cobertura da revisão entra em T. A inferência visual foi resolvida para I=0 com a confirmação sensorial do dono no Ensaio. A confirmação pelo dono da saudação, voz e postura da Chun-Li fecha o ticket 06 com E=0, R=0 e I=0. Contagens parciais, não o total da etapa; prova sensorial e comportamento restante ainda não foram avaliados._

## Round intro lifecycle (2026-11-26) / Ciclo da intro de round

| Attribution / Atribuição | T | E | R | I | Source / Fonte |
|---|---:|---:|---:|---:|---|
| Shared registration and trio runtime proof / Registro compartilhado e prova do trio | 7 | 2 | 0 | 0 | [Closed ticket 07](../specs/special-ops-pre-fight-intro/issues/07-announcer-sync-and-neutral-transition.md) |

T counts four installer tests and three headless replay tests (Guile, Dhalsim, Chun-Li in `cand-chunli-intro`). E counts the cutscene skip guard and registry validation added after the first passing replay. R counts zero rejections. I counts zero inferences with the automated verification of locked inputs, state $000 transition, control responsiveness and dormant $0C1 reserves across all three fighters. / _T conta quatro testes do instalador e três testes de replay headless (Guile, Dhalsim e Chun-Li no `cand-chunli-intro`). E conta o bloqueio do atalho de pular a cena e a validação do registro feitos após o primeiro replay verde. R conta zero reprovações. I conta zero inferências com a verificação automatizada de comandos bloqueados, transição para o estado $000, resposta dos controles e reservas em $0C1 inativos para os três lutadores._

## Headless visual proof (2026-11-27) / Prova visual headless

| Attribution / Atribuição | T | E | R | I | Source / Fonte |
|---|---:|---:|---:|---:|---|
| Headless visual proof runner / Executor da prova visual headless | 2 | 3 | 0 | 0 | [Open ticket 08](../specs/special-ops-pre-fight-intro/issues/08-visual-proof-candidate-and-rehearsal.md). Two confirmed red/green cases of five passing command tests. Visual and audio acceptance pending. / _Dois ciclos red/green confirmados de cinco testes do comando que passaram. Aceite visual e sonoro pendente._ |

## Match HUD installation (2026-11-27) / Instalação do HUD da luta

| Attribution / Atribuição | T | E | R | I | Source / Fonte |
|---|---:|---:|---:|---:|---|
| Trio name plates and active leader indicator / Placas do trio e indicador do líder ativo | 4 | 7 | 0 | 0 | [Closed ticket 02](../specs/special-ops-pre-fight-intro/issues/02-match-hud-name-plates-and-leader-indicator.md). Owner approved the hyphen and indicator. Both sides passed the local draw proof. Playable trio integration belongs to ticket 08. / _O dono aprovou o hífen e o indicador. A prova local passou nos dois lados. A integração jogável do trio segue no ticket 08._ |

## Leader marker restoration (2026-11-27) / Restauração do indicador de líder

| Attribution / Atribuição | T | E | R | I | Source / Fonte |
|---|---:|---:|---:|---:|---|
| Restore leader marker to life bar / Restaurar indicador de líder para a barra | ≥1 | ? | ? | ? | [Closed ticket 11](../specs/special-ops-pre-fight-intro/issues/11-restore-leader-marker-to-life-bar.md). One confirmed red/green draw test covers leader tags and name rows. The native replay confirms the highlight disappears and returns on both sides. / _Um teste de desenho com falha e correção comprovadas cobre as trocas de líder e os nomes. O replay nativo confirma que o destaque desaparece e retorna nos dois lados._ |

## Dhalsim round intro reintegration (2026-11-28) / Reintegração da intro de round do Dhalsim

| Attribution / Atribuição | T | E | R | I | Source / Fonte |
|---|---:|---:|---:|---:|---|
| Reintegration from approved Selection / Reintegração a partir da Seleção aprovada | 2 | 2 | 0 | 0 | [Closed ticket 13](../specs/special-ops-pre-fight-intro/issues/13-reintegrate-dhalsim-round-intro.md). Two red/green CLI tests cover explicit silence and rejection of a non-boolean setting. Two validation edits followed the first green. The existing runtime test passed with both reserves. / _Dois testes de CLI com falha e correção comprovadas cobrem o silêncio explícito e a rejeição de uma opção que não seja booleana. Duas edições de validação vieram após o primeiro teste passar. O teste de execução existente passou com os dois reservas._ |

## Guile round-start voice (2026-11-29) / Voz de início de round do Guile

| Attribution / Atribuição | T | E | R | I | Source / Fonte |
|---|---:|---:|---:|---:|---|
| Guile `$30` voice installer, voiced intro and runtime comparison / Instalador da voz, intro com voz e comparação em execução | 16 | 1 | ≥1 | 0 | [Closed ticket 04](../specs/special-ops-pre-fight-intro/issues/04-guile-intro-animation-and-voice.md); `test_intro_voice.py` (12), `test_guile_round.py` (3), `test_intro_voice_runtime.py` (1) |
| Shared YM2610 key-on trace / Registro compartilhado de amostras do YM2610 | 11 | 0 | — | 0 | `test_ym_trace.py` (8), `test_ym_trace_hook.py` (3) |

E counts the change from M1 row 1 to row 2 and the argument guard made after the first green, once the trace showed row 1 reaching the driver as a system command. R counts the owner's 2026-11-26 rejection of the announcer in `cand-guile`. The owner approved `cand-guile-voice` in play on 2026-11-29. / _E conta a troca da linha 1 para a 2 da M1 e a proteção do argumento, feitas depois do primeiro verde, quando o registro mostrou a linha 1 chegando ao driver como comando de sistema. R conta a reprovação do narrador no `cand-guile` em 26/11/2026. O dono aprovou o `cand-guile-voice` jogando em 29/11/2026._

## Dhalsim round-start voice placement (2026-11-29) / Alocação da voz de início de round do Dhalsim

| Attribution / Atribuição | T | E | R | I | Source / Fonte |
|---|---:|---:|---:|---:|---|
| Dhalsim `$31` two-part Route B voice installer, voiced declaration and runtime comparison / Instalador da voz em duas partes na Rota B, declaração com voz e comparação em execução | 6 | 1 | 0 | 0 | [Ticket 10](../specs/special-ops-pre-fight-intro/issues/10-dhalsim-intro-voice-placement.md); `test_intro_voice.py` (2), `test_dhalsim_round.py` (3), `test_intro_voice_runtime.py` (1) |

T counts two new unit tests in `test_intro_voice.py` (split V2+V1 placement and Dhalsim declaration), three declaration and coexistence tests in `test_dhalsim_round.py`, and the `dhalsim` runtime trace comparison case in `test_intro_voice_runtime.py`. E=1 counts moving the leading step-0 trigger to display step 1 and the continuation from step 5 to step 6 after the YM2610 runtime trace showed a step-0 sound request firing during `$023BEA` match initialization on frame 4502 and delaying the stage BGM start by 2 frames. With display steps 1 and 6 (25 ticks apart), both parts play on ADPCM-A channel 3 (frames 4517 and 4542) and every native sound and interruption is unchanged. R=0 and I=0. / _T conta dois novos testes unitários em `test_intro_voice.py` (alocação dividida V2+V1 e declaração do Dhalsim), três testes de declaração e coexistência em `test_dhalsim_round.py` e o caso parametrizado `dhalsim` de comparação em execução em `test_intro_voice_runtime.py`. E=1 conta o deslocamento do disparo inicial do passo 0 para o passo 1 e da continuação do passo 5 para o passo 6 após o registro do YM2610 mostrar que um pedido de som no passo 0 dispara durante a inicialização da luta (`$023BEA`) no quadro 4502 e atrasa o início da música do cenário em 2 quadros. Com os passos 1 e 6 (25 ticks de intervalo), as duas partes tocam no canal 3 do ADPCM-A (quadros 4517 e 4542) e todos os sons e interrupções nativos permanecem inalterados. R=0 e I=0._

## Pre-fight & Intro closing ledger (2026-11-30) / Registro de fechamento da pré-luta e intro

This table consolidates Stage 2 from the counts recorded in each ticket or, where a ticket carries none, in the dated sections above. The matrix row uses this table. `n/a` marks a metric that does not apply to the row. [Ticket 09](../specs/special-ops-pre-fight-intro/issues/09-stage-playbook-skill-and-counts.md) · [Stage playbook](pre-fight-intro.md)

_PT-BR: Esta tabela consolida a etapa 2 a partir das contagens registradas em cada ticket ou, quando o ticket não traz nenhuma, nas seções datadas acima. A matriz usa esta tabela. `n/a` marca uma métrica que não se aplica à linha._

| Attribution / Atribuição | T | E | R | I | Source / Fonte |
|---|---:|---:|---:|---:|---|
| Shared: Order Select and leader registration / Ordem e líder | 5 | 0 | 0 | 0 | [Ticket 01](../specs/special-ops-pre-fight-intro/issues/01-order-select-and-leader-registration.md) |
| Shared: HUD alphabet, partial (2026-11-24) / Alfabeto do HUD, parcial | 0 | 1 | ? | ? | [Ticket 02](../specs/special-ops-pre-fight-intro/issues/02-match-hud-name-plates-and-leader-indicator.md), first comment |
| Shared: HUD installation / Instalação do HUD | 4 | 7 | 0 | 0 | Ticket 02, 2026-11-27 |
| Shared: match objects and standby / Objetos da luta e reservas | 5 | 1 | 0 | 0 | [Ticket 03](../specs/special-ops-pre-fight-intro/issues/03-match-object-allocation-and-standby-setup.md) |
| Guile `$30`: intro animation / animação da intro | 5 | 0 | 0 | 0 | [Partial pre-fight section](#partial-pre-fight-work-2026-11-25--trabalho-parcial-de-pré-luta) (2026-11-25); [ticket 04](../specs/special-ops-pre-fight-intro/issues/04-guile-intro-animation-and-voice.md) carries no count for this slice |
| Guile `$30`: voice and runtime comparison / voz e comparação | 16 | 1 | ≥1 | 0 | Ticket 04, 2026-11-29 |
| Shared: YM2610 key-on trace / Registro do YM2610 | 11 | 0 | n/a | 0 | Ticket 04, 2026-11-29 |
| Guile `$30`: reintegration / reintegração | ? | ? | ? | ? | [Ticket 12](../specs/special-ops-pre-fight-intro/issues/12-reintegrate-guile-round-intro.md) records no counts |
| Dhalsim `$31`: intro animation / animação da intro | 6 | 0 | 0 | 0 | [Ticket 05](../specs/special-ops-pre-fight-intro/issues/05-dhalsim-intro-animation-and-voice.md) |
| Dhalsim `$31`: two-part voice / voz em duas partes | 6 | 1 | 0 | 0 | [Ticket 10](../specs/special-ops-pre-fight-intro/issues/10-dhalsim-intro-voice-placement.md) |
| Dhalsim `$31`: reintegration / reintegração | 2 | 2 | 0 | 0 | [Ticket 13](../specs/special-ops-pre-fight-intro/issues/13-reintegrate-dhalsim-round-intro.md) |
| Dhalsim `$31`: candidate rejections / reprovações de candidato | n/a | n/a | 2 | n/a | [Ticket 08](../specs/special-ops-pre-fight-intro/issues/08-visual-proof-candidate-and-rehearsal.md), 2026-11-25 and 2026-11-26 |
| Chun-Li `$32`: intro, voice and stance / intro, voz e postura | 3 | 0 | 0 | 0 | [Partial pre-fight section](#partial-pre-fight-work-2026-11-25--trabalho-parcial-de-pré-luta) (2026-11-29), mirrored in [ticket 06](../specs/special-ops-pre-fight-intro/issues/06-chunli-intro-animation-and-voice.md) on 2026-11-30 |
| Shared: frame-bank extension to slot `$32` / Extensão do banco de quadros | ? | ? | ? | ? | Ticket 06, 2026-11-26 comment; commit `4954340` added 2 cases without a recorded red/green |
| Shared: round lifecycle and trio replay / Ciclo do round e replay do trio | 7 | 2 | 0 | 0 | [Round intro section](#round-intro-lifecycle-2026-11-26--ciclo-da-intro-de-round): four installer and three replay cases, I=0. [Ticket 07](../specs/special-ops-pre-fight-intro/issues/07-announcer-sync-and-neutral-transition.md) records T=5, E=2, R=0 before its batch registration and no I |
| Shared: proof runner / Executor de provas | 2 | 3 | 0 | 0 | Ticket 08, 2026-11-27 |
| Shared: Selection-plus-HUD check / Conferência Seleção e HUD | 0 | 0 | ? | ? | Ticket 08, 2026-11-27 |
| Shared: teammate standby, jump-out and final capture / Guarda e salto dos parceiros e captura final | ? | ? | ? | ? | Ticket 08 resolution records no counts; commits `cf7125f` and `b90533e` change 3 existing cases |
| Shared: life-bar leader highlight / Destaque na barra | ≥1 | ? | ? | ? | [Ticket 11](../specs/special-ops-pre-fight-intro/issues/11-restore-leader-marker-to-life-bar.md) |
| Shared: recovered Rehearsal / Ensaio recuperado | ? | ? | ? | ? | [Ticket 14](../specs/special-ops-pre-fight-intro/issues/14-publish-recovered-rehearsal-candidate.md) records no counts; commit `be56e86` added 3 cases |
| Shared: clean trio composition / Composição limpa do trio | ? | ? | ? | ? | [Composition spec](../specs/special-ops-trio-composition/spec.md) tickets 01–03 record no counts; `test_match_install.py` collects 71 cases on 2026-11-30 |
| Shared: stage closure audit / Auditoria do fechamento | 0 | 0 | 0 | 0 | Ticket 09: the leader combat flag probe record in [ticket 15](../specs/special-ops-pre-fight-intro/issues/15-capture-hud-proof-after-the-hud-appears.md) explains its absence, resolving I=0 |
| Shared: HUD capture proof and leader flag probe / Prova do HUD e sonda da flag de líder | 3 | 0 | 0 | 0 | [Ticket 15](../specs/special-ops-pre-fight-intro/issues/15-capture-hud-proof-after-the-hud-appears.md): 3 red/green cases in `test_intro_proof.py`, verified plates in `cand-intro` |

**T:** Guile 5 + 16 = 21, Dhalsim 6 + 6 + 2 = 14, Chun-Li 3, shared 5 + 4 + 5 + 11 + 7 + 2 + 1 + 3 = 38, for a round minimum of **76**. Guile's 21 is a lower bound because ticket 12 is unrecorded. Three of Guile's five animation-ticket cases were removed with the retired `patch_voice_sample.py` on 2026-11-30, and `test_guile_intro_animation_voice.py` now collects 2. Tests written stay counted. Slices without recorded counts (the frame-bank extension, the final ticket 08 changes, the recovered Rehearsal and composition) are excluded.

**E:** Guile 1, Dhalsim 3, Chun-Li 0, shared 14, for a round minimum of **18**. Edits are taken from the tickets and are never inferred from commits.

**R:** three distinct owner rejections are recorded. On 2026-11-25, `cand-selection` played a wrong, doubled voice and a silhouette for Dhalsim. On 2026-11-26, `cand-intro` showed no Dhalsim intro. Also on 2026-11-26, `cand-guile` changed the announcer and played wrong crouch and button reactions for Guile. The two Dhalsim events came from candidate integration (ticket 08), not from his animation ticket. They are attributed to Dhalsim as the fighter involved and are counted once in the round. Owner requests that were not recorded as rejections stay out. The round value is **≥3**.

**I:** every slice with a recorded I closed at 0. Dhalsim's animation inference resolved to 0 with the owner's in-game approval. Ticket 15 records the probe disassembly and runtime log explaining that `+$15D` bit 3 is set only by opcode `0xF0` during special moves (LDMs), remaining `0x00` in neutral/intro, resolving the inference to 0. Unrecorded slices keep the round at **≥0**.

**Owner proof at closure:**
- **Approved in play:** Guile's intro and voice (`cand-guile-voice`), Dhalsim's intro animation and Chun-Li's salute, voice and stance (`cand-chunli-intro`), all on 2026-11-29.
- **Confirmed on 2026-11-30:** the HUD plates in the current `cand-intro`.
- **Approved in play on 2026-11-30:** Dhalsim's two-part voice and the teammates' standby and jump-out in `cand-intro`. [Owner sign-off](../wayfinder/special-ops-trio/tickets/13-confirm-pre-fight-intro-handoff.md)
- **Visual proof published:** the published `match-hud-plates.png` shows each leader's fix-layer name plate and white life-bar highlight in `cand-intro` ([ticket 15](../specs/special-ops-pre-fight-intro/issues/15-capture-hud-proof-after-the-hud-appears.md)).

_PT-BR:_

_**T:** Guile 21, Dhalsim 14, Chun-Li 3 e compartilhados 38, mínimo de **76** na rodada. O valor do Guile é mínimo porque o ticket 12 não registrou contagens. Três dos cinco casos do ticket de animação do Guile saíram com o `patch_voice_sample.py` aposentado em 30/11/2026, e o arquivo agora coleta 2. Testes escritos continuam contados. Frações sem contagens registradas (extensão do banco de quadros, mudanças finais do ticket 08, Ensaio recuperado e composição) ficam fora._

_**E:** Guile 1, Dhalsim 3, Chun-Li 0 e compartilhados 14, mínimo de **18**. Edições vêm dos tickets e nunca são deduzidas de commits._

_**R:** há três reprovações distintas registradas. Em 25/11, o `cand-selection` tocou voz errada e dobrada e mostrou silhueta para o Dhalsim. Em 26/11, o `cand-intro` não mostrou a intro do Dhalsim. Também em 26/11, o `cand-guile` alterou o narrador e as reações de agachar e botões do Guile. As duas do Dhalsim vieram da integração do candidato (ticket 08) e são atribuídas a ele, contadas uma vez na rodada. Pedidos do dono que não foram registrados como reprovação ficam fora. A rodada fica com **≥3**._

_**I:** todas as frações com I registrado fecharam em 0. O registro de sonda do ticket 15 demonstra que o bit 3 de `+$15D` só é acionado pelo opcode `0xF0` de movimentos especiais (especiais de líder), permanecendo `0x00` no neutro e na intro, resolvendo a inferência para 0. A rodada fica com **≥0**._

_**Prova do dono no fechamento:**_
- _**Aprovados jogando** em 29/11: intro e voz do Guile, animação do Dhalsim e saudação, voz e postura da Chun-Li._
- _**Confirmado em 30/11:** o placar no `cand-intro` atual._
- _**Aprovados jogando em 30/11/2026:** a voz em duas partes do Dhalsim e a espera e o salto dos parceiros no `cand-intro`. [Aceite do dono](../wayfinder/special-ops-trio/tickets/13-confirm-pre-fight-intro-handoff.md)_
- _**Prova visual publicada:** o `match-hud-plates.png` publicado exibe a placa de nome na camada fixa e o destaque branco na barra de cada líder no `cand-intro` ([ticket 15](../specs/special-ops-pre-fight-intro/issues/15-capture-hud-proof-after-the-hud-appears.md))._

## Native Audio Route Ledger / Registro da Rota de Áudio Nativa

| Attribution / Atribuição | T | E | R | I | Source / Fonte |
|---|---:|---:|---:|---:|---|
| Shared Route F preparation and single-voice playback / Preparo compartilhado e reprodução de uma voz pela Rota F | 8 | ≥5 | 0 | 0 | [Route F ticket 01](../specs/native-audio-route-f/issues/01-play-one-route-f-sample.md#resolution) |
| Independent voices and effects through Route F / Vozes e efeitos independentes pela Rota F | 12 | ≥3 | 0 | 1 | [Route F ticket 02](../specs/native-audio-route-f/issues/02-keep-route-f-voices-and-effects-independent.md#resolution) |
| Trio intros migrated to Route F and stock audio verified / Intros do trio migradas para a Rota F e som original verificado | 4 | ≥4 | 0 | 0 | [Route F ticket 03](../specs/native-audio-route-f/issues/03-migrate-trio-intros-and-restore-stock-audio.md#resolution--resolução) |
| Owner ear approval for all three Route F intros / Aceite de ouvido do dono para as três intros pela Rota F | 0 | 0 | 0 | 0 | [Route F ticket 04](../specs/native-audio-route-f/issues/04-approve-trio-route-f-intros-by-ear.md#resolution--resolução) |

Ticket 01's eight cases comprise seven preparation CLI cases and one full native
replay. Ticket 02 adds twelve full native replay cases. Ticket 03 adds one trio
CLI case and three normal-menu replay cases. The owner approved all three voices in ticket 04 on 2026-12-01.

_PT-BR: Os oito casos do ticket 01 são sete da CLI de preparo e um replay nativo
completo. O ticket 02 acrescenta doze replays nativos. O ticket 03 acrescenta
um caso da CLI do trio e três replays pelo menu normal. O dono aprovou as três vozes no
ticket 04 em 01/12/2026._

## Standing Idle closing ledger (2026-12-02) / Registro de fechamento da Postura Parada

This table consolidates Stage 3 (`special-ops-idle-stance`) across tickets 01–04. [Ticket 04](../specs/special-ops-idle-stance/issues/04-declarations-playbook-skill-and-counts.md) · [Stage playbook](idle-stance.md) · [Stage skill](../../.agents/skills/import-stage-idle-stance/SKILL.md)

_PT-BR: Esta tabela consolida a etapa 3 (`special-ops-idle-stance`) pelos tickets 01–04._

| Attribution / Atribuição | T | E | R | I | Source / Fonte |
|---|---:|---:|---:|---:|---|
| Guile `$30`: switch landing brake & turn hold / frenagem no pouso e virada | 1 | ? | 0 | 0 | [Ticket 01](../specs/special-ops-idle-stance/issues/01-return-to-standing-idle-after-switches.md); `test_round_fighter.py` (`[guile]`) |
| Dhalsim `$31`: switch landing brake & turn hold / frenagem no pouso e virada | 1 | ? | 0 | 0 | Ticket 01; `test_round_fighter.py` (`[dhalsim]`) |
| Chun-Li `$32`: switch landing brake & turn hold / frenagem no pouso e virada | 1 | ? | 0 | 0 | Ticket 01; `test_round_fighter.py` (`[chunli]`) |
| Shared: stationary velocity brake & switch-return proof / frenagem compartilhada e prova de trocas | 16 | ? | 0 | 1 | Ticket 01; `test_round_fighter.py` (3), `test_idle_proof.py` (13). `I=1`: standing turn `$036` is not triggered in live switch replay once `CMD_VELOCITY_ZERO` brings `turn_ticks` to 0 |
| Guile `$30`: 8×5 donor cycle & 4-step-restart guard / ciclo 8×5 e proteção contra reinício em 4 passos | 10 | ? | 0 | 0 | [Ticket 02](../specs/special-ops-idle-stance/issues/02-restore-guile-idle-and-trio-parity.md); `test_idle_cycles.py` (6), `test_idle_native.py` (4) |
| Dhalsim `$31`: 14-step/35-tick donor cycle / ciclo de 14 passos (35 ticks) | 7 | ? | 0 | 0 | Ticket 02; `test_idle_cycles.py` (5), `test_idle_native.py` (2) |
| Chun-Li `$32`: 8×4 donor cycle / ciclo 8×4 (32 ticks) | 7 | ? | 0 | 0 | Ticket 02; `test_idle_cycles.py` (5), `test_idle_native.py` (2) |
| Shared: synthetic & native idle parity verifiers and 6-leader battery / verificadores e bateria nativa 6/6 | 30 | ? | 0 | 1 | Ticket 02; `test_idle_replay.py` (9), `test_idle_native.py` (18), `test_idle_native_replay.py` (3). `I=1`: runtime sound-queue silence during idle is inferred from compiled scripts (0 sound words) |
| Shared: side-by-side SVC comparison clips & deterministic candidate hashing / clipes lado a lado e hashes | 12 | ? | 0 | 0 | [Ticket 03](../specs/special-ops-idle-stance/issues/03-comparison-clips-candidate-and-rehearsal.md); `test_idle_clips.py` (10), `test_prepare_trio_route_f.py` (2 new cases in `8d42404`) |
| Shared: declarations, playbook, skill, counts & map closure / fechamento documental | 0 | 0 | 0 | 0 | [Ticket 04](../specs/special-ops-idle-stance/issues/04-declarations-playbook-skill-and-counts.md) (documentation only) |

**T:** Guile 1 + 10 = 11, Dhalsim 1 + 7 = 8, Chun-Li 1 + 7 = 8, shared 16 + 30 + 12 = 58, for a Stage 3 total of **85** pytest cases. A snapshot of pytest cases does not prove each case's historical red/green sequence where tickets 01–03 omitted an explicit count log. Cross-reference (not double-counted here): [trio diagnosis ticket 02](../specs/trio-runtime-bug-diagnosis/issues/02-fix-crouch-mapping-and-audit-svc-indices.md#resolution) added 10 posture-index tests (`test_svc_posture_indices.py`), correcting standing turn `$036` from SVC `$1A` (standing guard start) to SVC `$18` (`$028CB6`) and barring unverified states in `round_tables`; those 10 cases belong to `trio-runtime-bug-diagnosis`.

**E:** Tickets 01–03 did not record post-first-green edit counts, and commits are never used to infer edits; ticket 04 is documentation-only (`E=0`). Stage 3 records `?`, leaving the Round 1 cumulative minimum unchanged at `≥22`.

**R:** Verified **0** rejections during Stage 3 implementation (tickets 01–04). On 2026-12-02 the owner inspected all three 3× Foot-Origin Light Table clips and approved both the clips and `cand-idle-integrated` on the first review, and confirmed the trio's neutral crouch in `cand-crouch-fix` (which also carries the statically verified `$18` standing turn) on 2026-12-02. (The earlier pre-countdown SVC anchor refresh occurred during wayfinding [ticket 14](../wayfinder/special-ops-trio/tickets/14-idle-stance-stage.md#reproduction--reprodução) prior to implementation.)

**I:** Two shared runtime inferences are explicitly recorded (**2** for Stage 3, `0` fighter-specific, bringing the Round 1 cumulative lower bound to `≥6`): (1) idle silence is proven on the compiled step scripts (`0` sound words), not on a live YM2610 / Route F sound-queue trace during the idle loop; (2) standing turn `$036` (`$1A→$18`) is verified statically against SVC `$028CB6`, but `CMD_VELOCITY_ZERO` prevents post-switch drift (`turn_ticks == 0`) so no current live replay executes `$036`. No separate exhaustive inference inventory was logged per slice in tickets 01–03. Engine-side automation limits (palette word `0070`/`0072` and `feet_from_floor == 0` checked against engine values rather than SVC pixels) were visually confirmed by the owner in the 3× Light Table clips and remain noted for Basic Combat.

_PT-BR:_

_**T:** Guile 1 + 10 = 11, Dhalsim 1 + 7 = 8, Chun-Li 1 + 7 = 8 e compartilhados 16 + 30 + 12 = 58, somando **85** casos pytest na Etapa 3. Uma fotografia dos casos pytest não comprova o histórico red/green de cada caso nos tickets 01–03 sem registro explícito. Referência cruzada sem dupla contagem: o [ticket 02 do diagnóstico](../specs/trio-runtime-bug-diagnosis/issues/02-fix-crouch-mapping-and-audit-svc-indices.md#resolução-em-português) acrescentou 10 testes em `test_svc_posture_indices.py`, corrigindo a virada em pé `$036` de `$1A` (defesa em pé) para `$18` (`$028CB6`) e bloqueando estados não verificados em `round_tables`; esses 10 casos pertencem à spec de diagnóstico._

_**E:** Os tickets 01–03 não registraram contagem de edições após o primeiro verde e commits não medem edições; o ticket 04 é apenas documentação (`E=0`). A Etapa 3 fica com `?`, mantendo o mínimo acumulado da rodada em `≥22`._

_**R:** **0** reprovações verificadas durante a implementação (tickets 01–04). Em 02/12/2026 o dono inspecionou a Mesa de Luz 3× dos três clipes e aprovou os clipes e o `cand-idle-integrated` de primeira, e confirmou o agachar neutro do trio no `cand-crouch-fix` (que também traz a virada `$18` verificada estaticamente) em 02/12/2026. (O ajuste anterior de âncora pré-contagem do SVC ocorreu durante o wayfinding no ticket 14, antes da implementação.)_

_**I:** Duas inferências compartilhadas em execução ficam registradas (**2** na Etapa 3, `0` específicas por lutador, levando o mínimo acumulado da rodada a `≥6`): (1) o silêncio da Postura Parada é provado nos scripts compilados (`0` comandos de som), não na fila de som em execução; (2) a virada em pé `$036` (`$1A→$18`) está verificada estaticamente em `$028CB6`, mas como `CMD_VELOCITY_ZERO` zera o deslizamento pós-troca (`turn_ticks == 0`), nenhum replay atual dispara `$036` em jogo. Não houve inventário exaustivo à parte nos tickets 01–03. Os limites de automação de paleta e pés em relação ao motor foram conferidos visualmente na Mesa de Luz 3× e seguem anotados para o Combate Básico._

## Basic Combat closing ledger (2026-12-10) / Registro de fechamento do Combate Básico

This table consolidates Stage 4 (`special-ops-basic-combat`) across tickets 01–11, from the counts recorded in each ticket's Resolution or dated comment. The matrix row uses this table. Native replay cases are listed in the source column and are not added to T, which counts pytest cases only. `n/a` marks a metric that does not apply to the row. [Ticket 11](../specs/special-ops-basic-combat/issues/11-fighter-declarations-stage-playbook-skill-and-counts.md) · [Stage playbook](basic-combat.md) · [Stage skill](../../.agents/skills/import-stage-basic-combat/SKILL.md)

_PT-BR: Esta tabela consolida a etapa 4 (`special-ops-basic-combat`) pelos tickets 01–11, a partir das contagens registradas na Resolução ou num comentário datado de cada ticket. A matriz usa esta tabela. Os casos de replay nativo ficam na coluna de fonte e não entram em T, que conta só casos pytest. `n/a` marca uma métrica que não se aplica à linha._

| Attribution / Atribuição | T | E | R | I | Source / Fonte |
|---|---:|---:|---:|---:|---|
| Guile `$30`: KO fall, lie-down and entry / queda, deitado e entrada | 3 | in shared | in shared | 0 | [Ticket 01](../specs/special-ops-basic-combat/issues/01-ko-fall-lie-down-and-next-teammate-entry.md#resolution--resolução); `test_round_fighter` KO/entry and `test_route_f_trio_runtime` `DOWN` and final-KO `$3106` |
| Dhalsim `$31`: KO fall, lie-down and entry / queda, deitado e entrada | 3 | in shared | in shared | 0 | Ticket 01 |
| Chun-Li `$32`: KO fall, lie-down and entry / queda, deitado e entrada | 3 | in shared | in shared | 0 | Ticket 01 |
| Shared: KO lifecycle, `DOWN` vs final `K.O.` voice / ciclo do KO e voz do `DOWN` × `K.O.` final | 3 | 4 | 2 | 0 | Ticket 01; `test_trio_fault_replay` `assess_ko` (3); 6 native red/green scenarios (`ko-p1`/`ko-p2` × 3) |
| Shared: last-fighter KO, round end, SVC win and time-over poses / último lutador, fim do round e poses de vitória e de tempo | 24 | 3 | 0 | 0 | [Ticket 02](../specs/special-ops-basic-combat/issues/02-last-fighter-ko-round-end-and-svc-win-pose.md#resolution--resolução); native `match.last_fighter_replay` (42 cases) |
| Chun-Li `$32`: `$152` win rows classed as voices / linhas `$152` classificadas como voz | 0 | 0 | 0 | 1 | Ticket 02: classed by the M1 priority byte `$20`, not confirmed by ear |
| Shared: ground movement, pushboxes and hurtboxes / movimento no chão e caixas | 43 | ≥6 | 0 | 0 | [Ticket 03](../specs/special-ops-basic-combat/issues/03-ground-movement-with-pushboxes-and-hurtboxes.md#resolution--resolução); 33 native ground scenarios |
| Shared: air movement and collision boxes / movimento aéreo e caixas | 47 | ≥7 | 0 | 0 | [Ticket 04](../specs/special-ops-basic-combat/issues/04-air-movement-with-collision-boxes.md#resolution--resolução); 12 native switch regressions |
| Shared: standing and crouching normals / normais em pé e agachados | ? | ? | ? | ? | [Ticket 05](../specs/special-ops-basic-combat/issues/05-standing-and-crouching-normals-with-adapted-damage.md#resolution--resolução) closed by the owner without counts |
| Shared: aerial normals / normais aéreos | 9 | 3 | 0 | 0 | [Ticket 06](../specs/special-ops-basic-combat/issues/06-aerial-normals.md#resolution--resolução): the stated T is kept; its itemized list sums 13. 396 new native runs (+48 updated) |
| Shared: standing, crouching and air hit reactions / reações a golpes | 31 | 4 | 0 | 0 | [Ticket 07](../specs/special-ops-basic-combat/issues/07-standing-crouching-and-air-hit-reactions.md#resolution--resolução); 39 new native scenarios (675 → 714) |
| Shared: knockdown, wake-up and dizzy / queda, levantar e tontura | 8 | 4 | 0 | 0 | [Ticket 08](../specs/special-ops-basic-combat/issues/08-knockdown-wake-up-and-dizzy.md#resolution); 36 new native scenarios (714 → 750) |
| Shared: hard knockdown / queda dura | 4 | ? | ? | ? | Ticket 08, [2026-12-07 comment](../specs/special-ops-basic-combat/issues/08-knockdown-wake-up-and-dizzy.md#2026-12-07--hard-knockdown-implemented-0f6-0f9-118-11f-126-12c-with-shared-ko-actions); `test_hard_knockdown_red.py` (4); 6 native scenarios (`kd-red-kick`, `kd-air-slam`) |
| Shared: Player 2 keyboard keys / teclas do player 2 | 4 | ? | ? | ? | Ticket 08 Resolution; `test_manual_keys.py` (4) |
| Shared: KO while guarding, measured / KO defendendo, medição | n/a | n/a | n/a | n/a | [Ticket 09](../specs/special-ops-basic-combat/issues/09-measure-ko-while-guarding-in-kof-2003-and-svc.md#resolution) is research on the stock games |
| Shared: standing and crouching guard, guarding KO / guarda e KO defendendo | 3 | ≥4 | 0 | 0 | [Ticket 10](../specs/special-ops-basic-combat/issues/10-standing-and-crouching-defense-guarding-ko-and-stage-approval.md#resolution--resolução); native `match.guard_replay` (48 imported cases, 16 stock controls) |
| Shared: declarations, playbook, skill, counts and map / fechamento documental | 0 | 0 | 0 | 0 | Ticket 11 (documentation only) |

**T:** Guile 3, Dhalsim 3, Chun-Li 3 and shared 3 + 24 + 43 + 47 + 9 + 31 + 8 + 4 + 4 + 3 = 176, for a Stage 4 minimum of **185** pytest cases. It is a lower bound because ticket 05 recorded no counts. Ticket 06's stated 9 is kept although its itemized list sums 13; the difference is not reinterpreted. Most tickets recorded one total for the trio, so the fighter cells of the matrix carry only ticket 01's per-fighter split.

**E:** 4 + 3 + ≥6 + ≥7 + 3 + 4 + 4 + ≥4 = **≥35**. Tickets 05, the hard-knockdown slice and the Player 2 keys recorded none, and edits are never inferred from commits.

**R:** two distinct owner rejections, both in ticket 01's Rehearsal: the KO scream on `DOWN` while a teammate is alive, then the missing scream on the final `K.O.`. Both were fixed and verified in `cand-ko`. Ticket 08's `R = 0` was written while awaiting review; the owner then approved the clips and `cand-kd` on 2026-12-07. Owner scope additions (ticket 02's time-over and draw, ticket 08's hard knockdown and P2 keys, ticket 10's Guard Crush note moved to ticket 13) are not rejections. The round value is **≥2**.

**I:** one recorded inference, attributed to Chun-Li: her two `$152` win rows are classed as voices from their M1 priority byte, shared with Guile's confirmed win voices, but not confirmed by ear. Every other slice with a recorded I closed at 0. Unrecorded slices keep the stage at **≥1**.

**Owner proof at closure:**
- **Approved in play or from clips:** Dhalsim's evasion poses and the normal-hop poses (ticket 04, 2026-12-05); the normals, closed by the owner in `cand-normals` (ticket 05, 2026-12-06); the hit reactions (ticket 07, 2026-12-06); the knockdown clips and `cand-kd` (ticket 08, 2026-12-07); `cand-guard` with the guarding KO demonstration (ticket 10, 2026-12-09); the win poses and the time-over loss in `cand-win` (ticket 02, 2026-12-10). Ticket 03's owner-proof criterion (side-by-side clips) is ticked without a recorded date, and ticket 06 records R = 0 with no separate approval line.
- **Open after closure:** ticket 02's regression battery was stopped by the owner at 464 of 792 `trio_fault_replay` cases, all passing, and `idle_proof`, `intro_proof` and the Route F runtime tests were not run on `cand-win`. The seven general-suite failures carried from ticket 10 and the Guard Crush victim reaction live in [ticket 13](../specs/special-ops-basic-combat/issues/13-received-grabs-from-every-kof-throw.md). Chun-Li's hard-to-reproduce C bug from ticket 05 gets its own ticket only if it shows up again.

_PT-BR:_

_**T:** Guile 3, Dhalsim 3, Chun-Li 3 e compartilhados 3 + 24 + 43 + 47 + 9 + 31 + 8 + 4 + 4 + 3 = 176, somando no mínimo **185** casos pytest na etapa 4. É um mínimo porque o ticket 05 não registrou contagens. O 9 declarado no ticket 06 é mantido, embora a lista detalhada some 13; a diferença não é reinterpretada. A maioria dos tickets registrou um total único para o trio, então as células por lutador da matriz só trazem a divisão do ticket 01._

_**E:** **≥35**. O ticket 05, a queda dura e as teclas do player 2 não registraram edições, e commits nunca medem edições._

_**R:** duas reprovações distintas do dono, ambas no Ensaio do ticket 01: o grito de KO no `DOWN` com parceiro vivo e, depois, a falta do grito no `K.O.` final. As duas foram corrigidas e verificadas no `cand-ko`. O `R = 0` do ticket 08 foi escrito antes da revisão; o dono aprovou os clipes e o `cand-kd` em 07/12/2026. Acréscimos de escopo do dono (tempo esgotado e empate no ticket 02, queda dura e teclas do player 2 no ticket 08, Guard Crush levado do ticket 10 para o 13) não são reprovações. A etapa fica com **≥2**._

_**I:** uma inferência registrada, atribuída à Chun-Li: as duas linhas de vitória `$152` são classificadas como voz pelo byte de prioridade do M1, igual às vozes de vitória confirmadas do Guile, mas sem confirmação de ouvido. Todas as outras frações com I registrado fecharam em 0. As frações sem registro deixam a etapa em **≥1**._

_**Prova do dono no fechamento:**_
- _**Aprovados jogando ou pelos clipes:** poses de esquiva do Dhalsim e dos hops comuns (ticket 04, 05/12/2026); normais encerrados pelo dono no `cand-normals` (ticket 05, 06/12/2026); reações a golpes (ticket 07, 06/12/2026); clipes de queda e `cand-kd` (ticket 08, 07/12/2026); `cand-guard` com a demonstração de KO defendendo (ticket 10, 09/12/2026); poses de vitória e derrota no tempo no `cand-win` (ticket 02, 10/12/2026). O critério de prova do dono do ticket 03 (clipes lado a lado) está marcado sem data registrada, e o ticket 06 registra R = 0 sem linha de aprovação à parte._
- _**Em aberto depois do fechamento:** a bateria de regressão do ticket 02 foi interrompida pelo dono em 464 de 792 casos do `trio_fault_replay`, todos aprovados, e `idle_proof`, `intro_proof` e os testes de Rota F não rodaram no `cand-win`. As sete falhas da suíte geral vindas do ticket 10 e a reação ao Guard Crush ficam no [ticket 13](../specs/special-ops-basic-combat/issues/13-received-grabs-from-every-kof-throw.md). O bug difícil de reproduzir do C da Chun-Li (ticket 05) só ganha ticket próprio se voltar a aparecer._
