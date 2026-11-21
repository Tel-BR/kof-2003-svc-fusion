---
title: "Validate the Imported Character moveset in team play"
triage: ready-for-agent
---

# 05 Validate the Imported Character moveset in team play

[Parent specification](../spec.md)

Worked on by Claude on 2026-11-21 on branch `wayfinder/06-slot-strategy`; criterion 2 (Leader Super and cancels) stays open, see Comments. / _Trabalhado pelo Claude em 21/11/2026 na branch `wayfinder/06-slot-strategy`; o critério 2 (Leader Super e cancelamentos) segue aberto, ver Comentários._

## What to build

Play a complete native team match with the agreed moveset, signature super and cancel behavior under KOF 2003 rules.

## Blocked by

[04 Complete the first Imported Character match](04-complete-first-imported-match.md)

## Acceptance criteria

- [x] Exercise the agreed moveset and document intentional differences from the SVC reference. Check collision, damage, priority and juggle where relevant to those moves.
- [ ] Verify the signature super as a Leader Super with the Base Game's eligibility and meter rules. Exercise an allowed cancel and a donor-only sequence that KOF 2003 disallows.
- [x] Complete the recorded match. Verify native behavior against the same build's interpreter where supported, resolve state divergences, and report coverage, fallback and cycle differences separately.

## Português (Brasil)

Jogar uma luta de equipes nativa completa com o repertório acordado, o especial de assinatura e os cancelamentos sob as regras do KOF 2003.

### Bloqueios

[04 Complete the first Imported Character match](04-complete-first-imported-match.md)

### Critérios de aceitação

- [x] Exercitar o repertório acordado e registrar diferenças intencionais em relação à referência do SVC. Conferir colisão, dano, prioridade e juggle onde forem relevantes para esses golpes.
- [ ] Conferir o especial de assinatura como Leader Super, com as condições de uso e de barra do jogo base. Testar um cancelamento permitido e uma sequência exclusiva do doador que o KOF 2003 não permite.
- [x] Completar a luta gravada. Comparar o comportamento nativo com o interpretador do mesmo build quando houver suporte, resolver divergências de estado e registrar à parte cobertura, retornos ao interpretador e diferenças de ciclos.

## Comments

### 2026-11-21 — Moveset on Ash's code, C+D blowback, residual sprites and playbook

**Owner decisions (2026-11-21, interactive questions).** (1) The frozen "Guard Break" of the playtest is the C+D action Guile performed (state `$62`, action `$5E`), and it gets Guile's SVC heavy hit-stun ("atordoamento pesado"). (2) Guile runs on **Ash Crimson's code** (template fighter `$00`) instead of Kyo's: command lists, move scripts, own routines, hit rows and boxes are Ash's, the art is Guile's. (3) Supers and the Leader Super use Ash's commands for now; Guile's SVC charge "delta" and the Sonic Hurricane's `[←]→←→ + A+C` are a later research step.

**Playtest facts (the owner's three `Jogar-Ensaio` sessions of 13:04, 13:32 and 13:36, replayed headless with the per-frame trace; P2 is the CPU, so the replays reproduce the sessions exactly).** The action that "has no animation and freezes the fighter" is state `$62`, action `$5E`: 48 frames of Guile's idle pose after C+D pressed from a guard, twice in the 13:04 session (once crouching, once standing); it was never converted, so it drew pose 0. C+D outside guard and back + C+D are a different thing: the Multi-Shift exit (states `$39`, `$61`, the CHANGE banner), after which Guile waits off-screen, or stuck at the screen edge, until he is shifted back (state `$38`); that belongs to ticket 06. The CPU never broke Guile's own guard in these sessions.

**Orochinagi residual sprite (investigation, owner's item 2).** In the 13:32 session the owner entered `qcf qcf + A+C` with Guile leading, which on the Kyo template is Kyo's Leader Super (state `$A4`, actions `$FF`/`$101`). Its effect objects are children of the fighter: they read the **fighter's own step directory**, where every unconverted action was redirected to pose 0, so each drew Guile's idle frame (flipped, at frame 3,700 of the replay), and with the stubbed own-routine tables of phase 4 nothing ended them — the same mechanism as ticket 19's flames. The native object scan added to the monitor (`KOF_REHEARSAL_OBJECTS=0x30`) confirmed it on the new template too, before conversion: Ash's Ventôse bullets (`BULLET S`, actions `$390`, `$397`, `$399`) drew pose 0, one of them as a second Guile walking across the screen. **Now:** Kyo's commands are gone, Ash's real routines run (clone mode of `map_fighter_handlers`), and every child action of Ash's moves (`$390`–`$3A0`) is converted to Guile's projectile or trail art or the blank frame. **Monitoring note:** any object of `$30` whose frame word shows pose 0 and that never reports `gone` is a residual sprite; run the object scan after each new move (playbook §6).

**What was built.**
- `build_candidate.py`: `TEMPLATE_ID = 0x00` (Ash) drives every per-fighter step, and the own-routine tables are the template's real ones (`--template-id` selects another). `wire_slot_lookups.py` accepts fighter `$00`, whose own entry is the shared default of four 64-entry tables.
- `svc_solo_slice.py`: **template timing** (`timing='template'`), one KOF step per template step with the template's duration, mask, flags, boxes, command and sound, and the SVC pose shown at the same point of the scaled SVC timeline; SVC records chained by bit 13 become extra layers; `cancels=False` drops the template's cancel permissions (ADR 0003); `records=[(None, n)]` draws the blank frame; an own voice plays on step 0 only (with Ash's three-step standing A it had repeated). **Effect palettes:** SVC fills hardware palettes `$18`–`$1B` from numbers `ID × $40 + $1300 + 0..3` (matched in MAME palette RAM during the Sonic Boom, the Somersault Kick and both supers); Guile's colour sets leave slots 8–15 empty, so the Sonic Boom and the trails were black. Those four palettes now fill slots 8–11 of all four blocks, unshifted.
- `guile_moveset.py` (28 actions): Sonic Boom A/C on Ventôse (`$83`→`$A0`, `$84`→`$A1`), Somersault Kick B/D on Nivôse (`$80`→`$A7`/`$A8`, `$81`→`$A9`/`$AA`), Somersault Strike on Pluviôse (`$82`→`$AB`/`$AC`, `qcf qcf` + B/D), Somersault Slash on Thermidor (`$87`→`$B1`, `qcf qcf` + A/C; the punch super was never captured in SVC, so it borrows the other recorded flip sequence), Sonic Hurricane on Sans-Culotte (`$86`→`$B0`, Leader, Ash's command `A, B, C, D`), the C+D blowback `$5E` with the SVC heavy hit-stun, and the children `$390`–`$3A0`. SVC records and durations were measured in MAME from the owner's recorded sessions (`session-010457`, `-001826`, `-150700`).
- `rehearsal_monitor.c`: `KOF_REHEARSAL_OBJECTS=<id>` prints every object of that fighter.
- `guile-moveset-match.txt`: the scripted team match with the moveset.
- Tests: 118 pass (new: template timing, chained layers, blank frame, cancels, effect palettes, voice on step 0, template choice, fighter `$00` default, moveset).
- [Import playbook](../import-playbook.md): architecture, pitfalls and the checklist for the next fighter.

**Exercised natively (candidate `cand-t05g`).** In `guile-moveset-match.txt`: Sonic Boom A (frame 5,451, 38 frames) and C (55 frames) with the blue projectile, Somersault Kick B and D with landing and the trail, Somersault Strike (`qcf qcf` + B, 119 frames) and Slash (`qcf qcf` + A, 80 frames) after building meter with Sonic Booms, Guard Cancel attacks in blockstun; the team match reaches its normal result (Player 1's team wins, next stage at frame 9,943). A Somersault Kick on Kyo gave a two-hit juggle ("RUSH 02") and a knockdown.

**Verification.** `--verify` against the same build's interpreter: the moveset match, 7,974,434 blocks checked, 0 mismatches, 100.00% native (0 interpreted instructions, 0 uncovered entry points), 2,656 cycle-count differences reported apart; the original-roster route `reg-pos0`, 4,286,433 blocks checked, 0 mismatches, 100.00% native, 2,471 cycle-count differences. The profile was rebuilt with the 14 entry points the first moveset run left uncovered.

**Intentional differences from SVC (recorded).** Move timing follows Ash's moves (Sonic Boom 38/55 frames against 31/36 in SVC; Somersault Kick 38 against 65); inputs of the supers and Leader Super are Ash's; boxes, damage and projectile paths are Ash's (the Sonic Boom travels lower than in SVC); the Sonic Boom and Somersault Kick cannot be cancelled into a super (ADR 0003: Guile's SVC data has no such cancel, though Ash's has); Total Wipeout, a third SVC super heard in the voice runs, is not in the agreed repertoire. Sonic Boom hit objects (`$398`, `$39A`) reuse the flight loop (no SVC hit art captured); Ash's sparks (`$39B`–`$3A0`) draw nothing. Sounds: the 66 shared actions of ticket 10 play the same words on Ash's template as on Kyo's (checked on the candidate); the moves keep Ash's sound words as stand-ins (sound ledger rule 6), so Ash's own voice lines may be heard until Guile's voices are imported. The effect palettes are the same in the four colours (no C/D hue shift), checked on screen only in colour A. Guile's unconverted normals keep Ash's cancel windows: no SVC-side cancel data is read yet, so ADR 0003 is applied only by removing the template's cancels from his imported moves; the gauge cost of carried-over cancels (ADR 0003) is still the owner's open decision.

**Not yet verified (criterion 2 stays open).** The Leader Super did not come out in five scripted attempts of Ash's `A, B, C, D` (it costs two stocks, and the stock counter has not been found to script enough meter); the allowed cancel (crouching C into Sonic Boom) whiffed out of range, so no cancel was shown; the C+D blowback `$5E` is converted but only reachable right after a guard, which the script does not stage; the donor-only special-into-super sequence was refused, but on a whiff, so the test does not separate ADR 0003 from KOF's contact rule. Effort: about one working day, reusable (template timing, object scan, effect palettes, playbook) and Guile-specific (record lists).

_PT-BR — **21/11/2026 — Repertório sobre o código do Ash, empurrão C+D, sprites residuais e roteiro.**_

_**Decisões do dono:** (1) o "Guard Break" congelado do teste é a ação C+D que o Guile fez (estado `$62`, ação `$5E`) e recebe o atordoamento pesado do SVC; (2) o Guile roda sobre o **código do Ash Crimson** (molde `$00`) no lugar do Kyo; (3) supers e Leader Super usam os comandos do Ash por ora, e o delta com carga e o `[←]→←→ + A+C` viram pesquisa à parte._

_**Fatos do teste do dono** (três sessões repetidas sem janela com rastreio; o P2 é a CPU, então a repetição é exata): a ação sem animação que congela é o estado `$62`, ação `$5E` — 48 quadros da pose parada depois de C+D apertado na defesa, duas vezes na sessão das 13:04, nunca convertida. C+D fora da defesa e trás + C+D são a saída do Multi-Shift (estados `$39`, `$61`, faixa CHANGE), depois da qual o Guile espera fora da tela, ou preso na borda, até voltar (estado `$38`): é do ticket 06. A CPU não quebrou a defesa do Guile._

_**Sprite residual do Orochinagi:** na sessão das 13:32 o dono fez `qcf qcf + A+C` com o Guile líder, que no molde do Kyo é o Leader Super do Kyo (estado `$A4`). Os objetos de efeito leem o **diretório de passos do próprio lutador**, onde toda ação não convertida apontava para a pose 0, então cada um desenhava a pose parada do Guile (virada, no quadro 3.700 da repetição), e as rotinas próprias em stub da fase 4 não os encerravam — o mesmo mecanismo das chamas do ticket 19. A varredura de objetos nova (`KOF_REHEARSAL_OBJECTS=0x30`) confirmou no molde novo antes da conversão: os projéteis do Ventôse do Ash desenhavam a pose 0, um deles como um segundo Guile andando. **Agora** os comandos do Kyo saíram, as rotinas reais do Ash rodam e toda ação filha (`$390`–`$3A0`) virou arte de projétil ou rastro do Guile, ou quadro vazio. **Monitoramento:** objeto do `$30` com a pose 0 que nunca some é sprite residual; rodar a varredura depois de cada golpe novo (roteiro, §6)._

_**Feito:** molde Ash em toda a cadeia (`TEMPLATE_ID = 0x00`, rotinas reais), **tempo do molde** na conversão (passos do molde com a pose do SVC no mesmo ponto da animação), camadas encadeadas pelo bit 13, `cancels=False` (ADR 0003), quadro vazio, voz própria só no passo 0, **paletas de efeito** do SVC (`ID × $40 + $1300 + 0..3`) nos slots 8–11 — antes o Sonic Boom e os rastros saíam pretos —, o módulo `guile_moveset.py` (28 ações), a varredura de objetos no monitor, o roteiro `guile-moveset-match.txt`, 118 testes e o [roteiro de importação](../import-playbook.md)._

_**Exercitado no nativo (`cand-t05g`):** Sonic Boom A e C com o projétil azul, Somersault Kick B e D com rastro e aterrissagem, Somersault Strike (`qcf qcf` + B) e Slash (`qcf qcf` + A) depois de encher a barra, Guard Cancels; a luta de equipe chega ao resultado normal. Um Somersault Kick no Kyo fez juggle de dois golpes e derrubou. **Verificação:** `--verify` na luta do repertório, 7.974.434 blocos conferidos, 0 divergências, 100,00% nativo (0 instruções interpretadas), 2.656 diferenças de ciclos à parte; na rota do elenco original `reg-pos0`, 4.286.433 blocos, 0 divergências, 100,00% nativo, 2.471 diferenças de ciclos; o perfil foi refeito com as 14 entradas que a primeira execução deixou sem cobertura._

_**Diferenças intencionais:** o tempo dos golpes segue o Ash (Sonic Boom 38/55 quadros contra 31/36 no SVC; Somersault Kick 38 contra 65); comandos de super e Leader Super do Ash; caixas, dano e trajetória dos projéteis do Ash (o Sonic Boom passa mais baixo); Sonic Boom e Somersault Kick não cancelam em super (ADR 0003); o Total Wipeout, terceiro super ouvido nas gravações, não está no repertório combinado; os objetos de acerto do Sonic Boom (`$398`, `$39A`) repetem o ciclo de voo e as faíscas do Ash (`$39B`–`$3A0`) não desenham nada; as 66 ações compartilhadas do ticket 10 tocam os mesmos sons no molde do Ash e no do Kyo, e os golpes usam os sons do Ash como provisórios (regra 6 do livro-caixa), então falas do Ash podem soar até as vozes do Guile entrarem; as paletas de efeito são iguais nas quatro cores (sem mudança de matiz em C/D), conferidas na tela só na cor A; os normais não convertidos mantêm as janelas de cancelamento do Ash, e o custo de barra dos cancelamentos (ADR 0003) segue decisão aberta do dono._

_**Ainda não conferido (critério 2 segue aberto):** o Leader Super não saiu em cinco tentativas do `A, B, C, D` do Ash (custa dois estoques e o contador de estoques não foi achado); o cancelamento permitido (C agachado em Sonic Boom) saiu no vazio, fora de alcance, sem mostrar cancelamento; o empurrão C+D `$5E` está convertido, mas só sai logo depois de uma defesa, que o roteiro não monta; a sequência exclusiva do doador (especial em super) foi recusada, mas no vazio. Esforço: cerca de um dia de trabalho, reaproveitável (tempo do molde, varredura de objetos, paletas de efeito, roteiro) e específico do Guile (listas de registros)._
