---
title: "Announcer synchronization and neutral combat state transition ($0C0 -> $000)"
triage: ready-for-agent
status: closed
assignee: antigravity
---

# 07 Announcer synchronization and neutral combat state transition ($0C0 -> $000)

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: CLEAN STATE MACHINE HANDOFF**
> Gameplay inputs must remain locked throughout State `$0C0`. The transition into State `$000` (Standing Idle, `$02580A`) at the native combat release after "GO!" must unlock controls without CPU exceptions, infinite loops, or frame glitches.

## What to build

Synchronize the active fighter's intro in State `$0C0` (`$0409CC`) with the KOF 2003 round announcer. Keep movement and attack inputs locked during the intro. At the native combat release after "GO!" (`$107D60`), transition to State `$000` (Standing Idle, `$02580A`) and unlock controls. Verify that imported reserve teammates remain dormant in State `$0C1` off-screen. Add a headless smoke test that drives the match through the full sequence.

_PT-BR: Sincronizar a intro do lutador ativo no Estado `$0C0` (`$0409CC`) com o locutor do KOF 2003. Manter direcionais e botões de ataque bloqueados durante a intro. Na liberação nativa após "GO!" (`$107D60`), entrar no Estado `$000` (Parado / Idle, `$02580A`) e destravar os controles. Conferir que os reservas importados permaneçam inativos fora da tela no Estado `$0C1`. Automatizar um teste headless que rode toda essa sequência em uma partida._

## Blocked by

- [04 Guile ($30) authentic round intro animation and safe VROM voice](04-guile-intro-animation-and-voice.md)
- [05 Dhalsim ($31) authentic round intro animation and safe VROM voice](05-dhalsim-intro-animation-and-voice.md)
- [06 Chun-Li ($32) authentic round intro animation and safe VROM voice](06-chunli-intro-animation-and-voice.md)

## Acceptance criteria

- [x] Player movement and attacks are held locked throughout State `$0C0` for all three fighters.
- [x] State `$0C0` transitions to State `$000` (Standing Idle, `$02580A`) on the native combat release after "GO!".
- [x] Player controls unlock simultaneously with entry into State `$000`, providing immediate responsiveness.
- [x] Standby partners in State `$0C1` remain dormant off-screen without interfering with round start.
- [x] Automated headless lifecycle test runs deterministically from State `$0C0` to State `$000` without hang, infinite loop, or CPU exception.

_PT-BR:_

- _[x] Direcionais e ataques permanecem bloqueados durante todo o Estado `$0C0` para os três lutadores._
- _[x] Estado `$0C0` transiciona para o Estado `$000` (Parado / Idle, `$02580A`) na liberação nativa após "GO!"._
- _[x] Controles do jogador destravam simultaneamente com a entrada no Estado `$000`, oferecendo resposta imediata aos comandos._
- _[x] Parceiros de reserva no Estado `$0C1` permanecem inativos fora da tela sem interferir no início do round._
- _[x] Teste de ciclo de vida em modo headless roda de forma determinística de `$0C0` a `$000` sem travamentos, loops infinitos ou exceções de CPU._

## Comments

### 2026-11-26 — Shared lifecycle and Dhalsim proof / Ciclo compartilhado e prova do Dhalsim

The previous Dhalsim build entered `$0C0` but used the original generic actions `$0372` and `$0373`. The native announcer waits for neutral before `READY… GO!`. Waiting for the release in the fighter handler alone would therefore deadlock. The shared director now accepts a completed registered intro as ready. The fighter holds its last pose and remains in `$0C0` until the native combat release. `$02732A` requests the next fighter state, and `+$D0` stores the last attacker offset.

Registration uses one shared hook and one byte per fighter. The fighter state tables keep their original shape and entries. For a new fighter, declare the donor animation in `FIGHTER_INTRO_ANIM` and call `install_fighter_slice(..., sync_round_intro=True)` after preparing its frame bank. For an image with an existing dedicated `$0370`, run `python tools/kof2003/import_slot/round_intro.py INPUT OUTPUT --sha256 INPUT_HASH --id FIGHTER_ID` with paths in `private/`, then recompile the native player. The action must end on a held pose. Registration order is independent across IDs, and rerunning registration for an installed ID gives the same image.

`cand-intro-t07` reuses the existing Dhalsim assets. The headless test went red on `cand-intro`, then passed on the new build. It observed the animation advance, the same-frame `$0C0` to `$000` handoff at combat release, movement after release, and two imported reserve objects staying dormant with no sprite stream. Repeating the same input script produced identical probe data. The remaining trio criteria stay open until Guile and Chun-Li are installed and replayed. Dhalsim's voice remains assigned to ticket 10.

_PT-BR:_

_O build anterior do Dhalsim entrava em `$0C0`, mas usava as ações genéricas originais `$0372` e `$0373`. O locutor nativo espera pelo neutro antes de `READY… GO!`. Se só o lutador esperasse pela liberação, os dois ficariam esperando um pelo outro. O controlador compartilhado agora aceita a intro registrada concluída como pronta. O lutador sustenta a última pose em `$0C0` até a liberação nativa. `$02732A` solicita o próximo estado do lutador e `+$D0` guarda o deslocamento do último atacante._

_O registro usa uma rotina comum e um byte por lutador. As tabelas de estados dos lutadores preservam seu formato e suas entradas. Para um lutador novo, declare a animação doadora em `FIGHTER_INTRO_ANIM` e chame `install_fighter_slice(..., sync_round_intro=True)` depois de preparar o banco de quadros. Para uma imagem que já tenha `$0370` dedicada, rode `python tools/kof2003/import_slot/round_intro.py INPUT OUTPUT --sha256 INPUT_HASH --id FIGHTER_ID` com caminhos em `private/` e recompile o player nativo. A ação deve terminar sustentando uma pose. A ordem entre os registros é independente e registrar novamente um ID produz a mesma imagem._

_O `cand-intro-t07` reutiliza os recursos existentes do Dhalsim. O teste headless falhou no `cand-intro` e passou no novo build. Ele observou a animação avançar, a troca de `$0C0` para `$000` no quadro da liberação, o movimento após a liberação e dois reservas importados inativos sem fluxo de sprites. Repetir o mesmo roteiro de entradas produziu dados idênticos na sonda. Os demais critérios do trio ficam abertos até Guile e Chun-Li serem instalados e testados. A voz do Dhalsim segue no Ticket 10._

The native `--verify` replay with movement and attack inputs checked 2,830,965 blocks with zero state mismatches and zero uncovered entry points. A replay with an original fighter produced the same sampled fighter trace for 5,400 frames as the previous build. `Jogar-Ensaio.cmd -Smoke` opened `cand-intro-t07`. Recorded counts are T=5, E=2, R=0. The outstanding trio proof is tracked explicitly in the [stage ledger](../../../playbooks/stage-counts.md#round-intro-lifecycle-2026-11-26--ciclo-da-intro-de-round).

_PT-BR: O replay nativo com `--verify`, direcionais e ataques conferiu 2.830.965 blocos, com zero divergências de estado e zero pontos de entrada sem cobertura. Um replay com lutador original produziu a mesma amostra de execução por 5.400 quadros que o build anterior. `Jogar-Ensaio.cmd -Smoke` abriu o `cand-intro-t07`. Contagens registradas T=5, E=2, R=0. A prova pendente do trio está registrada no [livro-caixa da etapa](../../../playbooks/stage-counts.md#round-intro-lifecycle-2026-11-26--ciclo-da-intro-de-round)._

### Headless replay / Replay headless

Build with `KOF2003_NATIVE_PROBE=ON` and the [private runtime probe hook](../../../../tools/kof2003/match/README.md#native-memory-probe-first-svc-import-ticket-08). The candidate's `round-intro.txt` must start a P1 match with the ID under test, then leave the controls free until GO. A unified candidate can replay actual team selection. The partial Dhalsim build uses the Rehearsal monitor to select the active import and places two imports in P2's reserve slots before object allocation.

_PT-BR: Compile com `KOF2003_NATIVE_PROBE=ON` e o [gancho da sonda no runtime privado](../../../../tools/kof2003/match/README.md#native-memory-probe-first-svc-import-ticket-08). O `round-intro.txt` do candidato deve iniciar uma partida em P1 com o ID em teste e manter os comandos livres até o GO. Um candidato unificado pode reproduzir a seleção real do time. O build parcial do Dhalsim usa o monitor do Ensaio para selecionar o importado ativo e colocar dois importados nas vagas de reserva de P2 antes da alocação dos objetos._

```powershell
$env:KOF_ROUND_INTRO_CANDIDATE = 'private/work/special-ops-trio/cand-intro-t07'
$env:KOF_ROUND_INTRO_FIGHTER = '0x31'
$env:KOF_ROUND_INTRO_FORCE = '-1:0x31@300'
$env:KOF_REHEARSAL_POKE = '4924:0x7d16=0x31,0x7d17=0x31'
$env:KOF_ROUND_INTRO_RESERVES = '0x101f80:0x31 0x102280:0x31'
python -m pytest tools/kof2003/match/tests/test_round_intro_runtime.py -q
```

### Owner validation / Validação do dono

2026-11-26 — The owner approved Dhalsim's intro animation in `cand-intro-t07`, with the fighter's intro voice still pending. [Dhalsim acceptance record](05-dhalsim-intro-animation-and-voice.md).

_PT-BR: Em 26/11/2026, o dono aprovou a animação de intro do Dhalsim no `cand-intro-t07`, com a voz de intro do lutador ainda pendente._ [Registro de aceite do Dhalsim](05-dhalsim-intro-animation-and-voice.md).

The round lifecycle registers prepared fighters individually in the same image. The end-to-end multi-fighter build still needs a single installation of shared tables followed by per-ID frame and lookup updates. For example, `relocate_frames.place_frames` currently requires the shared frame-bank table area to be empty. The unified candidate is the integration check for that preparation path. [Multi-slot tool inventory](../../../wayfinder/special-ops-trio/tickets/01-what-slots-31-and-32-need.md).

_PT-BR: O ciclo do round registra lutadores preparados um a um na mesma imagem. Para montar o elenco completo, ainda é preciso instalar as tabelas compartilhadas uma vez e atualizar quadros e consultas por ID. Por exemplo, `relocate_frames.place_frames` ainda exige que a área compartilhada da tabela de bancos de quadros esteja vazia. O candidato unificado é a prova de integração desse preparo._ [Inventário das ferramentas por ID](../../../wayfinder/special-ops-trio/tickets/01-what-slots-31-and-32-need.md).

### 2026-11-26 — Batch registration and trio replay / Registro em lote e replay do trio

The existing round director can now register all three prepared intros in one command. Repeat `--id` with `0x30`, `0x31`, and `0x32` on the same program image. Every requested ID must pass the frame bank, action, final hold, and state table checks before the installer writes the output. An incomplete batch fails without creating an output file. Registering Dhalsim alone in `cand-intro-t07` reproduced the original program hash.

_PT-BR: O controlador existente permite registrar as três intros preparadas em um comando. Repita `--id` com `0x30`, `0x31` e `0x32` na mesma imagem de programa. Todos os IDs solicitados precisam passar pelas verificações de banco de quadros, ação, pose final sustentada e tabela de estados antes que o instalador grave a saída. Um lote incompleto falha sem criar arquivo de saída. O registro individual de Dhalsim em `cand-intro-t07` reproduziu o hash do programa original._

Set `KOF_ROUND_INTRO_TRIO_CANDIDATE` to the probe-enabled unified candidate under `private/`, then run `python -m pytest tools/kof2003/match/tests/test_round_intro_runtime.py -q`. Place the following replay scripts in the candidate directory. Each script selects the listed P1 order through the game and leaves inputs free until GO.

_PT-BR: Aponte `KOF_ROUND_INTRO_TRIO_CANDIDATE` para o candidato unificado com a sonda habilitada em `private/` e rode `python -m pytest tools/kof2003/match/tests/test_round_intro_runtime.py -q`. Coloque os roteiros abaixo na pasta do candidato. Cada roteiro seleciona a ordem indicada para P1 pelo jogo e deixa os comandos livres até o GO._

| Replay / Roteiro | P1 order / Ordem de P1 |
|---|---|
| `round-intro-30.txt` | Guile, Dhalsim, Chun-Li |
| `round-intro-31.txt` | Dhalsim, Chun-Li, Guile |
| `round-intro-32.txt` | Chun-Li, Guile, Dhalsim |

The replay now compares the full observed `$0C0` interval under input pressure, including the wait before action `$0370`. It also checks standing idle and dormant reserves on the release frame. The expanded Dhalsim replay passed, and `Jogar-Ensaio.cmd -Smoke` opened `cand-intro-t07`. The candidate still lacks frame banks for Guile and Chun-Li. The older Guile build fails the final held pose check. The three unified replay cases and the outstanding acceptance criteria remain pending the prepared animations from tickets 04 and 06.

_PT-BR: O replay agora compara todo o intervalo observado em `$0C0` sob pressão de comandos, incluindo a espera antes da ação `$0370`. Também confere o estado parado e os reservas inativos no quadro da liberação. O replay ampliado do Dhalsim passou, e `Jogar-Ensaio.cmd -Smoke` abriu `cand-intro-t07`. O candidato ainda está sem bancos de quadros para Guile e Chun-Li. O build antigo do Guile falha na verificação da pose final sustentada. Os três casos do replay unificado e os critérios de aceite pendentes aguardam as animações preparadas nos tickets 04 e 06._

### 2026-11-29 — Trio proof and ticket closure / Prova do trio e fechamento do ticket

With the completion and integration of Guile (ticket 04) and Chun-Li (ticket 06) alongside Dhalsim in the unified candidate `cand-chunli-intro`, all three replay cases (`round-intro-30.txt`, `round-intro-31.txt`, `round-intro-32.txt`) passed `test_trio_round_intro_replays_to_neutral` in `test_round_intro_runtime.py`.

The test verified:
- Player movement and attack inputs remain locked throughout State `$0C0` under repeated input pressure (`left+a`).
- Clean transition from State `$0C0` to State `$000` (Standing Idle, `$02580A`) on the native combat release frame after "GO!".
- Simultaneous unlocking of player controls at entry into State `$000` with immediate response (crouch state `$0004` on frame `live + 1`).
- Both standby teammates in State `$0C1` remain dormant off-screen (`STANDBY << 16`) with no sprite stream.
- Zero CPU exceptions, infinite loops, or frame glitches across repeated deterministic test runs.

All acceptance criteria are satisfied.

_PT-BR: Com a conclusão e integração do Guile (ticket 04) e da Chun-Li (ticket 06) ao lado do Dhalsim no candidato unificado `cand-chunli-intro`, todos os três casos de replay (`round-intro-30.txt`, `round-intro-31.txt`, `round-intro-32.txt`) passaram no teste `test_trio_round_intro_replays_to_neutral` em `test_round_intro_runtime.py`._

_O teste comprovou:_
_- Comandos de movimento e ataque permanecem bloqueados durante todo o Estado `$0C0` sob pressão repetida de comandos (`left+a`)._
_- Transição limpa do Estado `$0C0` para o Estado `$000` (Parado / Idle, `$02580A`) no quadro de liberação nativa após "GO!"._
_- Desbloqueio simultâneo dos controles na entrada em `$000` com resposta imediata (estado agachado `$0004` no quadro `live + 1`)._
_- Ambos os parceiros reservas no Estado `$0C1` permanecem inativos fora da tela (`STANDBY << 16`) sem fluxo de sprites._
_- Zero exceções de CPU, loops infinitos ou falhas de quadros ao longo de execuções determinísticas repetidas._

_Todos os critérios de aceite foram atendidos._

