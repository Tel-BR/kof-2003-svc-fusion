---
title: "KO fall, lie-down and next-teammate entry"
triage: ready-for-human
status: open
assignee:
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 01 KO fall, lie-down and next-teammate entry

[Parent specification](../spec.md) · Delivery 1 of 5

## What to build

When Guile, Dhalsim or Chun-Li takes a lethal hit while a teammate is still alive, the fighter falls, lies down and leaves active play, and the next teammate jumps in and takes control. Today `cand-hardened` turns the KO back into Standing Idle and the round stalls on `DOWN`.

Start from the Resolution and fix contract of [research 16](../../../wayfinder/special-ops-trio/tickets/16-ko-and-team-replacement-research.md#resolution): the lethal hit leads to `$0DA` (KO fall), which ends in `$0DC` (lie-down). `$0DC` calls `$027CE6` (team-change request) and never commits `$000`. The arbiter then commits `$03F` on the incoming fighter. Install these states through the measured layer of the [Basic Combat handoff](../../trio-runtime-bug-diagnosis/basic-combat-handoff.md#3-contract-pre-stage-guard-vs-measured-implementation) (rule P7), with no KO exception in the guard.

**Owner decision (2026-12-03):** the incoming fighter enters exactly as in stock KOF 2003. Keep the stock `$03F` handler, its arc and its timing unchanged. Actions `$384`/`$385` play the fighter's own SVC poses that match what stock KOF 2003 fighters show in those actions (in the air, then landing). Check what stock fighters show there first. If an SVC pose is not a clear match, ask the owner before choosing.

KO while guarding is out of this ticket (ticket 10). Non-KO hit reactions belong to ticket 07.

_PT-BR: Quando Guile, Dhalsim ou Chun-Li recebe um golpe fatal com parceiro vivo, o lutador cai, fica deitado e sai da luta, e o próximo parceiro entra saltando e assume o controle. Hoje o `cand-hardened` devolve o KO à Postura Parada e o round trava em `DOWN`. Partir da resolução e do contrato de correção da pesquisa 16: o golpe fatal leva a `$0DA` (queda de KO), que termina em `$0DC` (deitado). O `$0DC` chama `$027CE6` (pedido de troca) e nunca grava `$000`. Em seguida o árbitro grava `$03F` no parceiro que entra. Instalar esses estados pela camada medida do handoff (regra P7), sem exceção de KO na guarda. **Decisão do dono (03/12/2026):** o parceiro entra exatamente como no KOF 2003 original. Manter o handler `$03F`, o arco e o tempo originais. As ações `$384`/`$385` tocam as poses do próprio lutador no SVC que correspondem ao que os lutadores originais do KOF 2003 mostram nelas (no ar, depois aterrissando). Conferir primeiro o que os originais mostram. Se nenhuma pose do SVC corresponder com clareza, perguntar ao dono antes de escolher. O KO na defesa fica para o ticket 10 e as reações fora do KO para o ticket 07._

## Blocked by

None (can start immediately).

## Acceptance criteria

- [x] **Reconfirm the KO measurements before using them as thresholds.** Repeat the research 16 runs on MAME 0.289 or on the native player: stock KOF 2003 KOs with a teammate available and on the last fighter, and the SVC KO sequence of the trio. Add at least one P2-side KO. Record the version, method and results in this ticket, and explain every difference from the MAME 0.242 numbers. Tests use the reconfirmed values only. Fact: the Linux VM of research 16 reaches neither MAME 0.289 (`~/MAME/mame.exe` on Windows) nor the native player (a Windows build). Run them from the Windows host or ask the owner.
- [x] Red first: the native fault replay gains a KO-with-teammate scenario for each fighter on both sides. It fails on `cand-hardened`.
- [x] The lethal hit commits `$0DA` on the next frame. The fall ends in `$0DC`, and `$0DC` never commits `$000`. The team-change request is raised, and the next living teammate enters `$03F`. That teammate lands on the defeated fighter's X, returns to `$000` and obeys input within the reconfirmed frame counts.
- [x] The defeated fighter leaves active play: its body is hidden as in stock KOF 2003, and it never takes input or a state again during the round.
- [x] The fall and lie-down use `VERIFIED` matrix rows mapped from the SVC KO sequence (`$11B`, `$11F`, `$135`, `$139`, `$148`), each with the SVC program address that requests it. The `$384`/`$385` poses are `VERIFIED` or `OWNER_APPROVED`.
- [x] The KO states leave the guard layer only through their `state.bin` entries (handoff rules 1 and 4). The non-KO `hit` scenario keeps its current expectation. If the lethal path needs the reaction slots `$0F0`/`$0FE`, the ticket records why and what changed.
- [x] Each fighter's KO voice plays through Route F at the measured frame, verified one fighter at a time. The stock sound files and the `$016CC2` table stay unchanged.
- [x] The handoff's regression battery (section 4) stays green. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows, and the report tells the owner how to play the KO.
- [ ] Owner proof: in Rehearsal, the owner plays a KO with a teammate available and confirms the defeated fighter leaves and the new fighter can be controlled.
- [x] Stage counts (T/E/R/I) for this ticket are recorded in its Resolution.
- [x] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[x] **Reconfirmar as medidas de KO antes de usá-las como limiares.** Repetir as medições da pesquisa 16 no MAME 0.289 ou no player nativo: KOs do KOF 2003 original com parceiro disponível e no último lutador, e a sequência de KO do trio no SVC. Incluir pelo menos um KO do lado P2. Registrar neste ticket a versão, o método e os resultados, e explicar cada diferença em relação ao MAME 0.242. Os testes usam só os valores reconfirmados. A VM Linux da pesquisa 16 não alcança o MAME 0.289 (no Windows) nem o player nativo (build Windows). Rodar pelo Windows ou pedir ao dono._
- _[x] Teste vermelho primeiro: o replay de falhas ganha um cenário de KO com parceiro para cada lutador, nos dois lados. Ele falha no `cand-hardened`._
- _[x] O golpe fatal grava `$0DA` no quadro seguinte. A queda termina em `$0DC`, e o `$0DC` nunca grava `$000`. O pedido de troca é feito e o próximo parceiro vivo entra em `$03F`. Ele aterrissa no X do derrotado, volta a `$000` e obedece ao controle dentro das contagens reconfirmadas._
- _[x] O derrotado sai da luta: o corpo some como no KOF 2003 original e nunca mais recebe comando ou estado no round._
- _[x] Queda e corpo deitado usam linhas `VERIFIED` mapeadas da sequência de KO do SVC, cada uma com o endereço do SVC que a pede. As poses de `$384`/`$385` são `VERIFIED` ou `OWNER_APPROVED`._
- _[x] Os estados de KO saem da guarda só pelas entradas do `state.bin` (regras 1 e 4 do handoff). O cenário `hit` fora do KO mantém a expectativa atual. Se o caminho fatal precisar dos slots de reação `$0F0`/`$0FE`, o ticket registra o motivo e o que mudou._
- _[x] A voz de KO de cada lutador toca pela Rota F no quadro medido, verificada um lutador por vez. Arquivos de som e tabela `$016CC2` originais inalterados._
- _[x] Bateria de regressão do handoff verde, duas montagens com 20 hashes iguais e atalho do Ensaio reapontado conforme o passo 5 do protocolo paralelo, com instruções de teste ao dono._
- _[ ] Prova do dono: no Ensaio, um KO com parceiro disponível; o derrotado sai e o novo lutador obedece ao controle._
- _[x] Contagens da etapa (T/E/R/I) deste ticket registradas na resolução._
- _[x] Nada dos jogos versionado fora de `private/`._

## MAME 0.289 KO Reconfirmation / Reconfirmação no MAME 0.289

### English

- **Version and method:** Windows host MAME `0.289` (`%USERPROFILE%\MAME\mame.exe`, BIOS `euro`, non-debug), running the Lua telemetry harnesses from research 16 (`ko.lua`, `svcko.lua`) under `private/work/basic-combat-ko/mame0289/`.
- **Stock KOF 2003 P1 KO (`kof-p1-ko`, `kof-p1-hold-right`, `kof-p1-mash-a`):** 100% frame-for-frame identical to MAME 0.242:
  - KO 1 (member 0 `$1F`, teammate alive): lethal hit frame `5266` (`$0F0`/`$190`); `5267` KO bit + `$0DA` (`$19E`×35 → `$19F`×8 → `$1A0`×9 = `52` frames); `5319` `$0DC`/`$197` + `+$DE` bit 3; `5320` incoming member 1 `$03F` (`$384`×17, `$385`×3 = `20` frames); `5340` `$000`; `5341` `$001` (`hold-right`) / `5342` `$041` (`mash-a`); `5379` defeated body parked at `$04004C` (`+60` frames).
  - KO 2 (member 1 `$03`, teammate alive): lethal hit `6065`; `6066` `$0DA` (`47` frames); `6113` `$0DC`; `6114` `$03F` (`20` frames); `6134` `$000`; `6173` parked (`+60` frames).
  - KO 3 (member 2 `$19`, last fighter): lethal hit `6415`; `6416` `$0DA` (`98` frames); `6417` `live=0`; `6514` `$0DC` parked at `$040040` immediately; `6544` winner `$0C3` (`$360` at `6622`, `$361` at `6724`); `6735` cleared.
- **Stock KOF 2003 P2-side KO (`kof-p2-ko`, `kof-p2-hold-left`, VS mode):**
  - KO 1 (P2 member 0, teammate alive): lethal hit `5323` (`$0E8`/`$188`); `5324` `$0DA` (`$1B0`×39 → `$1B1`×8 → `$1B2`×9 = `56` frames); `5380` `$0DC`/`$197` at `X=686`; `5381` incoming member 1 `$03F` starting at `X=1006` (`686 + 320`), `$384`×17 (`5381–5397`) → `$385`×3 (`5398–5400`); `5401` `$000` at `X=686`; `5402` `$001` (`p2left` obeyed on frame `21`); `5440` defeated body parked at `$04004C` (`+60` frames).
  - KO 2 (P2 member 1): lethal hit `5553`; `5554` `$0DA` (`56` frames); `5610` `$0DC` at `X=736`; `5611` `$03F` at `X=1056` (`736 + 320`); `5631` `$000` at `X=736`; `5670` parked (`+60` frames).
  - KO 3 (P2 member 2, last fighter): lethal hit `5793`; `5794` `$0DA` (`96` frames); `5795` `live=0`; `5862` P1 winner `$0C3` (`$360` at `6069`, `$361` at `6141`); `5890` P2 `$0DC` parked at `$040040`; `6152` cleared.
- **SVC Chaos trio KO (`svc-guile-ko`, `svc-dhalsim-ko`, `svc-chunli-ko`):**
  - All KO phase counts and physics are identical to MAME 0.242 for all three fighters: lethal hit `2959` (timer freezes); `2961` `$11B` (freeze through `2974`, rising `2975–3004`, `vy=+7.0`, `ay=-0.5`, peak `52` px); `3005` `$11F` (`26` frames); `3031` `$135` (`10` frames); `3041` `$139` (`19` frames, bounce `vy=+2.0`, `ay=-0.5`, peak `7` px); `3060` `$148` (`10` frames); `3070` round-end `$01AFCC`/`$01AFE4`; `3121` winner pose.
  - **Difference from MAME 0.242 explained:** A slight boot/VBLANK phase difference in MAME 0.289 shifted the SVC round timer at the lethal hit (`561F` vs MAME 0.242's `5624`), which shifted the next-round reset 1 frame earlier for Guile and Dhalsim (`3221` reset / `3222` idle vs `3222`/`3223`), and caused P2 in `svc-chunli-ko` (`timer=562D`) to pick its shorter win pose `$152`/`$153` (next round at `3201`). None of the KO fall, bounce, or lie-down frame counts changed.
- **SVC KO voices verified in MAME 0.289 (68k read on lethal hit + Z80 YM2610 ADPCM-A ch 4):**
  - Guile (`$30`, Route F sample `4`, word `$E004`): SVC word `$172F`, desc `$5BC8`, pages `$3344–$337A` (`55` pages, `14080` bytes), SHA-256 `2e577c39fb86cdf02fcec150723344f2b888e6df66f20f7c2edb9cad26a5e7c3`.
  - Dhalsim (`$31`, Route F sample `5`, word `$E005`): SVC word `$1748`, desc `$5C5E`, pages `$20BC–$20FA` (`63` pages, `16128` bytes), SHA-256 `9bb4dcd23f2b9ed9ae9fb0d45d4a9d9296254683056ef81c64e78c3f379efede`.
  - Chun-Li (`$32`, Route F sample `6`, word `$E006`): SVC word `$170F`, desc `$5B08`, pages `$4125–$414E` (`42` pages, `10752` bytes), SHA-256 `2511b429390e9e0b8969debe56b459edaebb9e39d2b5689e844e1c39d74f6df6`.

### Português (Brasil)

- **Versão e método:** MAME `0.289` no host Windows (`%USERPROFILE%\MAME\mame.exe`, BIOS `euro`, modo não-debug), executando os scripts Lua de telemetria da pesquisa 16 (`ko.lua`, `svcko.lua`) em `private/work/basic-combat-ko/mame0289/`.
- **KOF 2003 original — KO no lado P1 (`kof-p1-ko`, `kof-p1-hold-right`, `kof-p1-mash-a`):** 100% idêntico quadro a quadro ao MAME 0.242 (KO 1: queda `$0DA` de `52` quadros → `$0DC` + `+$DE` bit 3 → `$03F` de `20` quadros com `$384`×17 e `$385`×3 → `$000` no quadro 20 → controle obedecido no quadro 21 → corpo estacionado em `$04004C` em `+60` quadros; KO 2: queda de `47` quadros e mesmo ciclo `$03F`/`+60` quadros; KO 3 último lutador: queda de `98` quadros, `live=0`, `$0DC` estacionado em `$040040` e vencedor em `$0C3` em `+30` quadros).
- **KOF 2003 original — KO no lado P2 (`kof-p2-ko`, `kof-p2-hold-left`, modo VS):** KO 1: golpe fatal em `5323`, `$0DA` (`56` quadros), `$0DC` em `X=686`, `$03F` começando em `X=1006` (`686 + 320`), `$384`×17 → `$385`×3 → `$000` em `X=686` no quadro `20`, `p2left` obedecido no quadro `21` e corpo estacionado em `$04004C` em `+60` quadros; KO 2: queda de `56` quadros, `$03F` a `+320` px; KO 3 último lutador: queda de `96` quadros, `live=0` em `H+2`, P1 em `$0C3` em `H+69` e P2 estacionado em `$040040`.
- **SVC Chaos — sequência de KO do trio (`svc-guile-ko`, `svc-dhalsim-ko`, `svc-chunli-ko`):** todas as durações das fases de KO (`$11B`, `$11F`, `$135`, `$139`, `$148`) e a física (`vy=+7.0`, `ay=-0.5`, pico `52` px; quique `vy=+2.0`, `ay=-0.5`, pico `7` px) coincidem exatamente com o MAME 0.242. **Diferença explicada:** uma leve diferença de fase no boot/VBLANK do MAME 0.289 deslocou o relógio do round no instante do golpe fatal (`561F` contra `5624` no 0.242), antecipando o reinício do próximo round em 1 quadro para Guile e Dhalsim (`3221`/`3222` contra `3222`/`3223`) e fazendo o P2 em `svc-chunli-ko` (`562D`) escolher a pose de vitória mais curta `$152`/`$153` (próximo round em `3201`); nenhuma contagem da sequência de KO mudou.
- **Vozes de KO do SVC verificadas no MAME 0.289:** Guile (`$172F`, `55` páginas, amostra Rota F `4` / `$E004`), Dhalsim (`$1748`, `63` páginas, amostra `5` / `$E005`) e Chun-Li (`$170F`, `42` páginas, amostra `6` / `$E006`), com os hashes SHA-256 registrados acima.

## Resolution (pending owner proof) / Resolução (aguardando prova do dono)

### English

All engineering, verification, code-review, and Rehearsal-shortcut criteria are complete on `private/work/basic-combat-ko/cand-ko/`; the ticket remains `status: open` (`triage: ready-for-human`) solely for the owner's Rehearsal proof.

- **Guard-layer contract & why `$0F0`/`$0FE` stayed unchanged:** `tools/kof2003/import_slot/stage_guard.py` was not modified. Only `$03F` (`H_TAG_KO_ENTRY = $0252D6`) and `$0DA–$0DD` (`$03DBF4`, `$03DC06`, `$03DC1E`, `$03DC36`) left the guard layer via `state.bin` (`round_fighter.POSTURE_AND_TAG_STATES`). The reaction slots `$0F0`/`$0FE` did not need to be installed for KO: on the lethal hit frame, `FALLBACK_HANDLER` calls `$04055E`, which clears hitstop/hitstun flags without clearing `+$158`/`+$159` or the member KO bit (`$2FE900`/`$2FED00` bit 7), so `$03CE68` reads `+$158`/`+$159` and commits `$0DA` cleanly on the next frame while non-KO `hit` keeps its current expectation.
- **Verified SVC poses & physics:**
  - `$0DA`–`$0DD` map `VERIFIED` SVC KO animations `$11B`, `$11F`, `$135`, `$139`, `$148` (table `$0AF5C4`, engine sites `$02D3D0`, `$02D466`, `$02D4C8`, `$02D4E6`, `$02D526`) across all 36 KO reaction scripts reachable from `$03D700`, with measured launch/gravity/bounce commands (`CMD_LAUNCH_ARC`, `CMD_ACCEL_SET`, `CMD_BOUNCE_DUST`, `CMD_VELOCITY_ZERO`) packed from named numeric parameters.
  - `$03F` keeps the stock handler, arc, and 20-frame timing unchanged; `$384`/`$385` map to `VERIFIED` SVC `$05` (`$028F48`, upright airborne descent) and `$06` (`$028FAC`, 3-frame crouching landing), matching stock KOF 2003 `$384`/`$385` (`$063`/`$064`) visually and in ROM scripts.
- **Candidate build & verification (`private/work/basic-combat-ko/cand-ko`, rebuilt with authentic `$3106` final-KO voice dispatch):**
  - **Owner Rehearsal feedback & stock KOF 2003 `DOWN` vs. final `K.O.` audio proof (2026-12-03, `R = 2`):** In Rehearsal, the owner first observed that stock KOF 2003 fighters do not emit a KO scream on `DOWN` (teammate still alive), and then confirmed the scream must still play on a round-ending final `K.O.`. Inspecting stock `271-pd.bin` (`$19E..$1A0` scripts for Ash/Terry/Kyo have zero sound commands; `$018B32`/`$018B7A`/`$019402`/`$0194E8`/`$019528`/`$018E6E`) and tapping `$016A70` + Z80 ADPCM-A in MAME 0.289 (`kof-ko-sound-check`) confirmed: on `DOWN` (KO 1/2), `$019402` sees the round is still live and skips `$0194E8` (`$3106`), playing only `$3005`/`$3006` → `$3103`/`$3104` (short heavy-hit grunt); only on a round-ending final `K.O.` (KO 3) does `$0194E8`/`$019528` call `$016A70($3106)` (or `$310F` on `$0DD`), whose stock `$018E6E` table stopped at fighter ID `$24`.
  - **Fix installed:** Removed the KO sound word from `$19E` (`DOWN` stays silent on KO scream) and relocated the 16 per-fighter `$3100..$310F` universal voice tables in `match_install.py` (`$0BA300`, 64 slots, raising `$018E96` cap from `$24` to `$3F`, preserving all 37 stock entries verbatim and zero-filling unused slots as `$016A70` no-ops), wiring `$E004` (Guile), `$E005` (Dhalsim), and `$E006` (Chun-Li) into `$3106` and `$310F`. By owner decision, [ticket 07](07-standing-crouching-and-air-hit-reactions.md#comments) owns filling `$3102`–`$3104` in that same relocated table for short hit/DOWN voices.
  - Determinism: rebuilt `cand-ko` and `cand-ko-repeat` produced **20/20 identical ROM hashes** (`271-pd.bin` SHA-256 `2f273abcd2c5cd34264c156bc7c6e12cf63ca4c05e407b139b8e17fe90bc0a61`, `route-f.bin` SHA-256 `28fe01910a15478a9c171dc3a5aba0b454a1f356aff06147e15c859aff61545e`). `271-v1c.v1`, `271-v2c.v2`, `271-m1c.m1`, and the `$016CC2` sound table match stock byte-for-byte.
  - Red first on `cand-hardened`: `ko-p1` and `ko-p2` failed **6/6** (`lethal hit entered $000 instead of $0DA`).
  - Green on updated `cand-ko`: `match.trio_fault_replay` **39/39** (36 `PASS` including all 6 KO scenarios: `KO $0DA (45f) -> $0DC -> $03F (20f) -> $000 -> control (f21)`, 3 `OBS` on `up`, 0 `FAIL`, 0 `ERROR`); `match.idle_native_replay` **6/6 PASS**; `match.idle_proof` **16/16 PASS**; `match.intro_proof --order-frame 4280` **3/3 PASS** (3 PNGs visually inspected); visual KO frames inspected under `private/work/basic-combat-ko/ko-visual-proof*`; `test_route_f_trio_runtime.py` **9/9 PASS** (3 intro voices + 3 `DOWN` checks confirming zero KO scream + 3 full 3-KO matches confirming each fighter's KO scream plays once via native `$3106` only on final `K.O.`); full `pytest tools/kof2003 tools/roadmap` green.
  - Rehearsal shortcut: `Jogar-Ensaio.cmd` points to `private\work\basic-combat-ko\cand-ko\Jogar-Ensaio.ps1` (`--agora` confirmed no other active ticket held `rehearsal`); `Jogar-Ensaio.cmd -Smoke` exited `0` (`100.00% native`, `0` uncovered entry points).
- **Stage counts (Ticket 01, preliminary until owner proof closes):**
  - `T = 12` new pytest cases: Guile `3` (`test_round_fighter` KO/entry + `test_route_f_trio_runtime` `DOWN` & final-KO `$3106`), Dhalsim `3`, Chun-Li `3`, Shared `3` (`test_trio_fault_replay` P1/P2 `assess_ko` pass + rejection suite); plus 6 live red/green replay scenarios (`ko-p1`/`ko-p2` × 3 fighters).
  - `E = 4` post-first-green rework rounds (15 file edits: Route F audio-control isolation, `/code-review` cleanup, removing the `DOWN` KO scream from `$19E`, and relocating `$018E6E` in `match_install.py` for authentic `$3106` final-KO voice dispatch).
  - `R = 2` (owner caught KO scream during `DOWN` in Rehearsal, then caught missing final-`K.O.` scream before `$3106` relocation; both resolved and verified in `cand-ko`).
  - `I = 0` (all thresholds, animations, physics, KO voices, and stock `DOWN` vs. final `K.O.` `$3106` dispatch directly measured in MAME 0.289 and native replays).

### Português (Brasil)

Todos os critérios de engenharia, verificação, revisão de código e atalho do Ensaio estão concluídos no candidato `private/work/basic-combat-ko/cand-ko/` (reconstruído com despacho nativo de grito de KO em `$3106`); o ticket permanece `status: open` (`triage: ready-for-human`) aguardando apenas a confirmação final do dono no Ensaio.

- **Contrato da guarda e motivo de `$0F0`/`$0FE` não mudarem:** `tools/kof2003/import_slot/stage_guard.py` não foi alterado. Somente `$03F` (`$0252D6`) e `$0DA–$0DD` (`$03DBF4`, `$03DC06`, `$03DC1E`, `$03DC36`) saíram da guarda via `state.bin`. Os slots `$0F0`/`$0FE` não precisaram ser instalados: no quadro do golpe fatal, o `FALLBACK_HANDLER` chama `$04055E` sem limpar `+$158`/`+$159` nem o bit de KO do membro (`$2FE900`/`$2FED00` bit 7), então `$03CE68` grava `$0DA` no quadro seguinte enquanto o cenário `hit` fora do KO mantém a expectativa atual.
- **Poses verificadas, física e áudio de `DOWN` × `K.O.` final (`R = 2`):** `$0DA–$0DD` usam as linhas `VERIFIED` da sequência de KO do SVC (`$11B`, `$11F`, `$135`, `$139`, `$148`, tabela `$0AF5C4` e endereços `$02D3D0..$02D526`) nos 36 scripts de reação de KO alcançáveis por `$03D700`, com física medida empacotada a partir de parâmetros numéricos nomeados. O `$03F` mantém handler, arco e tempo de `20` quadros originais do KOF 2003, com `$384`/`$385` mapeados nas animações `VERIFIED` `$05`/`$06` do SVC (`$028F48`/`$028FAC`). Nas provas do Ensaio, o dono apontou primeiro que o `DOWN` (parceiro vivo) não deve dar grito de KO e depois confirmou que o grito precisa continuar tocando no `K.O.` final. Confirmamos no MAME 0.289 e em `$019402`/`$0194E8`/`$019528`/`$018E6E` que `$19E` não tem som nos originais e que só o `K.O.` final dispara `$3106`/`$310F`; removemos o som de `$19E` e realocamos as 16 tabelas universais `$3100..$310F` em `match_install.py` (`$0BA300`, 64 slots, teto `$018E96` elevado de `$24` para `$3F`, preservando as 37 entradas originais), ligando `$E004`–`$E006` apenas em `$3106` e `$310F`. O [ticket 07](07-standing-crouching-and-air-hit-reactions.md#comments) preencherá `$3102`–`$3104` nessa mesma tabela para os grunhidos curtos de golpe e `DOWN`.
- **Candidato e bateria (`private/work/basic-combat-ko/cand-ko`):** `20/20` hashes de ROM idênticos em duas montagens (`271-pd.bin` SHA-256 `2f273abcd2c5cd34264c156bc7c6e12cf63ca4c05e407b139b8e17fe90bc0a61`, `route-f.bin` `28fe01910a15478a9c171dc3a5aba0b454a1f356aff06147e15c859aff61545e`); `271-v1c.v1`, `271-v2c.v2`, `271-m1c.m1` e tabela `$016CC2` idênticos ao original; vermelho primeiro `6/6` no `cand-hardened`; verde no `cand-ko` atualizado com `trio_fault_replay` `39/39` (`36 PASS` incluindo os 6 KOs, `3 OBS` em `up`), `idle_native_replay` `6/6`, `idle_proof` `16/16`, `intro_proof` `3/3`, `test_route_f_trio_runtime.py` `9/9` (3 intros + 3 provas de `DOWN` sem grito + 3 lutas de 3 KOs provando o grito apenas no `K.O.` final via `$3106`) e `pytest` completo verde. Atalho `Jogar-Ensaio.cmd` apontando para o novo `cand-ko` com `-Smoke` `100.00% native`.
- **Contagens da etapa (Ticket 01):** `T = 12` novos casos pytest (Guile `3`, Dhalsim `3`, Chun-Li `3`, Compartilhado `3`; além dos 6 cenários red/green no replay nativo), `E = 4` rodadas pós-primeiro-verde (`15` edições de arquivos), `R = 2` (ajustes de áudio `DOWN` × `K.O.` final após provas do dono), `I = 0`.
