---
title: "Reverse fighter conversion probe"
status: closed
triage: ready-for-agent
---

# Reverse fighter conversion probe

## Problem statement

The first cross-game Versus proof needs evidence about how much of a fighter conversion can be driven by data when SVC Chaos is the Base Game. The existing forward import has evidence for selection and round entrance. The reverse probe needs a working SVC reference and a recorded change in combat under SVC rules. [Versus fusion feasibility ticket](../../wayfinder/versus-fusion/tickets/04-compare-import-effort.md)

## Solution

Convert the damage of one grounded normal from the KOF 2003 version of a Shared Character into the SVC version's live 1v1 round using MAME. Choose a normal with a single clean hit and a converted damage value distinct from the stock SVC result. Prefer Kyo if the existing replays can reach the same action on both games. Measure the fraction of a full life bar removed by the Donor Game normal, then scale and round it to the nearest SVC health unit. Deliver that value to the Base Game combat engine before it applies damage. The SVC engine resolves contact, guard and damage using its own rules.

## User stories

1. As the owner, I want a stock SVC control recorded alongside the conversion so I can see which behavior changed.
2. As the owner, I want to know whether a Donor Game combat value can enter a live SVC 1v1 while the SVC engine still resolves the attack.
3. As the owner, I want a breakdown of reusable setup and fighter-specific work so I can choose a realistic first Versus proof.
4. As a future implementer, I want the MAME reference result and the native-runtime status documented independently so I can reproduce each investigation.

## Implementation decisions

- Use the owner's dumps with the project's scripted MAME MVS replay as the test interface. Use native SVC selection, the selected fighter's original SVC action and an unmodified defending fighter. Change one damage parameter through a private, action-scoped adapter before the engine commits health. Use the existing character assets in place.
- Obtain the donor life fraction from an actual KOF 2003 hit and record the input, identities, damage and full health for each game. Keep scripts using game data, traces, captures and any experimental patches under `private/`.
- Account separately for finding the game-level integration point, measuring and binding the selected move, and replaying the controls. Compare the measured slice with the forward import by subsystem and label estimates explicitly.

## Testing decisions

- Run a stock KOF 2003 donor round and a stock SVC 1v1. Confirm that the selected action lands once and obtain the opponent's life before and after it.
- Replay identical SVC inputs with the adapter and confirm the expected life delta and subsequent playable frames. A blocked attack or a whiff must leave health unchanged. Repeat the modified and stock runs to check reproducibility, and inspect a private capture to confirm the SVC round renders.
- Observe damage through game state and validate the native combat write. Directly setting health, an offline format conversion and the KOF 2003 runtime's SVC interpreter run each provide different evidence from this test.

## Out of scope

An independent roster slot, graphics or audio import, a complete moveset, the native SVC runtime and the Versus implementation.

## Resolution / Resolução

The MAME probe and its controls are recorded in the [comparison ticket](../../wayfinder/versus-fusion/tickets/04-compare-import-effort.md#resolution). / _A prova em MAME e seus controles foram registrados no [ticket de comparação](../../wayfinder/versus-fusion/tickets/04-compare-import-effort.md#resolution)._

## Português (Brasil)

### Problema e solução

A decisão sobre a primeira prova de Versus precisa de uma conversão executada sob as regras do SVC. Usar o MAME e os dumps do dono para converter o dano de um único normal no chão de um Personagem Compartilhado, de preferência Kyo se os replays chegarem ao mesmo golpe nos dois jogos. Medir a fração da barra de vida retirada no KOF 2003, convertê-la para as unidades do SVC e passá-la ao motor do SVC antes de aplicar o dano. Escolher um golpe de um só acerto cujo dano convertido difira do original do SVC. Contato, defesa e aplicação de dano ficam a cargo do SVC.

### Histórias de usuário

1. Como dono, quero um controle com o SVC original ao lado do teste convertido para identificar o que mudou.
2. Como dono, quero saber se o SVC resolve um golpe em uma luta 1x1 usando um valor vindo do Jogo Doador.
3. Como dono, quero saber o que é reaproveitável e o que depende do lutador para dimensionar a primeira prova de Versus.
4. Como implementador, quero evidências separadas da execução em MAME e do runtime nativo para poder reproduzir cada investigação.

### Implementação e testes

- Reusar o replay de MVS, a seleção, o golpe e os recursos originais da própria versão do SVC e um adversário intacto. Usar um adaptador privado, restrito à ação, para alterar um parâmetro antes da escrita de vida. Guardar scripts com dados dos jogos, traces, capturas e eventuais patches em `private/`.
- Registrar as entradas, identidades, vida cheia e dano de um acerto no KOF 2003 e no SVC original. Repetir as mesmas entradas no SVC com o adaptador e confirmar o dano esperado e a continuação da luta. Uma defesa ou um golpe no vazio deve preservar a vida. Repetir as execuções e conferir uma captura privada da renderização.
- Verificar a escrita de combate do próprio SVC. Registrar separadamente o trabalho para achar o ponto de integração no jogo, medir e configurar o golpe e repetir os controles. Comparar por subsistema com a importação no outro sentido e identificar o que for estimativa.

### Fora do escopo

Slot próprio, importação de arte ou áudio, repertório completo, runtime nativo do SVC e implementação do Versus.
