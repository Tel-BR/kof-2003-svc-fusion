---
id: "15"
title: "Define the Native Audio Route (Route F) and trio intro migration, ready for /to-spec"
label: wayfinder:grilling
mode: HITL
status: open
assignee: ""
blocked_by: ["09"]
---

# 15 Define the Native Audio Route (Route F) and trio intro migration, ready for /to-spec

## Question

[ADR 0008](../../../adr/0008-native-audio-route-for-imported-fighters.md) and [ticket 09](09-trio-sound-route.md) adopted **Route F (Native Audio Route in C)** right now, before the [Idle Stance stage](14-idle-stance-stage.md), and decided to migrate the trio's three approved round-intro voices off Route B so KOF 2003's V ROM and M1 return to 100% stock. What concrete contract should `/to-spec` specify for Route F?

- **Trigger and dispatch seam:** How does 68000 / step-script sound playback (`0xFC` / `$00737A` and future combat sound requests) signal a Route F sample ID to the native C player without interfering with KOF 2003's stock YM2610/Z80 queue?
- **Sample storage and privacy:** How are donor samples read or packaged from the owner's local SVC V ROM dump under `private/` (on-the-fly ADPCM-A decode vs. private pre-decoded pack at prepare time), and how is each fighter's sound manifest declared without putting game data in git?
- **Mixing, channels and cut-off rules:** How does Route F mix with the YM2610 output (relative volume, stereo pan, pause/mute/reset behaviour), how many simultaneous channels per fighter or globally, and when does a new voice or hurt reaction cut off an earlier voice?
- **Trio intro migration:** How do Guile (+10), Dhalsim (+8 restored as one unsplit 71-page sample) and Chun-Li (+9) migrate from `intro_voice.py` / Route B to Route F in the cumulative Rehearsal candidate (`cand-intro` → next candidate), restoring stock `271-v1c.v1`, `271-v2c.v2` and `271-m1.m1` hashes?
- **Verification and owner proof:** What deterministic tests, native audio trace / WAV render checks, and in-game Rehearsal checks prove Route F works without regressions before moving on to Idle Stance?

Once these decisions are recorded and this ticket is closed, run `/to-spec` on it.

_PT-BR:_

## Pergunta

A [ADR 0008](../../../adr/0008-native-audio-route-for-imported-fighters.md) e o [ticket 09](09-trio-sound-route.md) adotaram a **Rota F (Caminho de Áudio Nativo em C)** agora mesmo, antes da [etapa de Postura Parada](14-idle-stance-stage.md), e decidiram migrar as três vozes de intro aprovadas do trio para fora da Rota B, devolvendo a V ROM e a M1 do KOF 2003 ao estado 100% original. Qual contrato concreto o `/to-spec` deve especificar para a Rota F?

- **Gatilho e costura de despacho:** Como os disparos de som do 68000 / scripts de animação (`0xFC` / `$00737A` e futuros pedidos de som de combate) sinalizam um ID de amostra da Rota F para o player nativo em C sem interferir na fila original do YM2610/Z80 do KOF 2003?
- **Armazenamento e privacidade:** Como as amostras do doador são lidas ou empacotadas a partir do dump local da V ROM do SVC em `private/` (decodificação ADPCM-A em tempo real vs. pacote privado pré-decodificado na preparação), e como o manifesto de sons de cada lutador é declarado sem colocar dados dos jogos no git?
- **Regras de mixagem, canais e corte:** Como a Rota F mixa com a saída do YM2610 (volume relativo, estéreo/pan, pausa/mudo/reset), quantos canais simultâneos por lutador ou globais, e quando uma nova voz ou reação de dor corta uma voz anterior?
- **Migração das intros do trio:** Como Guile (+10), Dhalsim (+8 restaurada como amostra única de 71 páginas sem divisão) e Chun-Li (+9) migram do `intro_voice.py` / Rota B para a Rota F no candidato cumulativo do Ensaio, restaurando os hashes originais de `271-v1c.v1`, `271-v2c.v2` e `271-m1.m1`?
- **Verificação e prova do dono:** Quais testes determinísticos, conferências de rastro de áudio / render WAV e testes jogando no Ensaio comprovam a Rota F sem regressões antes de avançar para a Postura Parada?

Depois de registrar essas decisões e fechar este ticket, rode `/to-spec` sobre ele.
