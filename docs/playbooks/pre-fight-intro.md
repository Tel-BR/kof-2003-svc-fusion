# Pre-fight & Intro Stage Playbook / Roteiro da etapa de pré-luta e intro

## 1. Stage Overview & Done Criteria / Visão geral e critérios de conclusão

Repeat the clean [ADR 0005](../adr/0005-curated-tier-and-template-free-architecture.md)
pre-fight pattern. It takes an imported fighter from the approved
[Selection](selection.md) through Order Select into the match. The fighter gets a
native HUD name plate and an authentic SVC round entrance with its voice. It then
reaches neutral when the round is released. Round 1 is Guile `$30` (SVC Table 19),
Dhalsim `$31` (Table 20) and Chun-Li `$32` (Table 18). The
[spec](../specs/special-ops-pre-fight-intro/spec.md) defines the stage. Its tickets
correct several of its first assumptions, and the corrected facts are below.

The stage covers six behaviors. Selection already installs the Order Select artwork.

| Behavior | Verified pattern |
|---|---|
| Order and leader | Native Order Select accepts `$30`–`$32` in any slot without changes. The leader is the first member chosen on Character Select. Its **slot index** is stored at `$107D18`/`$107D19`, and the ordered IDs at `$107D12`–`$14` (P1) and `$107D15`–`$17` (P2). `IS_LEADER` (`$028120`) feeds the combat flag, bit 3 of `+$15D` (`$0232FA`); this is verified statically, and a runtime check is pending in [ticket 15](../specs/special-ops-pre-fight-intro/issues/15-capture-hud-proof-after-the-hud-appears.md). No leader bit exists in `$107D14`/`$107D17`. [Ticket 01](../specs/special-ops-pre-fight-intro/issues/01-order-select-and-leader-registration.md) |
| HUD plates | `GUILE`, `DHALSIM`, `CHUN-LI` are spelt once from the KOF 2003 alphabet with the authored hyphen. Each side gets 19 tiles in all four fix banks, with checkerboard reserve variants in banks 1–2. Name records and the extended position table are at `$53500`–`$535FF`, behind the native renderer `$1ED44`. The active imported leader receives the native leader highlight on its **life bar**, not a cap beside the name. [Tickets 02](../specs/special-ops-pre-fight-intro/issues/02-match-hud-name-plates-and-leader-indicator.md), [11](../specs/special-ops-pre-fight-intro/issues/11-restore-leader-marker-to-life-bar.md) |
| Match objects | `$023BEA` allocates slot 1 from `$704A2[ID]+$300` (State `$0C0`, `$0409CC`) and the reserves from `+$304` (State `$0C1`, **`$040CF2`**, not `$040C50`). Objects use a `$300` stride from `$101080` (P1) and `$101980` (P2). Reserves run the native standby action `$0382`, then `$0C2` (`$040D6C`, action `$0383`) jumps them off screen. [Tickets 03](../specs/special-ops-pre-fight-intro/issues/03-match-object-allocation-and-standby-setup.md), [08](../specs/special-ops-pre-fight-intro/issues/08-visual-proof-candidate-and-rehearsal.md) |
| Round entrance | Action `$0370` in State `$0C0` plays the donor's own SVC entrance animation and **ends on a held pose**. The shared director treats a finished registered intro as ready for `READY… GO!`. Commands stay locked until the native release at `$107D60`. At release, the fighter requests `$000` through `$02732A` and enters Standing Idle `$02580A`. Both 64-row rival tables (`$052C00`/`$052D00`) give imports a terminator row, which selects the generic intro. [Tickets 04](../specs/special-ops-pre-fight-intro/issues/04-guile-intro-animation-and-voice.md)–[07](../specs/special-ops-pre-fight-intro/issues/07-announcer-sync-and-neutral-transition.md) |
| Intro voice | The donor sample is copied into Route B pages that no reader uses, on the **stock** sound path. It gets one M1 group 1 row, one 68000 sound-table position and a step sound word on the animation (opcode `0xFC`, handler `$00737A`). The driver program and announcer stay unchanged. [Tickets 04](../specs/special-ops-pre-fight-intro/issues/04-guile-intro-animation-and-voice.md), [06](../specs/special-ops-pre-fight-intro/issues/06-chunli-intro-animation-and-voice.md), [10](../specs/special-ops-pre-fight-intro/issues/10-dhalsim-intro-voice-placement.md) |
| Rehearsal | One cumulative candidate is built from the approved Selection, and the root shortcut is repointed only after the [integration checks](rehearsal-integration.md). [Ticket 14](../specs/special-ops-pre-fight-intro/issues/14-publish-recovered-rehearsal-candidate.md) |

**Done** requires all of the following:
- the trio can be picked normally from Row 11 on both sides and confirmed in Order Select with the leader badge;
- the match shows the approved plates and life-bar highlight, and the highlight moves correctly on a tag;
- the active fighter's intro advances in `$0C0`/`$0370`, holds its last pose, is silent to input and reaches neutral on the release frame, and accepts input on the next frame;
- reserves stand by and jump out natively;
- every intro voice plays once, the native key-on trace is otherwise identical to the approved baseline, and `ROUND 1`, `READY` and `GO` keep their frames;
- two prepares give the same ROM hashes;
- the proofs and owner checks in section 5 have been made;
- the declarations, this playbook, the stage skill and sourced [counts](stage-counts.md) are written.

Out of scope: idle stance parity (Stage 3), combat, custom rival intros and
dialogue balloons, and any native-only audio route. The composed slots carry
**zero command records**, so imported fighters still have no attacks of their own.

**Banned anti-patterns:**
- running the `relocate_action_tables.py`, `wire_slot_lookups.py`, `map_fighter_handlers.py`, `relocate_frames.py` or `build_candidate.py` commands for a slot (they copy an original fighter's rows, `SOURCE = 5`, including its command header; `match_install.py` reuses only their constants);
- the deleted `patch_voice_sample.py` and any Z80/NMI change;
- M1 rows `$00`, `$01` and `$03` (the NMI takes those argument bytes as commands);
- a voice trigger on display step 0 (it collides with the stage music queued at `$023BEA`);
- isolated or forced-swap candidates (`KOF_REHEARSAL_FORCE`, slot pokes) as acceptance evidence;
- treating filler bytes as free palette space;
- per-name letter splicing;
- `$040C50` as a handler.

All ROMs, decoded audio, captures, traces, generated C and builds stay in ignored `private/`.

_PT-BR: Repetir o padrão limpo de pré-luta da ADR 0005. Ele leva o lutador importado da Seleção aprovada, pela Seleção de Ordem, até a luta. O lutador recebe placa nativa no placar e a entrada autêntica do SVC com voz, e chega ao neutro na liberação do round. A rodada 1 é Guile `$30`, Dhalsim `$31` e Chun-Li `$32`. A spec define a etapa, e os tickets corrigiram várias de suas primeiras suposições; a tabela acima traz os fatos verificados._

- _**Ordem e líder:** a Seleção de Ordem nativa aceita o trio em qualquer posição sem alteração. O líder é o primeiro escolhido, e o que se grava é o **índice da posição** em `$107D18`/`$107D19`. A flag de combate é o bit 3 de `+$15D`, verificada só estaticamente até o ticket 15; não existe bit de líder em `$107D14`/`$107D17`._
- _**Placas:** os nomes são escritos uma vez pelo alfabeto do KOF 2003, com hífen próprio, em 19 tiles por lado nos quatro bancos fixos, com quadriculado nos reservas. O destaque de líder fica na **barra de vida**._
- _**Objetos:** o primeiro da ordem (slot 1) entra em `$0C0` e os reservas em `$0C1` (`$040CF2`, não `$040C50`). Os reservas fazem a guarda nativa e saltam para fora em `$0C2`._
- _**Entrada:** a ação `$0370` toca a animação do próprio doador e **termina numa pose sustentada**. Os comandos ficam travados até a liberação nativa; então o lutador vai ao neutro. As tabelas de rivais usam linha de terminadores, que escolhe a intro genérica._
- _**Voz:** a amostra vai para páginas da Rota B que nenhum leitor usa, pelo caminho de som original: uma linha da M1, uma posição do 68000 e uma palavra de som no passo. Driver e narrador ficam intactos._
- _**Ensaio:** um único candidato cumulativo, montado a partir da Seleção aprovada, com o atalho reapontado só após as verificações de integração._

_**Pronto** exige tudo isto:_
- _escolha normal e Seleção de Ordem com insígnia;_
- _placas e destaque corretos inclusive na troca;_
- _intro que avança, sustenta, ignora comandos e passa ao neutro no quadro da liberação, aceitando comando no quadro seguinte;_
- _reservas com guarda e salto nativos;_
- _cada voz tocando uma vez, com o resto do registro do YM2610 idêntico à base e `ROUND 1`/`READY`/`GO` nos mesmos quadros;_
- _hashes repetidos em duas preparações;_
- _as provas e conferências da seção 5;_
- _declarações, roteiro, skill e contagens com fontes._

_Ficam fora: postura parada, combate, intros de rival, balões e rota de áudio só nativa. Os slots não têm comandos de golpe._

_**São proibidos:**_
- _os comandos das ferramentas legadas, que copiam linhas de um lutador original, inclusive o cabeçalho de comandos;_
- _o `patch_voice_sample.py` apagado e mudanças na NMI;_
- _as linhas `$00`/`$01`/`$03` da M1, porque a NMI lê esses bytes de argumento como comandos;_
- _disparo de voz no passo 0, porque colide com a música do cenário pedida em `$023BEA`;_
- _candidatos isolados ou trocas forçadas como prova;_
- _bytes de preenchimento tratados como paleta livre;_
- _recorte de letras por nome;_
- _o endereço `$040C50`._

_Dados dos jogos ficam só em `private/`._

## 2. Stage Tools / Ferramentas da etapa

Run from the repository root with Python 3, Pillow and pytest, and the owner's
prepared dumps. Native builds use the local clang/CMake toolchain under
`C:/Users/Admin/.local/share/retcomm/`. Read tool internals only on failure or extension.

| Tool | Role / Função |
|---|---|
| [round_fighter.py](../../tools/kof2003/import_slot/round_fighter.py) | Shared builder of a Fighter Declaration: compiles the SVC intro and the posture/tag states (`0,1,2,4,5,6,$038,$039,$0C1,$0C2`) / monta a declaração |
| [guile_round.py](../../tools/kof2003/import_slot/guile_round.py), [dhalsim_round.py](../../tools/kof2003/import_slot/dhalsim_round.py), [chunli_round.py](../../tools/kof2003/import_slot/chunli_round.py) | Per-fighter declaration plus extended C9/C10 chips; chain each on the previous output / declaração e chips por lutador, encadeados |
| [match_hud.py](../../tools/kof2003/import_slot/match_hud.py) | Name plates, reserve variants and life-bar leader highlight in program + S1 / placas e destaque |
| [match_install.py](../../tools/kof2003/import_slot/match_install.py) | Shared match setup once (`MATCH-STAGE-V1` at `$55600`), template-free validation and trio composition with `--round-intro` / composição sem molde |
| [round_intro.py](../../tools/kof2003/import_slot/round_intro.py) | Shared round lifecycle hook used by `match_install --round-intro`; its CLI registers already-installed `$0370` actions (`--id` repeatable) / ciclo do round |
| [intro_voice.py](../../tools/kof2003/import_slot/intro_voice.py) | Voice installer: Route B pages, M1 row and validity bit, 68000 position; refuses unsafe pages and rows `$00/$01/$03` / instalador de voz |
| [intro_proof.py](../../tools/kof2003/match/intro_proof.py) | Three proof PNGs from native or MAME replays of `round-intro-3X.txt` / três provas |
| [ym_trace_hook.py](../../tools/kof2003/match/ym_trace_hook.py) + [ym_trace.c](../../tools/kof2003/match/ym_trace.c) + [ym_trace.py](../../tools/kof2003/match/ym_trace.py) | YM2610 key-on trace for a native player built with `KOF2003_YM_TRACE` / registro de amostras |

The CLI chain below shows the intended order and has not been executed as written;
the established recipe is the private
`private/work/special-ops-trio/cand-intro/prepare.py`, which calls the same
functions in this order.

```powershell
$stage = 'private/work/special-ops-trio/playbook-run'
$selection = 'private/work/special-ops-trio/cand-selection/roms'
$svc = 'private/work/decryption-mame/results/svc-port'
$svcProgram = 'private/work/decryption-mame/results/svc-program-mame/maincpu.bin'
python tools/kof2003/import_slot/guile_round.py --voice $svcProgram "$svc/269-c5r.c5" "$svc/269-c6r.c6" $selection "$stage/guile"
python tools/kof2003/import_slot/dhalsim_round.py --voice $svcProgram "$svc/269-c5r.c5" "$svc/269-c6r.c6" "$stage/guile" "$stage/dhalsim"
python tools/kof2003/import_slot/chunli_round.py $svcProgram $svc "$stage/dhalsim" "$stage/chunli"
python tools/kof2003/import_slot/match_hud.py --program "$selection/271-pd.bin" --srom "$selection/271-s1.s1" --output "$stage/hud"
python tools/kof2003/import_slot/match_install.py --program "$stage/hud/271-pd.bin" --declaration "$stage/guile/declaration.json" --declaration "$stage/dhalsim/declaration.json" --declaration "$stage/chunli/declaration.json" --round-intro --output "$stage/match"
# roms = copy of $selection; 271-pd.bin from match/program.bin, 271-s1.s1 from hud, selection-*.bin chips from chunli/
python tools/kof2003/import_slot/intro_voice.py "$stage/roms" $svc --voice guile
python tools/kof2003/import_slot/intro_voice.py "$stage/roms" $svc --voice dhalsim
python tools/kof2003/import_slot/intro_voice.py "$stage/roms" $svc --voice chunli
```

Each step must exit zero, and every path stays under `private/`. Carry the extended chips
forward: Dhalsim's input is Guile's output and Chun-Li's is Dhalsim's. Applying the
HUD **before** composition keeps the original HUD sites that `match_hud.py` expects.

Current placements: Guile bank `$800000`, tiles `$82B6F`+9,690; Dhalsim
`$300000`, `$85149`+8,814; Chun-Li `$700000`, `$8F597`+13,784. Voices use 131
of the 269 safe Route B pages:
- Guile: Run 61, 29 pages, row `$02`, word `$404F`;
- Chun-Li: Run 59, 31 pages, row `$2E`, word `$4050`;
- Dhalsim: Run 57 + Run 12, 15 + 56 pages, rows `$2F`/`$30`, words `$4051`/`$4052`.

138 safe pages remain, in the runs that [research 05](../wayfinder/special-ops-trio/tickets/05-route-b-pages-unread.md) lists minus
those above. A sample larger than every free run is split only where the ADPCM-A
decoder is back at its reset state (`acc=0, idx=0`).
The second word fires at the step that starts at that point.

_PT-BR: Execute na raiz com Python 3, Pillow, pytest e os dumps do dono preparados. O build nativo usa o clang/CMake local. A cadeia da CLI acima mostra a ordem pretendida e não foi executada como está escrita. A receita comprovada é o `prepare.py` privado do `cand-intro`, com as mesmas funções na mesma ordem: Guile, Dhalsim e Chun-Li em cadeia, levando os chips adiante; o HUD sobre a Seleção antes da composição; a composição com `--round-intro`; depois as três vozes. Cada comando deve terminar com código zero e todo caminho fica em `private/`. Alocações atuais: Guile no banco `$800000`, tiles `$82B6F`+9.690; Dhalsim em `$300000`, `$85149`+8.814; Chun-Li em `$700000`, `$8F597`+13.784. As vozes ocupam 131 das 269 páginas seguras e sobram 138: Guile no Run 61 (29 páginas, linha `$02`, palavra `$404F`), Chun-Li no Run 59 (31 páginas, linha `$2E`, palavra `$4050`) e Dhalsim nos Runs 57 e 12 (15 + 56 páginas, linhas `$2F`/`$30`, palavras `$4051`/`$4052`). As páginas livres são os trechos da pesquisa 05 menos os já usados. Uma amostra maior que todo trecho livre só é dividida no ponto em que o decodificador volta ao estado inicial._

## 3. Red/Green Test Battery / Bateria de testes red/green

The agreed seams are the following:
- the installed program, S1 and V/M1 bytes from the real dumps (CLI or function);
- the 68000 HUD draw harness;
- headless native replays with the memory probe;
- the YM2610 key-on trace.

Use `/tdd` for behavior changes. Documentation needs link, structure and command
checks only.

```powershell
$env:PYTHONPATH = 'tools/kof2003'
$t = 'tools/kof2003/import_slot/tests'
python -m pytest -q "$t/test_order_leader_registration.py" "$t/test_match_object_allocation.py" "$t/test_hud_alphabet.py" "$t/test_guile_intro_animation_voice.py" "$t/test_dhalsim_intro_animation.py" "$t/test_chunli_round.py" "$t/test_guile_round.py" "$t/test_dhalsim_round.py" "$t/test_intro_voice.py" "$t/test_round_intro.py" "$t/test_match_install.py" tools/kof2003/match/tests/test_intro_proof.py tools/kof2003/match/tests/test_ym_trace.py tools/kof2003/match/tests/test_ym_trace_hook.py
```

On 2026-11-30 these files collect 5 + 5 + 9 + 2 + 6 + 2 + 3 + 3 + 14 + 6 + 71 + 5
+ 8 + 3 = **142** cases. Missing private inputs mean **skipped**, not verified. The
HUD draw case compiles `hud_draw.c` with the Windows clang toolchain, so it fails
on other hosts.

The runtime seams need a probe-enabled native player and environment variables
pointing at the candidate:
- `KOF_ROUND_INTRO_TRIO_CANDIDATE` for `test_round_intro_runtime.py`: replays `round-intro-30/31/32.txt` and checks the locked `$0C0` interval, release to `$000`, crouch on the next frame and reserves;
- `test_intro_voice_runtime.py` against a `KOF2003_YM_TRACE` build: every native key-on matches the approved candidate, with the voice as the only addition;
- `KOF_APPROVED_SELECTION` and `KOF_RECOVERED_CANDIDATE` for `test_recovered_rehearsal.py`: menu pixels against the approved Selection and leader tips on a tag.

Commands are in [rehearsal-integration.md](rehearsal-integration.md). Run
`prepare.py` twice and require identical hashes for all 19 ROM/BIOS files. Finish
with the full active suite, using the exclusions in the
[selection playbook](selection.md#3-redgreen-test-battery--bateria-de-testes-redgreen).

_PT-BR: Os pontos de teste acordados são os bytes instalados com ROM real, o desenho do HUD no 68000, os replays nativos com sonda e o registro do YM2610. Mudança de comportamento usa `/tdd`; documento exige checar links, estrutura e comandos. Em 30/11/2026 a bateria acima reúne 142 casos. Testes pulados por falta de ROM não comprovam nada. O caso de desenho do HUD precisa do clang do Windows. Os testes de execução exigem player com sonda e as variáveis de ambiente indicadas. A preparação deve dar os mesmos 19 hashes duas vezes. No fim, rode a suíte ativa completa com as exclusões do roteiro de seleção._

## 4. Step-by-Step Procedure / Procedimento passo a passo

1. Run `--agora`, claim the ticket and read the spec, ADR 0005 and the fighter's
   declaration. Start from the **approved Selection** build. Record its hashes.
2. Identify the donor entrance animation from its table and verify that it ends on
   a held pose. Identify the intro sample by **listening** to a decoded WAV kept under
   `private/`; an animation-index analogy is only an inference. Measure the sample
   in 256-byte pages. Confirm the target Route B run is outside all ten driver
   sample tables (research 05) and large enough. Choose an M1 group 1 row other
   than `$00/$01/$03` and a free 68000 position. The trigger goes on display step
   1 or later.
3. Prepare the declaration with the fighter's `*_round.py`, chained on the previous
   fighter's chips. A new fighter needs its own `*_round.py` following the same
   contract: the donor's own animations, palettes and tiles, an own frame bank and
   tile range, no `template*` field, and posture and tag states (`$038/$039`)
   mapped to its own steps. Run the focused tests.
4. Install the HUD on the Selection program and S1, then compose all declarations
   with `match_install.py --round-intro`. Assemble the ROM set and install each
   voice with `intro_voice.py`. Run `prepare.py` twice and compare hashes.
5. Build the native player. Use `KOF2003_NATIVE_PROBE=ON` for replays and
   `KOF2003_YM_TRACE` for sound comparison. Run the runtime tests and the
   [integration checks](rehearsal-integration.md). Also check that the rejected
   previous build fails what the new one fixes.
6. Capture section 5's proofs, inspect every PNG and send the owner the audio
   renders. Repoint `Jogar-Ensaio.cmd` only after the set passes and `--agora`
   shows no other `rehearsal` holder. Then run `-Smoke`.
7. Update the declaration with sources, placements, rebuild command, evidence
   paths, owner approval dates and open inferences. Record T/E/R/I in the closing
   comment and in [stage-counts.md](stage-counts.md), counting shared work once.
   Run `/code-review`, commit only task files and update the map.

_PT-BR:_
1. _Verifique `--agora`, faça o claim, leia spec, ADR e declaração, e parta da Seleção aprovada, registrando seus hashes._
2. _Identifique a animação de entrada do doador e confirme que termina sustentada. Identifique a voz **ouvindo** o WAV decodificado; a analogia de índice é só inferência. Meça as páginas e confirme que o trecho da Rota B está fora das dez tabelas e cabe a amostra. Use uma linha fora de `$00/$01/$03`, uma posição livre e disparo a partir do passo 1._
3. _Prepare a declaração encadeando os chips. Um lutador novo exige um `*_round.py` próprio, sem molde, com banco e tiles próprios e estados de troca nos próprios passos._
4. _Aplique o HUD sobre a Seleção, componha com `--round-intro`, instale as vozes e compare os hashes de duas preparações._
5. _Compile um player com sonda (`KOF2003_NATIVE_PROBE=ON`) para os replays e um com `KOF2003_YM_TRACE` para comparar o som. Rode os testes de execução e as verificações de integração, inclusive a falha esperada do build anterior._
6. _Faça e inspecione as provas e mande os áudios ao dono. Só reaponte o atalho depois que o conjunto passar e o `--agora` não mostrar outro ticket com `rehearsal`; então rode o `-Smoke`._
7. _Atualize a declaração, registre as contagens no ticket e no livro-caixa, revise, faça commit e atualize o mapa._

## 5. Owner Proof / Prova do dono

This stage uses **inspected runtime screenshots and audio**, then an **in-game
Rehearsal** check by the owner.

```powershell
Set-Location tools/kof2003
python -m match.intro_proof ../../private/work/special-ops-trio/cand-intro --order-frame 4280
```

| Proof / Prova | Inspect / Conferir |
|---|---|
| `proof-intro-native/order-select-leader.png` | The trio's three strips on both sides and `LEADER` over the chosen member / faixas e insígnia |
| `proof-intro-native/match-hud-plates.png` | Plates and life-bar highlight for each leader. **Known defect:** in `cand-intro` the runner's capture at the release frame shows no HUD, although the owner sees the plates in play ([ticket 15](../specs/special-ops-pre-fight-intro/issues/15-capture-hud-proof-after-the-hud-appears.md)). Until it is fixed, use the tag-replay captures from [rehearsal-integration.md](rehearsal-integration.md) / placas e destaque; defeito conhecido |
| `proof-intro-native/round-intro-poses.png` | One frame per leader, 38 frames into `$0C0`, after the fade. The reserves still stand beside the leader / quadro da intro, com reservas ainda em cena |
| Audio / Áudio | Decoded donor WAV and the traced round-start mix with and without the voice, under `private/work/special-ops-trio/audio-trace/wav/` / WAVs decodificados |

A PNG or a passing command does not prove content; look at every panel. The
headless runs are silent. Voice acceptance comes from the trace comparison and
the owner's ears.

Then the owner plays the candidate:
- open `Jogar-Ensaio.cmd`;
- **5** inserts a credit and **1** starts;
- **Space/A/S/D** move and **Num4/Num5/Num1/Num2** select;
- pick the fighter under test **first**, so it is the leader, and place it first in Order Select;
- listen to the entrance over `ROUND 1`;
- after `GO`, crouch at once;
- tag twice to watch the life-bar highlight;
- **Esc** exits.

Combat buttons are outside this stage.

_PT-BR: A etapa usa capturas e áudio inspecionados e depois a conferência do dono jogando. O comando gera três PNGs. O print do placar tem defeito conhecido: no `cand-intro`, a captura no quadro da liberação não mostra o placar, embora o dono veja as placas jogando. Até o ticket 15, use as capturas do replay de trocas do roteiro de integração. O quadro da intro é tirado 38 quadros após o início, com os reservas ainda em cena. Arquivo gerado e comando que passou não comprovam conteúdo, então olhe cada painel. A voz é aceita pelo registro do YM2610 e pelo ouvido do dono._

_Para jogar:_
- _abra o atalho;_
- _5 põe crédito e 1 inicia;_
- _Space/A/S/D movem e Num4/Num5/Num1/Num2 escolhem;_
- _escolha primeiro o lutador testado e ponha-o em primeiro na ordem;_
- _ouça a entrada junto com o `ROUND 1`;_
- _agache logo após o `GO`;_
- _troque duas vezes para ver o destaque;_
- _Esc sai._

_Golpes ficam fora desta etapa._

## 6. Fighter Declaration Schema / Esquema da declaração do lutador

Add a `Pre-fight & Intro` section to `docs/fighters/<slug>.md`. Use
[Dhalsim](../fighters/dhalsim.md) and [Chun-Li](../fighters/chunli.md) as the
current references. [Guile](../fighters/guile.md)'s section predates composition:
take its current reservation from
[ticket 13](../specs/special-ops-pre-fight-intro/issues/13-reintegrate-dhalsim-round-intro.md)
and the metadata.

| Required field | Meaning / Significado |
|---|---|
| Identity and scope | Slot ID, SVC table, stage tickets, `*_round.py` / ID, tabela, tickets e ferramenta |
| Entrance | SVC animation number, display steps, ticks, held final pose / animação, passos, ticks e pose final |
| Standing and tag | Idle animation and the steps mapped to states `$038`/`$039`/`$0C1`/`$0C2` / postura e troca |
| Placement | Frame bank, step table, fixed storage, palette index, Added Space tile range and chips / alocações |
| Rival tables | Confirmation that the relocated `$052C00`/`$052D00` rows select the generic intro / tabelas de rivais |
| Voice | SVC offset, size and pages, SHA-256, SVC M1 descriptor and sound word; Route B run and V pages; M1 row and validity bit; 68000 position and command; step word and display step; split point if any / voz completa |
| Rebuild | Exact tool command and input order / receita |
| Verification | Tests, replay frames (intro, release, voice key-on), private receipt path, owner approval date, open inferences / provas |
| Counts | Closing ticket and central T/E/R/I pointers / contagens |

Record addresses, sizes, hashes and counts only.

_PT-BR: Acrescente a seção de pré-luta à declaração de cada lutador, com os campos da tabela: identidade, entrada, postura e troca, alocações, tabelas de rivais, voz completa, receita, provas e contagens. Use Dhalsim e Chun-Li como referência. A seção do Guile é anterior à composição; a reserva atual dele está no ticket 13 e nos metadados. Registre apenas endereços, tamanhos, hashes e contagens._
