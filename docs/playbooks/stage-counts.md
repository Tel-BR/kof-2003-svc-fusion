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
| **02. Pre-fight & Intro** (order & leader) | T / E / R / I | 5 / 0 / 0 / 0 | 6 / 0 / 0 / 0 | 3 / 0 / 0 / 0 | **24 / 1 / 0 / 0** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **03. Idle Stance** (frame-by-frame) | T / E / R / I | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **04. Movement & Boxes** (speed & hurtboxes) | T / E / R / I | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **05. Normals** (ground & aerial attacks) | T / E / R / I | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **06. Reactions** (hit, guard, knockdown, dizzy) | T / E / R / I | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **07. Throws** (normal & command grabs) | T / E / R / I | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **08. Specials & Projectiles** | T / E / R / I | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **09. Supers & Leader Super** | T / E / R / I | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **10. KOF Systems** (rolls, GC, shift, MAX) | T / E / R / I | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **11. Victory** (pose & win screen) | T / E / R / I | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** | - / - / - / - | - / - / - / - | - / - / - / - | **- / - / - / -** |
| **RECORDED TOTALS / TOTAIS REGISTRADOS** | **T / E / R / I** | **5 / ? / ≥1 / 1** | **5 / ? / ≥2 / 1** | **4 / ? / ≥1 / 1** | **32 / ≥4 / ≥2 / 3** | **— / — / — / —** | **— / — / — / —** | **— / — / — / —** | **— / — / — / —** |

Unfilled later-stage cells (`-`) also mean not started. Order **art** is already
part of selection; later pre-fight work concerns behavior, leader and intro.

_PT-BR: Os `-` das etapas posteriores também significam não iniciado. A arte da
ordem já pertence à seleção; pré-luta futura cobre comportamento, líder e intro._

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
