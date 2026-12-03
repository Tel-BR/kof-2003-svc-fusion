---
title: "KO fall, lie-down and next-teammate entry"
triage: ready-for-agent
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

- [ ] **Reconfirm the KO measurements before using them as thresholds.** Repeat the research 16 runs on MAME 0.289 or on the native player: stock KOF 2003 KOs with a teammate available and on the last fighter, and the SVC KO sequence of the trio. Add at least one P2-side KO. Record the version, method and results in this ticket, and explain every difference from the MAME 0.242 numbers. Tests use the reconfirmed values only. Fact: the Linux VM of research 16 reaches neither MAME 0.289 (`~/MAME/mame.exe` on Windows) nor the native player (a Windows build). Run them from the Windows host or ask the owner.
- [ ] Red first: the native fault replay gains a KO-with-teammate scenario for each fighter on both sides. It fails on `cand-hardened`.
- [ ] The lethal hit commits `$0DA` on the next frame. The fall ends in `$0DC`, and `$0DC` never commits `$000`. The team-change request is raised, and the next living teammate enters `$03F`. That teammate lands on the defeated fighter's X, returns to `$000` and obeys input within the reconfirmed frame counts.
- [ ] The defeated fighter leaves active play: its body is hidden as in stock KOF 2003, and it never takes input or a state again during the round.
- [ ] The fall and lie-down use `VERIFIED` matrix rows mapped from the SVC KO sequence (`$11B`, `$11F`, `$135`, `$139`, `$148`), each with the SVC program address that requests it. The `$384`/`$385` poses are `VERIFIED` or `OWNER_APPROVED`.
- [ ] The KO states leave the guard layer only through their `state.bin` entries (handoff rules 1 and 4). The non-KO `hit` scenario keeps its current expectation. If the lethal path needs the reaction slots `$0F0`/`$0FE`, the ticket records why and what changed.
- [ ] Each fighter's KO voice plays through Route F at the measured frame, verified one fighter at a time. The stock sound files and the `$016CC2` table stay unchanged.
- [ ] The handoff's regression battery (section 4) stays green. Two builds give 20 identical ROM hashes. The Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows, and the report tells the owner how to play the KO.
- [ ] Owner proof: in Rehearsal, the owner plays a KO with a teammate available and confirms the defeated fighter leaves and the new fighter can be controlled.
- [ ] Stage counts (T/E/R/I) for this ticket are recorded in its Resolution.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] **Reconfirmar as medidas de KO antes de usá-las como limiares.** Repetir as medições da pesquisa 16 no MAME 0.289 ou no player nativo: KOs do KOF 2003 original com parceiro disponível e no último lutador, e a sequência de KO do trio no SVC. Incluir pelo menos um KO do lado P2. Registrar neste ticket a versão, o método e os resultados, e explicar cada diferença em relação ao MAME 0.242. Os testes usam só os valores reconfirmados. A VM Linux da pesquisa 16 não alcança o MAME 0.289 (no Windows) nem o player nativo (build Windows). Rodar pelo Windows ou pedir ao dono._
- _[ ] Teste vermelho primeiro: o replay de falhas ganha um cenário de KO com parceiro para cada lutador, nos dois lados. Ele falha no `cand-hardened`._
- _[ ] O golpe fatal grava `$0DA` no quadro seguinte. A queda termina em `$0DC`, e o `$0DC` nunca grava `$000`. O pedido de troca é feito e o próximo parceiro vivo entra em `$03F`. Ele aterrissa no X do derrotado, volta a `$000` e obedece ao controle dentro das contagens reconfirmadas._
- _[ ] O derrotado sai da luta: o corpo some como no KOF 2003 original e nunca mais recebe comando ou estado no round._
- _[ ] Queda e corpo deitado usam linhas `VERIFIED` mapeadas da sequência de KO do SVC, cada uma com o endereço do SVC que a pede. As poses de `$384`/`$385` são `VERIFIED` ou `OWNER_APPROVED`._
- _[ ] Os estados de KO saem da guarda só pelas entradas do `state.bin` (regras 1 e 4 do handoff). O cenário `hit` fora do KO mantém a expectativa atual. Se o caminho fatal precisar dos slots de reação `$0F0`/`$0FE`, o ticket registra o motivo e o que mudou._
- _[ ] A voz de KO de cada lutador toca pela Rota F no quadro medido, verificada um lutador por vez. Arquivos de som e tabela `$016CC2` originais inalterados._
- _[ ] Bateria de regressão do handoff verde, duas montagens com 20 hashes iguais e atalho do Ensaio reapontado conforme o passo 5 do protocolo paralelo, com instruções de teste ao dono._
- _[ ] Prova do dono: no Ensaio, um KO com parceiro disponível; o derrotado sai e o novo lutador obedece ao controle._
- _[ ] Contagens da etapa (T/E/R/I) deste ticket registradas na resolução._
- _[ ] Nada dos jogos versionado fora de `private/`._
