---
id: 33
title: "Confirm in MAME the roles of Guile's inferred voices"
label: wayfinder:task
mode: HITL
status: closed
assignee: tel
blocked_by: [31]
research:
---

## Question

[30](30-guile-svc-remaining-sounds.md) inferred the roles of Guile's remaining voices by static reading: hurt tiers, launch hurt, taunt, third attack tier, throw, knockout, which move records are specials and which are supers, and whether the eight voices with no static trigger ever play. None was confirmed in a MAME run. Run SVC Chaos in MAME on the owner's machine with Guile and record, for each candidate sample, the situation in which it plays (or that it never plays), as sample range and situation only. The answer feeds the per-fighter register of [31](31-guile-remaining-voices-choice.md), part 3, and blocks only the mapping of the hooks.

_PT-BR: o [30](30-guile-svc-remaining-sounds.md) inferiu por leitura estática os papéis das vozes restantes do Guile: níveis de dor, dor de lançamento, provocação, terceiro nível de ataque, arremesso, nocaute, quais registros de golpe são especiais e quais são supers, e se as oito vozes sem gatilho estático chegam a tocar. Nenhum foi confirmado numa execução do MAME. Rodar o SVC Chaos no MAME na máquina do dono com o Guile e anotar, para cada amostra candidata, a situação em que ela toca (ou que nunca toca), só como faixa da amostra e situação. A resposta alimenta o registro por lutador da parte 3 do [31](31-guile-remaining-voices-choice.md) e bloqueia só o mapeamento dos ganchos._

## Notes

- Task type: the work is a manual run, so the agent hands the owner a precise checklist when this ticket is taken.
- Hard rule of `AGENTS.md`: no game data in the notes; sample ranges and situations only.

## Resolution

Owner's manual MAME run of 2026-11-19, from the hook log under `private/work/mame-runs/voice-roles-20261119-145124/` (46 of 46 situations, about 65,700 frames; the earlier attempt `voice-roles-20261119-115727` stopped at the selection screen and is not used). The hook logged every request to Guile's block of the sound table and every chip start of his V ranges. The owner pressed the markers by hand, lost rounds on purpose to move on, and filled the gauge with ordinary special moves (never other supers), so each sound is read by its frame and the life bars around it, not by the marker alone. Move names below are the owner's names for the situations, not SNK's. Counts are chip starts across the whole run; sizes are the whole sample.

Confirmed by the log:

| Slot | V range | Bytes | Role | Evidence |
|---|---|---|---|---|
| +0 | `0x722900`–`0x722FFF` | 1,792 | attack voice, A and B | 59 starts |
| +1 | `0x724A00`–`0x7251FF` | 2,048 | Guard Cancel attack voice | 1 start |
| +2 | `0x635B00`–`0x636BFF` | 4,352 | strong attack voice (C and D, crouching, and the start of several specials and supers) | 147 starts |
| +3 | `0x633700`–`0x6347FF` | 4,352 | throw voice | 6 starts (3 ground, 3 air) |
| +5 | `0x725200`–`0x725BFF` | 2,560 | throw voice, second one | 1 start |
| +7 | `0x723000`–`0x7236FF` | 1,792 | light hurt | 6 starts; life lost 3 to 7 |
| +6 | `0x723700`–`0x7241FF` | 2,816 | medium hurt | 8 starts; life lost 5 to 23 |
| +8 | `0x5AD900`–`0x5AF1FF` | 6,400 | heavy or general hurt | 21 starts of 61 requests; life lost 0 to 31 |
| +9 | `0x334400`–`0x337AFF` | 14,080 | knockout voice | 5 starts, each in the frames of one of Guile's 7 knockouts |
| +10 | `0x52C900`–`0x52E5FF` | 7,424 | round-start voice | 7 starts, always at the start of a round |
| +12 | `0x5A3B00`–`0x5A55FF` | 6,912 | round-win voice | 3 starts, each 140 to 200 frames after the opponent's knockout (3 of 9 round wins) |
| +14 | `0x52AD00`–`0x52C8FF` | 7,168 | taunt | 5 starts of 9 requests |
| +15 | `0x4AE000`–`0x4B00FF` | 8,448 | Sonic Boom voice (with Guile-only effect +48, 14,336) | 57 starts |
| +16 | `0x5A5600`–`0x5A6FFF` | 6,656 | Somersault Kick voice (with shared effect +49) | 23 starts |
| +17 to +20 | see 30 | 3,072 / 2,816 / 3,584 / 6,912 | Somersault Strike voices (super) | 2 / 2 / 2 / 1 starts |
| +21 to +24 | see 30 | 6,656 / 2,816 / 2,560 / 4,864 | Total Wipeout voices (super) | 3 / 2 / 2 / 3 starts |
| +27 | `0x3A9500`–`0x3AC2FF` | 11,776 | Somersault Slash voice (super) | 2 starts |
| +25, +26 | `0x5AA500`–`0x5ABDFF`, `0x5ABE00`–`0x5AD8FF` | 6,400 / 6,912 | Exceed voices (with Guile-only effect +51, 16,896) | 2 / 2 starts; +51 2 starts |

So the move record that [30](30-guile-svc-remaining-sounds.md) left unresolved (`0x04FB1C`) is the Exceed.

Not settled:

- +11 (11,776 bytes): 3 starts, one about 160 frames after an opponent knockout, the other two during a throw and a super. Role unclear (possibly a second round-win line).
- +4 (2,560 bytes): 1 start, at the owner's Spin Back Knuckle marker. Role unclear.
- Never started in the whole run: +28 (2,048), +29 (2,560), +30 (2,048) and +31 (10,240), the inferred launch hurt: 16,896 bytes in all.
- Not observed: launch, knockdown and thrown-by-the-CPU hurt (the owner could not make the CPU deliver them: hurt voices are random), a won match (the run ended on the continue screen) and time over. The owner saw the round-win pose.
- Owner and log disagree on one point: the owner heard silence when Guile fell (item 38), while the log shows +9 requested and started in 5 of his 7 knockouts. No Guile knockout falls inside the item-38 window (the knockout there is the opponent's), so the two do not necessarily clash; +9 is confirmed by the log, not by ear.

Consequences: roles above go into the per-fighter register of [31](31-guile-remaining-voices-choice.md), part 3, with status confirmed; the unsettled and not-observed ones keep status inferred or unknown, and the ticket does not block the attack voices. No decision is taken here about which voices enter the tail.

_PT-BR: execução manual do dono no MAME em 19/11/2026, a partir do log do gancho em `private/work/mame-runs/voice-roles-20261119-145124/` (46 de 46 situações, cerca de 65.700 quadros; a tentativa anterior `voice-roles-20261119-115727` parou na seleção e não é usada). O gancho registrou todo pedido ao bloco do Guile na tabela de sons e todo início de reprodução de faixas V dele. O dono apertou os marcadores à mão, perdeu rounds de propósito para avançar e encheu a barra com especiais comuns (nunca outros supers), então cada som é lido pelo quadro e pelas barras de vida em volta, não só pelo marcador. Os nomes dos golpes são os nomes do dono para as situações, não da SNK. As contagens são inícios no chip em toda a rodada; os tamanhos são da amostra inteira._

_Confirmado pelo log: a tabela acima. O registro de golpe que o [30](30-guile-svc-remaining-sounds.md) deixou sem classe (`0x04FB1C`) é o Exceed._

_Não resolvido: +11 (11.776 bytes), 3 inícios, um uns 160 quadros depois de um nocaute do adversário e os outros dois durante um arremesso e um super, papel incerto (talvez uma segunda fala de vitória do round); +4 (2.560 bytes), 1 início, no marcador do Spin Back Knuckle, papel incerto. Nunca tocaram em toda a rodada: +28 (2.048), +29 (2.560), +30 (2.048) e +31 (10.240), a dor de lançamento inferida: 16.896 bytes. Não observados: dor de lançamento, de derrubada e de arremesso do CPU (o dono não conseguiu fazer o CPU aplicá-los: a voz de dor é aleatória), luta vencida (a rodada terminou na tela de continue) e tempo esgotado. O dono viu a pose de vitória do round. Dono e log divergem em um ponto: o dono ouviu silêncio quando o Guile caiu (item 38), enquanto o log mostra +9 pedido e iniciado em 5 dos 7 nocautes dele. Nenhum nocaute do Guile cai dentro da janela do item 38 (o nocaute ali é o do adversário), então os dois não necessariamente se contradizem; o +9 está confirmado pelo log, não de ouvido._

_Consequências: os papéis acima entram no registro por lutador do [31](31-guile-remaining-voices-choice.md), parte 3, com estado confirmado; os não resolvidos e não observados ficam como inferido ou desconhecido, e o ticket não bloqueia as vozes de ataque. Nenhuma decisão sobre quais vozes entram na faixa é tomada aqui._

## Recapture, 2026-11-21 (helper-driven session)

The owner recorded `private/work/svc-guile/session-001826` with the recording helper of
[28](28-guile-svc-reader-inventory.md): Guile as P1 against Ryu played by the owner or held by the helper, 20 steps
marked in the session's `bot.tsv`, about 56,000 frames. It was replayed with `mame_run.py --helper` and
`svc_voice_roles.lua`, and the log relabelled by step (`private/work/svc-readers/cap-voices/report.txt`).

Settled by this run:

| Slot | V range | Role | Evidence |
|---|---|---|---|
| +4 | `0x71F300`–`0x71FCFF` | ground throw voice | 2 starts: the first two of four ground throws (the step asked forward, then back); +3 played in the other two and in the 3 air throws, so the two ground throws use +4 and +3 by direction (which is which follows the order the step asked, an inference) |
| +11 | `0x3A6700`–`0x3A94FF` | (time-over voice: withdrawn; round-win voice, see recapture 3) | 1 start, in the time-over step, none anywhere else in this run |
| +12 | `0x5A3B00`–`0x5A55FF` | round-win voice | 2 starts in the round-win step |
| +6, +8 | see above | thrown by the opponent | +6 ×2 and +8 ×2 in the thrown step |
| +6, +7, +8 | see above | launch, knockdown and air-hit hurt | launched: +8 (1 start of 4 requests) and +6; knockdown: +6 ×6; hit in the air: +7 ×21 |

So the launch and knockdown hurts are the ordinary hurt voices, and **+28 to +31 never started** in this run either,
through being thrown, launched, knocked down, hit in the air and knocked out: with the first run, they do not play in
an ordinary fight. +5 (`0x725200`–`0x725BFF`) did not start in this run (1 start in the first one).

Still open: the role of +5; whether +28 to +31 play anywhere at all; the voice of the won-match screen (the last step's
sounds are hurts and a knockout, so it did not isolate that screen).
The owner explained the end of the run: when time runs out with both health bars equal, the round is a draw and both
fighters lose, which goes straight to the continue screen; the run ended that way, so it has no won-match screen. The
capture list now avoids a draw in both time-over steps.

_PT-BR: o dono gravou `private/work/svc-guile/session-001826` com o ajudante de gravação do
[28](28-guile-svc-reader-inventory.md): Guile no P1 contra o Ryu jogado pelo dono ou segurado pelo ajudante, 20 passos
marcados no `bot.tsv` da sessão, cerca de 56.000 quadros. A sessão foi reproduzida com `mame_run.py --helper` e
`svc_voice_roles.lua`, e o registro reetiquetado por passo (`private/work/svc-readers/cap-voices/report.txt`)._

_Resolvido nesta execução: **+4** (`0x71F300`–`0x71FCFF`) é voz de arremesso no chão (2 inícios, nos dois primeiros de
quatro arremessos; o passo pedia para frente e depois para trás; o +3 tocou nos outros dois e nos 3 aéreos, então os dois
arremessos no chão usam +4 e +3 conforme a direção, e qual é qual segue a ordem pedida, uma inferência); **+11**
(`0x3A6700`–`0x3A94FF`) é a voz de tempo esgotado (1 início, no passo do tempo, nenhum em outro lugar); **+12** é a voz
de vitória de round (2 inícios no passo); arremessado pelo adversário toca +6 ×2 e +8 ×2; lançado toca +8 (1 início em 4
pedidos) e +6, derrubado +6 ×6, atingido no ar +7 ×21. Então os gritos de lançado e derrubado são os comuns, e **+28 a
+31 não tocaram** nesta execução também, passando por arremessado, lançado, derrubado, atingido no ar e nocauteado: junto
com a primeira execução, eles não tocam numa luta comum. O +5 (`0x725200`–`0x725BFF`) não tocou nesta execução (1 início
na primeira)._

_Ainda em aberto: o papel do +5; se +28 a +31 tocam em algum lugar; a voz da tela de luta vencida (os sons do último passo
são gritos e um nocaute, então ele não isolou essa tela)._
_O dono explicou o fim da execução: quando o tempo acaba com as duas barras de vida iguais, o round empata e os dois
lutadores perdem, o que leva direto à tela de continue; a execução terminou assim, então não tem tela de luta vencida. O
roteiro agora evita empate nos dois passos de tempo._

## Recapture 2, 2026-11-21 (`session-010457`, Guile against Terry)

Same method (`private/work/svc-readers/cap-voices2/report.txt`). **Correction:** +11 is **not** a time-over voice. It
started twice in this run, once in the Exceed step (Guile at half health, the opponent almost full) and once in the last
step after a won round (opponent at 22 of 224), so with the first runs it plays in several situations and its role stays
open. New: Guile's **time-over loss** (TIME OVER at Terry's lead, then Terry's win line) requests **no Guile voice**;
the stun step logged only ordinary hurt voices (+6 ×23), so no dizzy voice of Guile's own showed up (whether he was
dizzy was not checked on screen); the guard-break step logged one +6. +3/+4 again split the ground throws (1 each),
+28 to +31 and +5 again never started. The won-match screen is still not captured (steps 19 and 20 of the list went
wrong in this run).

_PT-BR: mesmo método (`private/work/svc-readers/cap-voices2/report.txt`). **Correção:** o +11 **não** é voz de tempo
esgotado. Ele tocou duas vezes nesta execução, uma no passo do Exceed (Guile com metade da vida, o adversário quase cheio)
e outra no último passo depois de um round vencido (adversário com 22 de 224), então, junto com as execuções anteriores,
toca em várias situações e o papel segue em aberto. Novo: a **derrota do Guile no tempo** (TIME OVER com o Terry na
frente, depois a frase de vitória do Terry) **não pede voz do Guile**; o passo de stun registrou só gritos comuns (+6 ×23),
então nenhuma voz própria de tonto apareceu (se ele ficou tonto não foi conferido na tela); o passo de quebra de defesa
registrou um +6. +3/+4 de novo dividiram os arremessos no chão (1 cada), e +28 a +31 e +5 de novo não tocaram. A tela de
luta vencida ainda não foi capturada (os passos 19 e 20 do roteiro deram errado nesta execução)._

**Victory poses.** The owner is not sure Guile has a single win pose. For that, the helper got a switch `G` that caps
P2's health at 8 (it only lowers it, so knockouts run normally), and a short list `match/svc-guile-wins.tsv` (shortcut
`Gravar-SVC-Vitorias.cmd`): rounds won with no button held and with A, B, C, D or start held, rounds won with a super,
and a won match left to run its victory screen.

_**Poses de vitória.** O dono não tem certeza de que o Guile tem uma só pose de vitória. Para isso o ajudante ganhou a
chave `G`, que limita a vida do P2 a 8 (só abaixa, então os nocautes correm normalmente), e um roteiro curto
`match/svc-guile-wins.tsv` (atalho `Gravar-SVC-Vitorias.cmd`): rounds vencidos sem botão segurado e segurando A, B, C, D
ou start, rounds vencidos com um super e uma luta vencida deixada rodar até a tela de vitória._

## Recapture 3, 2026-11-21 (`session-012915`, victory poses)

Recorded with `svc-guile-wins.tsv` and P2 capped at 8 health (`private/work/svc-readers/cap-wins/report.txt`, captures
under `private/work/mame-runs/cap-wins-shots2-*`). Every one of the 7 round wins played exactly one of two voices, and
each voice goes with one of Guile's two celebrations, which matches the two the owner saw:

| Slot | V range | Role | Evidence |
|---|---|---|---|
| +12 | `0x5A3B00`–`0x5A55FF` | round-win voice, pointing pose | 3 of 7 round wins; the capture at each shows Guile pointing |
| +11 | `0x3A6700`–`0x3A94FF` | round-win voice, flexing pose | 4 of 7 round wins; the capture at each shows Guile flexing; this also explains its starts after won rounds in the earlier runs (the time-over win of the first recapture included) |

The button held at the knockout did not pick the pose in this sample (B, no button and a super gave the pointing pose;
A, C, D and start the flexing one; one round each), so the choice may be random; that needs more rounds to say.

From the owner, 2026-11-21: the stun sound is the game's generic one, not Guile's (other fighters may add a voice of
their own, but the generic sound always comes with it), and KOF 2003 should work the same way. Guard break exists in
SVC; the owner broke Guile's guard twice in `session-010457` (the first time Terry's two-hit punch broke it and hit at
once); the log shows only an ordinary hurt voice there, so Guile has no guard-break voice of his own.

Still open: the role of +5; +28 to +31 (never started in four runs); the won-match screen's voice, if any (the last step
of this run had two knockouts of Guile, not a clean match win).

_PT-BR: gravado com `svc-guile-wins.tsv` e o P2 limitado a 8 de vida (`private/work/svc-readers/cap-wins/report.txt`,
capturas em `private/work/mame-runs/cap-wins-shots2-*`). Cada uma das 7 vitórias de round tocou exatamente uma de duas
vozes, e cada voz acompanha uma das duas comemorações do Guile, as mesmas duas que o dono viu: **+12** (`0x5A3B00`–
`0x5A55FF`) é a voz de vitória de round com a pose apontando (3 de 7; a captura de cada uma mostra o Guile apontando) e
**+11** (`0x3A6700`–`0x3A94FF`) é a voz de vitória de round com a pose flexionando o braço (4 de 7; a captura de cada uma
mostra o Guile flexionando), o que explica também os inícios dele depois de rounds vencidos nas execuções anteriores
(incluindo a vitória no tempo da primeira recaptura). O botão segurado no nocaute não escolheu a pose nesta amostra (B,
nenhum botão e um super deram a pose apontando; A, C, D e start a de flexionar; um round cada), então a escolha pode ser
sorteada; isso pede mais rounds para afirmar._

_Do dono, em 21/11/2026: o som do stun é o genérico do jogo, não do Guile (outros lutadores podem acrescentar uma voz
própria, mas o som genérico sempre vem junto), e o KOF 2003 deve funcionar do mesmo jeito. A quebra de defesa existe no
SVC; o dono quebrou a defesa do Guile duas vezes na `session-010457` (na primeira, o soco de dois golpes do Terry quebrou
e acertou de uma vez); o registro mostra ali só um grito comum, então o Guile não tem voz própria de quebra de defesa._

_Ainda em aberto: o papel do +5; +28 a +31 (nunca tocaram em quatro execuções); a voz da tela de luta vencida, se houver
(o último passo desta execução teve dois nocautes do Guile, não uma vitória limpa)._

## By ear, 2026-11-21 (the voices no run started)

The five slots no run settled were decoded from MAME's decrypted ADPCM-A region to WAV
(`private/work/svc-readers/voices-unknown/`, with +11 and +12 as references) and the owner listened to them. Status:
identified by ear, not by a trigger.

| Slot | V range | Bytes | Owner's reading |
|---|---|---|---|
| +5 | `0x725200`–`0x725BFF` | 2,560 | a grab or Guard Cancel sound |
| +28 | `0x725C00`–`0x7263FF` | 2,048 | a guard-break sound, or an alternative light hurt |
| +29 | `0x726400`–`0x726DFF` | 2,560 | a hurt, stronger than +28 |
| +30 | `0x724200`–`0x7249FF` | 2,048 | sounds like an advancing-guard voice; the owner's best candidate for Guile's dodge (evasion) voice in KOF 2003 |
| +31 | `0x41C900`–`0x41F0FF` | 10,240 | the voice Guile makes when knocked out |

+31 conflicts with the runs, where every knockout of Guile started +9: it may be a second knockout line used only in some
cases (none of the runs reached it), which stays open. The owner's two hypotheses, from other SNK games: a scream of
heavy pain for a very strong hit, close to the knockout voice, or the knockout by a super, if the game tells it apart. The choice of +30 for the dodge belongs to the per-fighter register
of [31](31-guile-remaining-voices-choice.md); it is recorded here as the owner's candidate, not decided.

_PT-BR: os cinco slots que nenhuma execução resolveu foram decodificados da região ADPCM-A já decifrada do MAME para WAV
(`private/work/svc-readers/voices-unknown/`, com +11 e +12 de referência) e o dono os ouviu. Situação: identificados de
ouvido, não por gatilho. **+5** (`0x725200`–`0x725BFF`, 2.560 bytes): som de agarrão ou de Guard Cancel. **+28**
(`0x725C00`–`0x7263FF`, 2.048): som de quebra de defesa, ou um grito alternativo de quando é acertado. **+29**
(`0x726400`–`0x726DFF`, 2.560): grito de acertado, mais forte que o +28. **+30** (`0x724200`–`0x7249FF`, 2.048): parece
voz de advancing guard; para o dono é o melhor candidato para a voz de esquiva do Guile no KOF 2003. **+31**
(`0x41C900`–`0x41F0FF`, 10.240): a voz do Guile quando sofre KO. O +31 conflita com as execuções, em que todo nocaute do
Guile tocou +9: pode ser uma segunda fala de nocaute usada só em alguns casos (nenhuma execução chegou a ele), o que segue
em aberto. As duas hipóteses do dono, de outros jogos da SNK: um grito de muita dor para um golpe muito forte, próximo ao de
nocaute, ou o nocaute por super, se o jogo diferenciar. A escolha do +30 para a esquiva pertence ao registro por lutador do [31](31-guile-remaining-voices-choice.md);
fica anotada aqui como candidato do dono, não como decisão._

