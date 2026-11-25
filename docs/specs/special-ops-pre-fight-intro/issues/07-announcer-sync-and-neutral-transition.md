---
title: "Announcer synchronization and neutral combat state transition ($0C0 -> $000)"
triage: ready-for-agent
---

# 07 Announcer synchronization and neutral combat state transition ($0C0 -> $000)

[Parent specification](../spec.md)

> [!NOTE]
> **ARCHITECTURE DIRECTIVE: CLEAN STATE MACHINE HANDOFF**
> Player inputs (`+$D0`) must remain locked throughout State `$0C0`. The transition into State `$000` (Standing Idle, `$02580A`) upon the announcer's "READY... GO!" signal must cleanly unlock controls without CPU exceptions, infinite loops, or frame glitches.

## What to build

Implement the state machine synchronization between active leader intro execution in State `$0C0` (`$0409CC`) and the KOF 2003 round announcer sequence ("ROUND 1... READY... GO!", `$02732A`). Ensure joystick movement and button attack inputs (`+$D0`) remain strictly locked during the intro pose. When the announcer signals "GO!", cleanly transition the active fighter into State `$000` (Standing Idle, `$02580A`) and unlock player controls. Verify that standby teammates in State `$0C1` remain dormant off-screen. Implement an automated headless runtime lifecycle smoke test executing the full sequence to State `$000`.

_PT-BR: Implementar a sincronização de máquina de estados entre a execução da intro do líder ativo no Estado `$0C0` (`$0409CC`) e a sequência do locutor de início de round do KOF 2003 ("ROUND 1... READY... GO!", `$02732A`). Assegurar que direcionais e botões de ataque (`+$D0`) permaneçam estritamente bloqueados durante a pose de introdução. Ao término do sinal "GO!" do locutor, transicionar com precisão o lutador ativo para o Estado `$000` (Parado / Idle, `$02580A`) e destravar os controles do jogador. Conferir que os parceiros de reserva no Estado `$0C1` continuem inativos fora da tela. Implementar teste headless automatizado de ciclo de vida de execução cobrindo a transição completa até o Estado `$000`._

## Blocked by

- [04 Guile ($30) authentic round intro animation and safe VROM voice](04-guile-intro-animation-and-voice.md)
- [05 Dhalsim ($31) authentic round intro animation and safe VROM voice](05-dhalsim-intro-animation-and-voice.md)
- [06 Chun-Li ($32) authentic round intro animation and safe VROM voice](06-chunli-intro-animation-and-voice.md)

## Acceptance criteria

- [ ] Player input flags (`+$D0`) are held locked throughout State `$0C0` execution for all three fighters.
- [ ] State `$0C0` monitors announcer subroutine `$02732A` and transitions to State `$000` (Standing Idle, `$02580A`) upon "GO!".
- [ ] Player controls unlock simultaneously with entry into State `$000`, providing immediate responsiveness.
- [ ] Standby partners in State `$0C1` remain dormant off-screen without interfering with round start.
- [ ] Automated headless lifecycle test runs deterministically from State `$0C0` to State `$000` without hang, infinite loop, or CPU exception.

_PT-BR:_

- _[ ] Flags de entrada do jogador (`+$D0`) permanecem bloqueadas durante todo o Estado `$0C0` para os três lutadores._
- _[ ] Estado `$0C0` monitora a sub-rotina do locutor `$02732A` e transiciona para o Estado `$000` (Parado / Idle, `$02580A`) após o "GO!"._
- _[ ] Controles do jogador destravam simultaneamente com a entrada no Estado `$000`, oferecendo resposta imediata aos comandos._
- _[ ] Parceiros de reserva no Estado `$0C1` permanecem inativos fora da tela sem interferir no início do round._
- _[ ] Teste de ciclo de vida em modo headless roda de forma determinística de `$0C0` a `$000` sem travamentos, loops infinitos ou exceções de CPU._
