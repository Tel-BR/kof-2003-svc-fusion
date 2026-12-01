---
title: "Keep Route F voices and effects independent"
triage: ready-for-agent
status: open
touches: [program-rom]
---

# 02 Keep Route F voices and effects independent

[Parent specification](../spec.md)

## What to build

Play concurrent synthetic voices and effects through Route F in a full native replay. P1 and P2 can talk and play their own effects independently, including when both sides trigger the same sample. The player's pause, frame advance, fast-forward and audio reset govern Route F in lockstep with the YM2610.

_PT-BR: Tocar vozes e efeitos sintéticos simultâneos pela Rota F em um replay completo no player nativo. P1 e P2 podem falar e tocar os próprios efeitos de forma independente, inclusive quando os dois lados disparam a mesma amostra. Pausa, avanço por quadro, avanço rápido e reset de áudio controlam a Rota F em sincronia com o YM2610._

## Blocked by

- [01 Play one Route F sample in the native player](01-play-one-route-f-sample.md)

## Acceptance criteria

- [ ] Controlled replay triggers show one active voice for each of P1, P2 and global. A new voice immediately replaces the previous voice of that owner and restarts decoding at the beginning. The direct C cut operation silences only the specified owner's voice. Both operations leave every other owner's voice and concurrent SFX playing.
- [ ] The replay plays at least four simultaneous SFX on each fighter side and at least eight in total. When one side fills its own slots, the next trigger replaces that side's oldest active SFX. The other side's effects and all active voices keep playing. A mirror-style trigger proves that the same sample ID maintains independent playback on P1 and P2.
- [ ] The full player replay uses the event trace and mixed WAV to verify play, cut and end timing, sample-accurate lockstep with YM2610 on pause, resume, frame advance and fast-forward, and immediate clearing of active voices and SFX on audio reset. Stress overlap verifies saturation without wraparound. Shared stock sounds stay on the YM2610 path.
- [ ] Use synthetic playback requests and leave real combat-stage voices, effects and hurt/KO event integration to their respective Import Stages. Record T/E/R/I in the closing resolution and the stage-counts ledger.

_PT-BR_

- [ ] Disparos controlados no replay mostram uma voz ativa para cada dono, P1, P2 e global. Uma nova voz substitui de imediato a anterior do mesmo dono e inicia a decodificação do começo. A operação de corte direta em C silencia só a voz do dono indicado. As duas operações preservam as vozes dos outros donos e os efeitos simultâneos.
- [ ] O replay toca pelo menos quatro efeitos simultâneos de cada lado e pelo menos oito no total. Quando os canais de um lado estão ocupados, o próximo disparo substitui o efeito ativo mais antigo daquele lado. Os efeitos do outro lado e todas as vozes ativas continuam tocando. Um disparo em espelho comprova que o mesmo ID toca de forma independente em P1 e P2.
- [ ] O replay completo usa o rastro de eventos e o WAV mixado para verificar os instantes de disparo, corte e fim, a sincronia amostra a amostra com o YM2610 em pausa, retomada, avanço por quadro e avanço rápido, e o corte imediato de vozes e efeitos ativos no reset de áudio. A sobreposição em volume alto comprova saturação sem estouro numérico. Os sons originais compartilhados seguem pelo YM2610.
- [ ] Usar pedidos de reprodução sintéticos e deixar a integração das vozes, dos efeitos de combate e dos eventos de golpe recebido/nocaute para suas respectivas Etapas de Importação. Registrar T/E/R/I na resolução de fechamento e no registro de contagens da etapa.
