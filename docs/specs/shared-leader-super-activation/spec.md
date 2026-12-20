---
title: "Shared Leader Super activation"
status: open
triage: ready-for-agent
---

# Shared Leader Super activation

## Problem Statement

The project needs a single activation rule for Leader Supers. A player should be able to predict when the active fighter may spend Power Stocks and when a flash and freeze confirm the start of the action. The team needs to verify these rules with a controlled action before integrating a full move set.

## Solution

Exercise the shared activation path in a private candidate based on `chunli-v12` with an original test action that returns to neutral. Reuse the Base Game's presentation path for Leader Supers. A native match replay on each side shows the selected action, the Power Stock change and the presentation outcome. The team can compare those observations with the documented Iori control.

## User Stories

1. As a Team Leader, I want to activate a direct Leader Super with two Power Stocks so I can spend the meter I have earned.
2. As a Team Leader holding more than two stocks, I want a direct activation to spend exactly two so I can keep the remainder.
3. As a Team Leader with one stock, I want an unavailable Leader Super attempt to preserve my stock so I can use it later.
4. As a player controlling a teammate, I want a Leader Super attempt to leave my stock intact so the leader retains access to the team's meter.
5. As a Team Leader above half life, I want to use the move whenever I meet its stock and state requirements so my health does not limit my choice.
6. As a Team Leader who has replenished my stocks, I want to activate again in the same match so I can use the meter twice if I earn it.
7. As a player switching sides, I want the same activation rule on both sides so I can rely on the same cost and presentation.
8. As a player using an allowed Super Cancel, I want the transition to spend exactly three stocks so I can account for the surcharge.
9. As a player with too few stocks for a Super Cancel, I want the rejected transition to preserve the stocks I have.
10. As a player attempting a denied cancel, I want the current action to continue without a screen flash or a pause so the attempt does not disrupt combat.
11. As a player watching an accepted activation, I want one Leader Super flash and one freeze so I can recognize the action's start.
12. As an opponent, I want the freeze to end and match updates to resume so I can continue to play.
13. As a maintainer, I want an empty input run and an ordinary Super control so I can distinguish Leader Super presentation from ordinary match activity and a different spend.
14. As a maintainer, I want an original test action exercising the regular entry point so I can verify the shared mechanic independently of a complete character move set.

## Implementation Decisions

- The fighter's command reader supplies a recognized action and a requested transition. The shared path uses the active fighter's Team Leader status, current action and stocks. An allowed cancel must come from a transition declared for that action. [ADR 0007](../../adr/0007-imported-exceeds-become-leader-supers.md)
- Check eligibility and stock before committing any change. On success, start the selected action, deduct the cost once and request the native Leader Super flash and freeze once. Held input during the same action must not repeat the spend or the presentation. A direct entry costs two stocks and an allowed cancel costs three. A rejected request preserves the current action and stocks and produces no Leader Super presentation.
- Hold no per-match usage flag. A later valid request may activate again after stock is replenished. Check the match's current Team Leader on each side at the time of the request.
- Use a small original action with a deterministic start and return to neutral. Its command and allowed transition belong to the test action. Charge timing, movement and attacks from a specific existing character are outside this proof.

## Testing Decisions

- Use the existing native match replay with two scripted controllers as the main test seam. Run the positive case first on the incoming candidate and confirm it fails because the test action cannot enter the shared activation path. The test must go through the normal action request and may set fixture values for stock or leadership before the input.
- On P1 and P2, run direct activation at two and three stocks, at one stock, as a non-leader at two stocks, above half life, and twice in the same match after a controlled stock refill. Also run an allowed cancel at three stocks, the same cancel at two stocks, a denied cancel with three stocks and a no-input control.
- For a successful request, check the action start, exact stock delta, one flash of the Leader Super kind, the freeze interval and recovery of match updates. Use the 28-frame stock control as the reference for a native freeze without hitstop. For a rejected request, assert no Leader Super state change, debit or presentation before the caller may try a separate action. Use a command exclusive to the test action in the rejection scenarios so ordinary Super fallback cannot hide the result.
- Run the focused tier for the shared activation and its replays. Record any native failure relative to the `chunli-v12` baseline and list the known intermittent Route F access violation separately. [Delivery tiers](../special-ops-specials/spec.md#delivery-speed) · [Baseline and native control](../special-ops-leader-supers/issues/01-guile-sonic-hurricane.md#comments)

## Out of Scope

- Existing character moves, their animations, voices and effects, as well as the rest of any character's repertoire.
- Route F crash diagnosis, game-wide damage scaling and changes to ordinary Super behavior.
- Rehearsal publication in this first delivery.

## Further Notes

The native Iori control passed 12 cases on `chunli-v12`, six per side. For Iori, an unavailable Leader Super attempt can enter an ordinary Super that has its own spend, flash and freeze. Identify the Leader Super presentation together with the stock delta and action entry. The test inputs, traces and candidate builds stay in `private/`. [Native activation control](../special-ops-leader-supers/issues/01-guile-sonic-hurricane.md#native-activation-control-codex)

## Português (Brasil)

### Problema e solução

O projeto precisa de uma regra única para decidir quando o lutador ativo pode gastar estoques e iniciar um Leader Super com flash e pausa. A primeira prova usa um golpe original de teste num candidato privado baseado no `chunli-v12`. O replay dos dois lados mostra o início da ação, o gasto e a apresentação, com o controle nativo do Iori como referência.

### Histórias de usuário

1. Como Líder, quero ativar o Leader Super diretamente com dois estoques para poder gastar a barra que acumulei.
2. Como Líder com mais de dois estoques, quero que a ativação direta gaste exatamente dois para guardar o restante.
3. Como Líder com um estoque, quero que uma tentativa indisponível preserve a barra para um uso posterior.
4. Como jogador controlando outro integrante da equipe, quero que a tentativa preserve a barra para o Líder.
5. Como Líder acima de meia vida, quero usar o golpe quando atender às condições de estado e de estoque.
6. Como Líder que repôs a barra, quero ativar de novo na mesma luta para aproveitar o estoque recuperado.
7. Como jogador dos dois lados, quero o mesmo custo e a mesma apresentação em P1 e P2.
8. Como jogador usando um Super Cancel permitido, quero gastar exatamente três estoques para contar com o custo adicional.
9. Como jogador sem estoque para um Super Cancel, quero que a tentativa recusada preserve a barra que tenho.
10. Como jogador tentando um cancelamento proibido, quero que a ação atual prossiga sem flash nem pausa.
11. Como jogador, quero um flash de Leader Super e uma pausa para reconhecer o início da ação aceita.
12. Como adversário, quero que a pausa termine e a luta volte a andar para poder continuar jogando.
13. Como mantenedor, quero controles sem comando e com super comum para distinguir a apresentação de Leader Super da atividade normal da luta e de outro gasto de barra.
14. Como mantenedor, quero verificar o caminho normal com um golpe original de teste para isolar a mecânica compartilhada do repertório completo de um lutador.

### Decisões de implementação

- O leitor de comando entrega a ação reconhecida e a transição pedida. A lógica compartilhada confere se o lutador ativo é o Líder, se a transição é válida e se há estoque. A transição de cancelamento precisa estar declarada para a ação.
- Na entrada direta aceita, iniciar a ação, gastar dois estoques e acionar o flash e a pausa do Leader Super uma vez. No cancelamento permitido, gastar três. Manter o comando pressionado durante a ação não repete gasto nem apresentação. Na recusa, preservar a ação atual e a barra sem acionar a apresentação de Leader Super.
- Conferir a liderança e os estoques em cada tentativa. O uso anterior na luta não bloqueia uma nova ativação válida.
- O golpe original de teste tem início e retorno ao neutro observáveis. Ele define o próprio comando e uma transição permitida para exercitar o cancelamento.

### Decisões de teste

- Reaproveitar o replay nativo com dois controles por roteiro. Primeiro confirmar que o cenário positivo falha no candidato de entrada por falta da nova ativação. Os casos podem preparar estoque e liderança antes do comando, que percorre a entrada normal.
- Em P1 e P2, cobrir dois e três estoques, um estoque, lutador fora da liderança, vida acima da metade e segundo uso após reposição controlada. Cobrir também cancelamento permitido com três e com dois estoques, cancelamento proibido com três estoques e ausência de comando.
- Na aceitação, conferir entrada na ação, débito exato, tipo e quantidade de flashes, pausa e retomada da luta. A pausa do controle durou 28 quadros sem pausa de impacto. Na recusa, verificar que o pedido de Leader Super não provoca débito, mudança de ação ou apresentação. Usar um comando exclusivo para o golpe de teste nesses casos.
- Rodar o nível focado e comparar com o `chunli-v12`. Registrar à parte o travamento intermitente conhecido da Rota F. Os 12 controles do Iori já estão registrados. [Níveis de teste](../special-ops-specials/spec.md#delivery-speed) · [Controle nativo](../special-ops-leader-supers/issues/01-guile-sonic-hurricane.md#native-activation-control-codex)

### Fora do escopo

Golpes, animações, vozes e efeitos de personagens existentes, investigação do travamento da Rota F, escala geral de dano, mudanças em supers comuns e publicação no Ensaio nesta primeira entrega. Os replays, rastros e builds ficam em `private/`.
