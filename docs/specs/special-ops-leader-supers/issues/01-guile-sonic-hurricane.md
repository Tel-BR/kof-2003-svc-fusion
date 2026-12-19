---
title: "Guile's Sonic Hurricane and the shared Leader Super path"
triage: ready-for-agent
status: open
assignee:
touches: [program-rom, graphics-rom, sound-rom, import-tools]
---

# 01 Guile's Sonic Hurricane and the shared Leader Super path

[Parent specification](../spec.md)

## What to build

On a private candidate based on `chunli-v12`, Guile can perform *Sonic Hurricane* with `[←] → ← →` + A+C on either side. This move establishes the shared activation path for Team Leader eligibility, stock spend, flash and freeze. Its charge reader and move behavior follow SVC. Produce the side-by-side clip and a private candidate for Dhalsim's delivery.

_PT-BR: Num candidato privado a partir do `chunli-v12`, Guile executa o Sonic Hurricane com `[←] → ← →` + A+C dos dois lados. O golpe inaugura o caminho comum de liderança, gasto, flash e pausa. A carga e o comportamento do golpe seguem o SVC. Preparar o clipe lado a lado e o candidato privado que servirá de base ao Dhalsim._

## Blocked by

None. Private implementation can start now.

## Acceptance criteria

### High-reasoning phase

- [x] Establish the full-tier baseline on `chunli-v12`, citing prior results where they cover the same candidate and checks. Record the known Route F crash and any new baseline findings separately.
- [ ] Measure Guile in one MAME 0.289 pass over his super and Exceed inventory. Record the Leader Super's command boundaries, move behavior, cues and source evidence on both sides. Select a stock KOF 2003 Leader Super control and verify the expected eligibility, stock spend and presentation on its native trace.
- [ ] Record the shared activation design, any owner decision if the SVC buffer needs a temporary substitute and the `Low-reasoning plan`.

### Build phase

- [ ] Add native replay cases that fail on the incoming candidate first. On the new candidate, cover both sides, SVC charge and execution boundaries, hit, guard, whiff and return to control, with the measured movement, boxes, contact sequence and damage fraction.
- [ ] A direct activation as Team Leader spends two stocks and triggers the native Leader Super flash and freeze once. Controls cover one stock, a non-leader with enough stock, above-half-life use, repeat use in the same match and the denied special-to-super cancel. Rejected activations preserve stocks and leave the presentation idle.
- [ ] Prove Guile's own cues with the Route F controls, record the verified Fighter Declaration evidence and run the focused tier. Produce one side-by-side clip and hand the private candidate forward to ticket 02. The combined Ensaio publication is tracked by ticket 03 of this spec.

_PT-BR: Na fase alta, registrar a bateria de referência e a falha conhecida da Rota F, medir o Guile numa passada do MAME, escolher um Leader Super original como controle e deixar o plano. Na montagem, rodar os cenários vermelhos primeiro e conferir carga, acerto, defesa, erro e recuperação dos dois lados. Confirmar liderança, gasto, flash, pausa, uso acima de meia vida, repetição e recusa do cancelamento de especial. Verificar os sons pela Rota F e entregar o clipe e o candidato privado para o ticket do Dhalsim._

## Comments

### High-reasoning findings (codex)

**Baseline.** Reuse the full-tier `chunli-v12` run recorded in [Specials ticket 03](../../special-ops-specials/issues/03-chun-li-specials-aerial-commands-and-stage-approval.md#2026-12-19--stage-approval-in-progress-handoff-claude). The private records are in `private/work/special-ops-specials/approval/`, with the 20 matching ROM hashes in `private/work/special-ops-specials/chunli-v12-rom-hashes.json`. The suite finished with 1,133 passes, six pre-existing failures and 53 skips. The inherited replay differences include the aerial C expectations, two Tenshokyaku D failures and six Quick Shift cases tied to concurrent work. Results are historical. This review ran no new battery.

**Known Route F crash.** The original `far-d-mixed` run exited with access violation `0xC0000005`. The focused replay subsequently passed 96/96 times without the debugger. The cause remains open. The other initial Route F differences were the aerial C expectation and the one-frame KO-DOWN comparison against the separately built unvoiced control. [Technical follow-up and fault capture](../../special-ops-specials/issues/03-chun-li-specials-aerial-commands-and-stage-approval.md#2026-12-19--route-f-crash-replay-and-fault-capture-codex)

**Shared activation design.** The caller supplies a recognized action and whether its transition is direct or an allowed cancel. The shared path checks the active fighter's Team Leader eligibility, the transition and the stock count before changing state. A successful transition spends two stocks for a direct entry or three for an allowed cancel, starts the move and emits a single presentation request. Exercise the contract first with a synthetic action on both sides. Check exactly enough stock, one stock, non-leader, above half life, repeat after replenishing stock and a denied cancel. For every rejection, check unchanged stock and no move start, flash or freeze. [ADR 0007](../../../adr/0007-imported-exceeds-become-leader-supers.md)

Iori's original Leader Super is a candidate control. The owner observed a 3-to-1 stock change and the red flash in MAME. The existing scripted native match failed to start the move, so the positive native trace for eligibility, stock spend, flash and freeze is pending. The activation design can be carried into a separate spec for an original action. This ticket's faithful reproduction of the existing move and its audiovisual assets remains outside this handoff. The build phase of this ticket has no approved plan. [Native match and MVS evidence](../../first-svc-character-import/issues/02-complete-native-single-match.md)

### Achados da fase de raciocínio alto (PT-BR)

**Referência.** A bateria completa registrada no ticket 03 dos Especiais vale para o mesmo `chunli-v12`. A suíte terminou com 1.133 aprovados, seis falhas preexistentes e 53 pulados. Os replays já registravam diferenças no C aéreo, duas falhas no Tenshokyaku D e seis casos de Quick Shift do trabalho em paralelo. Esta revisão consultou resultados anteriores e não rodou uma nova bateria. [Resultados da bateria](../../special-ops-specials/issues/03-chun-li-specials-aerial-commands-and-stage-approval.md#2026-12-19--stage-approval-in-progress-handoff-claude)

**Travamento conhecido da Rota F.** A execução original de `far-d-mixed` saiu com violação de acesso `0xC0000005`. O replay focado passou depois 96 de 96 vezes sem depurador. A causa continua em aberto. As outras diferenças na Rota F foram a expectativa do C aéreo e um quadro de desvio no KO-DOWN diante do controle sem voz compilado à parte. [Investigação e captura da falha](../../special-ops-specials/issues/03-chun-li-specials-aerial-commands-and-stage-approval.md#2026-12-19--route-f-crash-replay-and-fault-capture-codex)

**Ativação compartilhada.** O chamador entrega a ação reconhecida e informa se é uma entrada direta ou um cancelamento permitido. A lógica comum verifica a liderança do lutador ativo, a transição e o estoque antes de alterar o estado. Quando aceita, gasta dois estoques na entrada direta ou três no cancelamento permitido, inicia o golpe e solicita flash e pausa uma vez. Um teste com ação sintética deve cobrir os dois lados, estoque exato, um estoque, lutador fora da liderança, vida acima da metade, repetição após recuperar estoque e recusa de cancelamento. Toda recusa deve preservar o estoque e deixar golpe, flash e pausa inativos. [ADR 0007](../../../adr/0007-imported-exceeds-become-leader-supers.md)

O Leader Super original do Iori é candidato a controle. O dono observou o estoque cair de três para um e viu o flash vermelho no MAME. O roteiro nativo existente não conseguiu iniciar o golpe. Falta um rastro nativo positivo que confirme liderança, gasto, flash e pausa. O desenho da ativação pode seguir numa spec separada para um golpe original. A reprodução fiel do golpe existente e de seus recursos audiovisuais ficou fora desta passagem. A montagem deste ticket segue sem plano aprovado. [Partida nativa e evidência no MVS](../../first-svc-character-import/issues/02-complete-native-single-match.md)
