---
title: "Keep Route F voices and effects independent"
triage: ready-for-agent
status: closed
touches: [program-rom, import-tools]
---

# 02 Keep Route F voices and effects independent

[Parent specification](../spec.md)

## What to build

Play concurrent synthetic voices and effects through Route F in a full native replay. P1 and P2 can talk and play their own effects independently, including when both sides trigger the same sample. The player's pause, frame advance, fast-forward and audio reset govern Route F in lockstep with the YM2610.

_PT-BR: Tocar vozes e efeitos sintéticos simultâneos pela Rota F em um replay completo no player nativo. P1 e P2 podem falar e tocar os próprios efeitos de forma independente, inclusive quando os dois lados disparam a mesma amostra. Pausa, avanço por quadro, avanço rápido e reset de áudio controlam a Rota F em sincronia com o YM2610._

## Blocked by

- [01 Play one Route F sample in the native player](01-play-one-route-f-sample.md)

## Acceptance criteria

- [x] Controlled replay triggers show one active voice for each of P1, P2 and global. A new voice immediately replaces the previous voice of that owner and restarts decoding at the beginning. The direct C cut operation silences only the specified owner's voice. Both operations leave every other owner's voice and concurrent SFX playing.
- [x] The replay plays at least four simultaneous SFX on each fighter side and at least eight in total. When one side fills its own slots, the next trigger replaces that side's oldest active SFX. The other side's effects and all active voices keep playing. A mirror-style trigger proves that the same sample ID maintains independent playback on P1 and P2.
- [x] The full player replay uses the event trace and mixed WAV to verify play, cut and end timing, sample-accurate lockstep with YM2610 on pause, resume, frame advance and fast-forward, and immediate clearing of active voices and SFX on audio reset. Stress overlap verifies saturation without wraparound. Shared stock sounds stay on the YM2610 path.
- [x] Use synthetic playback requests and leave real combat-stage voices, effects and hurt/KO event integration to their respective Import Stages. Record T/E/R/I in the closing resolution and the stage-counts ledger.

_PT-BR_

- [x] Disparos controlados no replay mostram uma voz ativa para cada dono, P1, P2 e global. Uma nova voz substitui de imediato a anterior do mesmo dono e inicia a decodificação do começo. A operação de corte direta em C silencia só a voz do dono indicado. As duas operações preservam as vozes dos outros donos e os efeitos simultâneos.
- [x] O replay toca pelo menos quatro efeitos simultâneos de cada lado e pelo menos oito no total. Quando os canais de um lado estão ocupados, o próximo disparo substitui o efeito ativo mais antigo daquele lado. Os efeitos do outro lado e todas as vozes ativas continuam tocando. Um disparo em espelho comprova que o mesmo ID toca de forma independente em P1 e P2.
- [x] O replay completo usa o rastro de eventos e o WAV mixado para verificar os instantes de disparo, corte e fim, a sincronia amostra a amostra com o YM2610 em pausa, retomada, avanço por quadro e avanço rápido, e o corte imediato de vozes e efeitos ativos no reset de áudio. A sobreposição em volume alto comprova saturação sem estouro numérico. Os sons originais compartilhados seguem pelo YM2610.
- [x] Usar pedidos de reprodução sintéticos e deixar a integração das vozes, dos efeitos de combate e dos eventos de golpe recebido/nocaute para suas respectivas Etapas de Importação. Registrar T/E/R/I na resolução de fechamento e no registro de contagens da etapa.

## Resolution

Route F now keeps one voice channel and four effect channels for each of P1, P2
and global. A sample's pack category picks the channel. A new voice replaces only
its owner's voice and restarts at the first nibble. The direct C operation
`kof_route_f_cut_voice(owner)` silences only that owner's voice. When an owner's
four effect slots are busy, the next effect replaces that owner's oldest effect.
All channels sum into one 64-bit value per output sample and are clamped once per
channel, so a crowd never wraps. An audio reset clears every channel at once.
Each replaced, stolen, cut or reset sound logs `cut` before the new `play`.

The proof stays at the full native replay seam. Each scenario is replayed with
the pack and compared with a pack-less control: the Z80 port writes and YM2610
register traces must match, the trace must list the exact play, cut and end
frames, and the mixed WAV minus the control WAV must equal the sum of solo
renders placed at whole-sample offsets. It covers three voices at once, replace
and cut with effects playing, twelve effects at once with the same ID on P1, P2
and global, a full pool stealing the oldest effect of one side only, an audio
reset, and twelve loud effects clipping at the upper limit with equal-to-clamp
output. The replay script gained `cut voice OWNER`, `reset audio all` and
test-only `pace` lines (`pause`, `resume`, `step`, `ff N`).

The native player has no pause, resume, frame-advance or fast-forward of its own
(only Esc and F11), so by the owner's decision the `pace` lines stand in for them
inside the replay loop. They show that Route F stays in step with the chip when
the loop stops, steps or runs several frames per pass. They do not prove anything
about player controls, which do not exist. The negative clipping limit is covered
by ticket 01's test, since this ticket's loud ramps are positive. Three tests
passed on their first run (cut keeping effects, the `pace` lockstep and the loud
crowd), because the behaviour followed from earlier slices or from the design.
Ear approval belongs to the migration sequence.

To reproduce, build the native player with `KOF2003_ROUTE_F_REPLAY=ON` and
`KOF2003_YM_TRACE=ON`, set `KOF_ROUTE_F_CANDIDATE` to a private directory with
`build/` and `stock/roms/`, and run
`python -m pytest tools/kof2003/match/tests/test_route_f_runtime.py` with
Python 3.10 or newer (about 3.5 minutes).

**T / E / R / I: 12 / ≥3 / 0 / 1.** Twelve full native replay cases. The edit
lower bound is one test-helper fix, one relaxed assertion and the review cleanups
in the channel code. The inferred fact is when `cut` is logged (replacement,
stealing, voice cut and reset), which the spec lists as an event but does not
define.

### Resolução em português

A Rota F agora mantém um canal de voz e quatro canais de efeito para cada dono:
P1, P2 e global. A categoria da amostra no pacote escolhe o canal. Uma nova voz
substitui só a voz do seu dono e recomeça no primeiro nibble. A operação direta em
C `kof_route_f_cut_voice(owner)` silencia só a voz daquele dono. Quando os quatro
canais de efeito de um dono estão ocupados, o próximo efeito substitui o efeito
mais antigo desse dono. Todos os canais somam num único valor de 64 bits por
amostra de saída e são limitados uma vez por canal, então uma multidão de sons
nunca estoura. O reset de áudio limpa todos os canais de uma vez. Cada som
substituído, roubado, cortado ou limpo pelo reset registra `cut` antes do novo
`play`.

A prova continua na costura do replay nativo completo. Cada cenário roda com o
pacote e é comparado com um controle sem pacote: as escritas na porta do Z80 e os
rastros de registradores do YM2610 precisam ser iguais, o rastro precisa listar os
quadros exatos de início, corte e fim, e o WAV mixado menos o WAV de controle
precisa ser igual à soma de renderizações isoladas colocadas em deslocamentos de
amostras inteiras. Os cenários cobrem três vozes ao mesmo tempo, troca e corte com
efeitos tocando, doze efeitos ao mesmo tempo com o mesmo ID em P1, P2 e global,
um conjunto cheio roubando o efeito mais antigo de um lado só, um reset de áudio e
doze efeitos altos saturando no limite superior com saída igual ao valor limitado.
O roteiro do replay ganhou as linhas `cut voice DONO`, `reset audio all` e as
linhas `pace` só de teste (`pause`, `resume`, `step`, `ff N`).

O player nativo não tem pausa, retomada, avanço por quadro nem avanço rápido
próprios (só Esc e F11). Por decisão do dono, as linhas `pace` os substituem dentro
do laço do replay. Elas mostram que a Rota F acompanha o chip quando o laço para,
avança passo a passo ou roda vários quadros por volta. Não provam nada sobre
controles do player, que não existem. O limite negativo de saturação fica coberto
pelo teste do ticket 01, já que as rampas altas deste ticket são positivas. Três
testes passaram na primeira execução (corte preservando efeitos, sincronia com
`pace` e a multidão de sons altos), porque o comportamento decorria de fatias
anteriores ou do desenho. O aceite de ouvido faz parte da sequência de migração.

Para repetir, compile o player nativo com `KOF2003_ROUTE_F_REPLAY=ON` e
`KOF2003_YM_TRACE=ON`, defina `KOF_ROUTE_F_CANDIDATE` para uma pasta privada com
`build/` e `stock/roms/` e rode
`python -m pytest tools/kof2003/match/tests/test_route_f_runtime.py` com Python
3.10 ou superior (cerca de 3,5 minutos).

**T / E / R / I: 12 / ≥3 / 0 / 1.** Doze casos de replay nativo completo. O mínimo
de edições inclui um conserto do auxiliar de teste, uma asserção relaxada e as
limpezas da revisão no código dos canais. O fato inferido é quando o `cut` é
registrado (substituição, roubo, corte de voz e reset), que a spec lista como
evento mas não define.
