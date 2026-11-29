# Rehearsal integration / Integração do Ensaio

Use this procedure when a change to Selection, the HUD, or a fighter's round entry will replace the owner's playable candidate. [Recovery ticket and build identities](../specs/special-ops-pre-fight-intro/issues/14-publish-recovered-rehearsal-candidate.md)

_Use este roteiro ao substituir o candidato jogável depois de alterar a Seleção, o HUD ou a entrada de um lutador no round._

| Observed failure | How to detect and prevent it |
|---|---|
| Parallel tickets produced working individual builds while Guile's release test was still red. An old shortcut also launched a player built before a HUD fix. | Read each ticket's resolution and inspect the working tree. Record the actual input and output program, S1, graphics and player hashes. Build twice from the same approved Selection, compare all ROMs, then run the final executable with those ROMs. |
| An apparently empty palette area changed **450 pixels** in Guile's Order Select replay at frame 4160. The grid and IDs still passed. | Restoring the previous palette data alone recovered the approved image. Restoring the palette pointers alone did not. The recovery uses indices `$7200` and `$7240`. For a new allocation, compare full RGB captures of the grid **and** Order Select to the approved build on the same inputs. Filler bytes do not establish that an area is unused. |
| Guile accepted crouch on the release frame. Changing the idle handler had no effect because the native input scan had already requested crouch. | Pulse directions and attack during the intro, hold down at release, then repeat the replay. Verify neutral on release and crouch on the next frame. The guard defers the scan only for an object still waiting for the round handoff. |
| The HUD draw test passed, but a real tag left Guile active. P1 entered tag-out state `$039` and stayed there because the declaration mapped it to idle. | Declare tag-in `$038` and tag-out `$039` with the fighter's own animation steps. Switch away twice and back using normal controls. Check active slots and both life-bar tips. A forced slot change bypasses the failing path. |
| A headless replay sampled held input on different frames across runs. The private native runtime read the host calendar. | The recovered player uses emulated time for the calendar in scripted headless runs. Interactive play retains the host clock. Compare repeated probe logs and distinguish first/last pose holds from the animation sequence. |
| Drawing the right cap tile on the name row passed a shape-only check. Installing voices previously altered the announcer. | Check the cap's **row and palette** on both sides, the active and reserve names, and the hyphen. Compare the native READY and GO command sequence and spacing against Selection and hash M1/V1/V2. Fighter voice acceptance has its own tickets. |
| An intro voice in M1 group 1 row 1 never played; its argument byte `$01` reached the driver NMI as a system command, which replaced the round-start music and dropped `ROUND 1`. | Build the player with `KOF2003_YM_TRACE` and run `match/tests/test_intro_voice_runtime.py`: every native key-on must match the approved candidate, with the voice as the only addition. `intro_voice.py` refuses rows 0, 1 and 3. [Ticket 04](../specs/special-ops-pre-fight-intro/issues/04-guile-intro-animation-and-voice.md) |

| Falha observada | Como reproduzir e prevenir |
|---|---|
| Os builds isolados funcionavam, mas o teste de liberação do Guile continuava vermelho. Um atalho anterior abria um player mais antigo que a correção do HUD. | Leia o resultado de cada ticket e confira a árvore de trabalho. Registre os hashes reais de entrada e saída do programa, S1, gráficos e player. Monte duas vezes da mesma Seleção aprovada, compare todas as ROMs e rode os replays no executável que será entregue. |
| Uma área de paleta aparentemente livre alterou **450 pixels** no quadro 4160 da Seleção de Ordem do Guile. A grade e os IDs continuaram corretos. | Restaurar só o conteúdo das paletas recuperou a imagem aprovada. Restaurar só os ponteiros manteve o erro. A correção usa os índices `$7200` e `$7240`. Em outra alocação, compare os quadros RGB inteiros **da grade e da ordem** com os mesmos comandos. Uma região preenchida com o valor padrão ainda pode ser lida pela seleção. |
| Guile já agachava no quadro de liberação. Alterar a rotina de neutro não resolveu porque a leitura dos comandos acontecia antes dela. | Pressione direção e ataque durante a intro e segure para baixo na liberação. Repita o replay e confira o neutro na liberação e o agachamento no quadro seguinte. A correção adia a leitura apenas enquanto aquele lutador aguarda a passagem ao neutro. |
| O teste de desenho passou, mas Guile continuou ativo após o comando de troca. A sonda mostrou a entrada em `$039`, que a declaração encaminhava ao neutro. | Declare entrada `$038` e saída `$039` com os quadros do próprio lutador. Troque duas vezes e volte pelos controles normais. Confira o slot ativo e as duas pontas de barra. Forçar o slot na memória esconde essa falha. |
| O mesmo replay headless registrou o botão pressionado em quadros diferentes. O runtime privado consultava o relógio do computador. | No player recuperado, os replays headless usam o tempo emulado para o calendário. O jogo interativo continua usando o relógio do computador. Compare as sondas de execuções repetidas e confira a sequência das poses separadamente da espera inicial e final. |
| Um teste baseado só na forma aceitou a ponta da barra junto ao nome. Uma instalação anterior de vozes alterou o narrador. | Confira **linha e paleta** da ponta nos dois lados, nomes ativos, reservas e hífen. Compare os comandos de READY e GO e o intervalo entre eles com a Seleção, além dos hashes de M1/V1/V2. As vozes dos lutadores têm aceite próprio. |
| Uma voz de intro na linha 1 do grupo 1 da M1 nunca tocou: o byte de argumento `$01` chegou à NMI do driver como comando de sistema, trocou a música do início do round e apagou o `ROUND 1`. | Compile o player com `KOF2003_YM_TRACE` e rode `test_intro_voice_runtime.py`: todo início de amostra nativo precisa coincidir com o candidato aprovado, com a voz como única adição. O `intro_voice.py` recusa as linhas 0, 1 e 3. |

## Run from the repository root / Executar na raiz

Use the candidate's normal-menu input scripts and a probe-enabled player. The visual regression runs both players and checks the menu pixels and leader tips. The lifecycle tests check the active fighter and both reserves. For this recovery, the private receipt is `cand-recovered/verified-set.json` under `private/work/special-ops-trio/`.

_Use os roteiros de comandos normais do candidato e um player com sonda. A regressão visual executa os dois players e confere os pixels dos menus e as pontas das barras. Os testes de ciclo do round conferem o ativo e os dois reservas. O registro privado deste candidato está no caminho acima._

```powershell
$env:PYTHONPATH = 'tools/kof2003'
$env:KOF_APPROVED_SELECTION = (Resolve-Path private/work/special-ops-trio/cand-selection).Path
$env:KOF_RECOVERED_CANDIDATE = (Resolve-Path private/work/special-ops-trio/cand-recovered).Path
$env:KOF_ROUND_INTRO_TRIO_CANDIDATE = $env:KOF_RECOVERED_CANDIDATE
python -m pytest -q tools/kof2003/match/tests/test_recovered_rehearsal.py
python -m pytest -q tools/kof2003/match/tests/test_round_intro_runtime.py -k 'guile or dhalsim'
```

Exercise the rejected `check-selection-hud` build with the same publication checks. It must fail both intro registrations and the life-bar draw. Switch the root shortcut only after the new set passes, then run `./Jogar-Ensaio.cmd -Smoke` and check the resolved destination and exit code.

_Exercite o build reprovado `check-selection-hud` com as mesmas verificações de publicação. Ele deve falhar nos registros das duas intros e no desenho da barra. Troque o atalho da raiz só depois da aprovação do conjunto novo. Execute `./Jogar-Ensaio.cmd -Smoke` e confira o destino e o código de saída._
