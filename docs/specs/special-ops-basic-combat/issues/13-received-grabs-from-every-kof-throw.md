---
title: "Received grabs from every KOF 2003 throw"
triage: ready-for-agent
status: open
assignee: claude
touches: [rehearsal, program-rom, graphics-rom, import-tools]
---

# 13 Received grabs from every KOF 2003 throw

[Parent specification](../spec.md) · After Basic Combat

## What to build

Guile, Dhalsim and Chun-Li can be grabbed by every throw, special grab and super grab of the stock KOF 2003 fighters. Each time, they are held under the attacker's choreography and released at the intended next state. KOF 2003 rules govern the mechanics: the victim state, the victim action chosen by the thrower, step timing, position offsets, release, fall and wake-up. SVC supplies only the drawings, taken from SVC's universal throw-victim poses. The method must scale: a future SVC import gets every received grab from the same declarative table with no per-fighter choice, and each throw imported later adds one row to that table.

_PT-BR: Guile, Dhalsim e Chun-Li podem ser agarrados por todos os agarrões normais, especiais e supers dos lutadores originais do KOF 2003. Em cada caso ficam presos à coreografia do atacante e saem no estado seguinte esperado. A mecânica segue as regras do KOF 2003: estado da vítima, ação de vítima escolhida pelo atacante, tempo de cada passo, posições, soltura, queda e levantar. Do SVC vêm só os desenhos, tirados das poses universais de vítima de agarrão do SVC. O método precisa escalar: um importado futuro do SVC recebe todos os agarrões sofridos pela mesma tabela declarativa, sem escolha por lutador, e cada agarrão importado depois acrescenta uma linha nessa tabela._

## Blocked by

- [08 Knockdown, wake-up and dizzy](08-knockdown-wake-up-and-dizzy.md)

## Acceptance criteria

- [ ] Inventory: every stock KOF 2003 throw, special grab and super grab, with its thrower, input, victim state, victim action (the `$270`-`$2C4` range plus character tail states), step timing, release and next state. Measured on stock fighters, both sides, and recorded with counts.
- [ ] Each victim action is mapped to SVC universal throw-victim poses (`$178`-`$1C6` range, starting at `$1A0`). When the thrower also exists in SVC, the mapping comes from the same throw measured in SVC. When the thrower exists only in KOF 2003 (for example Ash), the owner decides the rule before any such row is filled. The table cites its evidence and refuses unverified rows.
- [ ] Red first: native replay scenarios for each fighter on both sides. The existing `grab-c`/`grab-d` scenarios (Kyo against P1, Ash against P2) are the first ones; specials and supers are added as the inventory covers them.
- [ ] Normal throws pass: the victim is held for the measured time, cannot act, follows the attacker's position offsets, is released, falls, wakes up and returns to `$000` with no lock flags left. Damage follows KOF 2003.
- [ ] Special and super grabs pass with the same checks, including grabs that end in a knockdown family already installed by ticket 08.
- [ ] Throw escape: when the victim inputs KOF 2003's throw escape in its window, both fighters separate through the stock KOF escape states and timing, with the victim's escape animation drawn from SVC's throw-escape poses, and both return to control. Grabs that stock KOF 2003 makes unescapable stay unescapable. Red first, for each fighter on both sides.
- [ ] Release safety: a KO during the grab, a time-over during the grab, and the attacker being hit while holding all release the victim to a valid state, as stock KOF 2003 does.
- [ ] Owner proof: side-by-side clips (stock KOF 2003 victim against the imported victim) for a representative throw of each choreography family, plus play in Rehearsal with player 2 on the keyboard. Clips are kept under `private/`.
- [ ] The handoff regression battery stays green, two builds give 20 identical ROM hashes, and the Rehearsal shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] No game data or derived assets are committed outside `private/`.

_PT-BR:_

- _[ ] Inventário: todos os agarrões normais, especiais e supers dos originais do KOF 2003, com atacante, comando, estado da vítima, ação de vítima (faixa `$270`-`$2C4` mais estados de cauda de cada personagem), tempos, soltura e estado seguinte. Medido nos originais, dos dois lados, com contagens._
- _[ ] Cada ação de vítima é mapeada para as poses universais de vítima do SVC (faixa `$178`-`$1C6`, começando em `$1A0`). Quando o atacante existe no SVC, o mapeamento vem do mesmo agarrão medido no SVC. Quando ele só existe no KOF 2003 (por exemplo o Ash), o dono decide a regra antes de preencher essas linhas. A tabela cita a evidência e recusa linhas não verificadas._
- _[ ] Teste vermelho primeiro: cenários de replay nativo para cada lutador nos dois lados. Os `grab-c`/`grab-d` existentes (Kyo contra o P1, Ash contra o P2) são os primeiros; especiais e supers entram conforme o inventário avança._
- _[ ] Agarrões normais passam: a vítima fica presa pelo tempo medido, sem controle, segue as posições do atacante, é solta, cai, levanta e volta a `$000` sem travas. O dano segue o KOF 2003._
- _[ ] Agarrões especiais e supers passam nas mesmas verificações, incluindo os que terminam numa queda já instalada pelo ticket 08._
- _[ ] Escape de agarrão: quando a vítima faz o escape de agarrão do KOF 2003 na janela certa, os dois se separam pelos estados e tempos do escape original, com a animação de escape da vítima tirada das poses de escape do SVC, e os dois voltam ao controle. Agarrões que o KOF 2003 não deixa escapar continuam sem escape. Teste vermelho primeiro, para cada lutador nos dois lados._
- _[ ] Soltura segura: KO durante o agarrão, tempo esgotado durante o agarrão e atacante atingido enquanto segura sempre soltam a vítima num estado válido, como no KOF 2003 original._
- _[ ] Prova do dono: clipes lado a lado (vítima original do KOF 2003 contra a vítima importada) de um agarrão representativo de cada família de coreografia, e jogar no Ensaio com o player 2 no teclado. Clipes em `private/`._
- _[ ] Bateria de regressão do handoff verde, 20 hashes de ROM iguais em duas montagens e atalho do Ensaio reapontado conforme o passo 5 do `parallel-work.md`._
- _[ ] Nada dos jogos versionado fora de `private/`._

## Starting facts / Fatos de partida

See the [2026-12-07 received-grabs comment in ticket 08](08-knockdown-wake-up-and-dizzy.md#2026-12-07--received-grabs-red-scenarios-and-the-kofsvc-throw-victim-facts): stock victim states `$17C`/`$17D` and action `$28C` for Kyo's throw, one victim action per thrower, SVC throws on A+B or C+D, universal SVC victim poses identical across the three donors, and SVC Kyo's ten victim poses matching KOF `$28C` step for step. Diagnosis scripts: `private/work/basic-combat-kd/diag/stock_throw.py`, `probe_attacker.py` and `svc_throw.py`.

_PT-BR: Ver o comentário de 07/12/2026 sobre agarrões sofridos no ticket 08: estados `$17C`/`$17D` e ação `$28C` do agarrão do Kyo, uma ação de vítima por atacante, agarrão do SVC em A+B ou C+D, poses universais de vítima iguais nos três doadores e as dez poses do Kyo no SVC casando passo a passo com `$28C`. Scripts de diagnóstico em `private/work/basic-combat-kd/diag/`._

## Comments

### 2026-12-07 — Owner decisions before implementation

- **Throwers that exist only in KOF 2003.** Their victim choreographies are correlated with the SVC throw-victim sequence that already exists for the same kind of grab. The owner expects every KOF victim choreography to have an SVC equivalent. The correlation is part of the declarative table and cites its evidence.
- **Unclear cases.** The agent decides, records each case in this ticket, and shows it in the side-by-side clips for the owner's review, instead of stopping.
- **Throw escape.** The owner added the throw-escape animation to the scope (2026-12-07).
- **Scope.** All of it in one go: normal throws, special grabs and super grabs, split across subagents where useful.

_PT-BR: Decisões do dono antes de implementar. Atacantes que só existem no KOF 2003 são correlacionados com a sequência de vítima do SVC que já existe para o mesmo tipo de agarrão; o dono espera que toda coreografia do KOF tenha equivalente no SVC, e a correlação faz parte da tabela declarativa com evidência. Casos duvidosos: o agente decide, registra aqui e mostra nos clipes lado a lado para revisão. Escape de agarrão incluído no escopo pelo dono. Escopo: tudo de uma vez (normais, especiais e supers), dividido em subagentes quando útil._

