# Import playbook: bringing an SVC Exclusive Character into KOF 2003

> [!CAUTION]
> **ARCHIVED / DEPRECATED (SUPERSEDED BY ADR 0005)**
> This playbook documents the legacy "Template Fighter" (`Lutador-molde`) approach (wrapping an imported character inside an existing KOF 2003 fighter's 68000 routines, such as Ash Crimson `$00`). Empirical testing in the Rehearsal proved that template cloning creates compromised, uncanny hybrids that inherit the template's audio dispatch, conflicting internal engine flags, and inappropriate move behavior.
> Under **ADR 0005**, this approach is officially retired. All future imports for the Curated Tier (beginning with **Ryu**, Table 16) use template-free native C state machines, clean binary data from `svc_extract.py`, authentic VROM voice profiles, and genuine SROM art.
>
> _PT-BR: **ARQUIVADO / DESCONTINUADO (SUBSTITUÍDO PELA ADR 0005)**_
> _Este playbook documenta a abordagem legada de "Lutador-molde" (envelopar um personagem importado no código 68000 de outro lutador original do KOF 2003, como Ash Crimson `$00`). Testes empíricos no Ensaio comprovaram que a clonagem de molde gera híbridos desajeitados e imperfeitos que herdam o áudio, flags internas conflitantes e comportamentos estranhos do molde._
> _Sob a **ADR 0005**, esta abordagem foi oficialmente aposentada. Todas as importações futuras para o Elenco Curado (iniciando por **Ryu**, Tabela 16) utilizam máquinas de estado nativas em C sem molde, dados binários puros do `svc_extract.py`, bancos de voz autênticos na VROM e arte genuína na SROM._

What the first import (Guile at ID `$30`, tickets 04 and 05) taught us, written so the next fighter takes days, not weeks. Read it with [slot anatomy](slot-anatomy.md) (where every per-ID table lives) and the [sound ledger](sound-ledger.md). Addresses are KOF 2003 68000 addresses unless they say SVC. No game data here: only addresses, sizes, counts and rules.

## 1. The architecture in one picture

An imported fighter is **an original fighter's code and data wearing the donor's art**.

| Layer | Comes from | Tool |
|---|---|---|
| Fighter ID, tables, selection cell, presentation map | slot infrastructure (64-entry tables, `$30`–`$3E`) | `relocate_action_tables`, `selection_table`, `wire_slot_lookups`, `map_*` |
| Command lists (`$79872`, `$798F2`), state stubs (`$704A2`), move scripts (`$7DC28`), own routines (`$2B336`, `$2B45A`), hit rows (`$706A2`…), hit-box kinds (`$6C62E`), step-script layout | the **template fighter** (Ash Crimson `$00` for Guile) | `build_candidate.TEMPLATE_ID` drives every step |
| Frames (own bank at file `$700000`), tiles (Added Space pair), palettes | SVC: pose table, graphics pair, colour sets **and effect palettes** | `svc_solo_slice`, `relocate_frames`, `rehearsal_descriptor` |
| Step scripts of the converted actions | template steps + SVC records (§3) | `svc_solo_slice.convert_action` |
| Name plate, portrait, icon | SVC art cut to KOF formats | `name_plate`, `presentation_assets` |
| Own voices | SVC samples in driver-unread V pages | `intro_voice` (rows 0, 1 and 3 refused) |

`tools/kof2003/import_slot/build_candidate.py` runs the whole chain from the validated control and compiles the native player (≈17 minutes). **Data-only changes do not need a recompile**: the player reads the ROM data live, so `build_candidate_roms` plus the previous build's `KOF 2003.exe` (pointed at the new `--rom-path`) is enough while only step scripts, frames or palettes change; `--verify` proves it.

## 2. Choosing the template fighter

Pick the original fighter whose **moves work like the donor's**, because the template's code runs the moves: inputs, charge rules, projectile spawning, meter, cancels and the Leader Super all come from it. Guile's charge specials match Ash's (`[←]→` projectile, `[↓]↑` anti-air) one to one, so no 68000 code was written for the whole moveset. Consequences to accept (owner decision for Guile, 2026-11-21):

- the template's inputs for supers and the Leader Super (Ash: `qcf qcf` + P/K, Leader `A, B, C, D`) until a research step adds the donor's motions;
- the template's hit and hurt boxes and damage rows;
- the victory screen and rival intros follow the presentation map (template too).

Template `$00` needed one fix: in four 64-entry tables (`$79872`, `$798F2`, `$B8250`, `$62B9AC`) the shared default of unused IDs *is* fighter `$00`'s own entry, so `wire_slot_lookups` accepts an equal entry only for `$00`.

## 3. Two ways to convert an action

| Mode | Use for | What stays the template's | What comes from SVC |
|---|---|---|---|
| record timing (default) | universal actions (idle, walk, jumps, run, rolls, guard, Guard Cancel attack) and simple normals | mask, flag bytes, boxes, command, sound, mapped proportionally | one step per SVC record: pose, offset, **measured duration** |
| **template timing** (`timing='template'`) | every move the template's code drives: specials, supers, Leader Super, the C+D blowback, and every child object (projectiles, trails, sparks) | every step: duration, mask, flags (projectile-spawn and cancel triggers), boxes, command, sound | the pose shown at the same point of the SVC animation (timeline scaled), its offset, chained layers |

Template timing is what keeps collision, damage, priority, juggle and projectile timing native. Its cost is visible timing: the move lasts as long as the template's.

Options of a template-timed action: `cancels=False` drops the template's cancel permissions (low nibble of the step's third flag byte, read by `$02868C`) while keeping the move-script triggers in the high nibbles (ADR 0003); `records=[(None, n)]` draws the blank frame.

## 4. Pitfalls we hit, and the rule each one became

| Symptom | Cause | Rule |
|---|---|---|
| A sprite of the fighter left on screen, flipped or flying (Kyo's Orochinagi flames, then a "residual clone") | Child objects (projectiles, trails, sparks) read the **fighter's own step directory**; unconverted actions are redirected to pose 0, so they draw the idle pose. With stubbed own routines they also never end. | Run the template's real routines (clone mode). Convert **every** child action the template spawns (`$390`–`$3A0` for Ash) to donor art or the blank frame. Scan with `KOF_REHEARSAL_OBJECTS` (§6). |
| A move with no animation that freezes the fighter (owner's "Guard Break") | The action was never converted, so it drew pose 0 for the template's whole duration. | Trace the owner's session (§6) to find the state and action before guessing. |
| A second Guile walking across the screen | Ash's heavy Ventôse spawns other bullet actions (`$397`, `$399`) than the light one (`$390`). | List child actions per move with the object scan, not from one move. |
| Projectiles and trails drawn black | SVC copies only 8 slots per colour set; palette offsets `$18`–`$1B` come from the fighter's **effect palettes**, numbers `ID × $40 + $1300 + 0..3` (MAME palette RAM matched them). | `svc_solo_slice` writes them to slots 8–11 of all four blocks, unshifted. |
| `SVC record … carries flags the converter does not map` | Bit 13 of an SVC pose word chains the next record as one more layer (the Sonic Boom arm). | Template timing draws chained records as extra KOF layers (up to three). |
| The voice played three times | A per-action voice was attached to every first use of a template step. | An own voice (`sound` in the spec) goes on step 0 only. |
| C+D did nothing visible, then the fighter flew off | Observed in the native traces: C+D outside guard and back + C+D start the Multi-Shift exit (states `$39`, `$61`, CHANGE banner), which waits off-screen for the partner; only C+D pressed from a guard gives the blowback (state `$62`, action `$5E`). | Multi-Shift belongs to ticket 06; script the blowback from a guard, never C+D from neutral in a solo check. |
| The leader super never came out in a script | It costs two stocks and uses the template's own command (Ash: A, B, C, D). | Find the stock counter before scripting Leader Super checks (still open). |
| Data change, mysterious mismatch | — | Run `--verify`; add every new uncovered entry to the profile (`entries.txt`) and rebuild once before claiming native execution. |

## 5. Checklist for the next fighter

1. **Choose** the donor and the template fighter with the owner (inputs, projectile, charge or motion, Leader Super).
2. **Inventory SVC** with MAME from the owner's recorded sessions (the session-only Lua scripts of ticket 05 are under `private/work/first-import/t05/svc/`, git-ignored): per move, the P1 pose-pointer sequence (`$10A100 + $28`) with frame counts, and every other object's pointer (`t05/svc/anim_objs.lua` scans `$100028 + k × $100`); note multi-layer records (bit 13) and hardware palettes `$18`–`$1B` (`pal.lua`).
3. **Inventory the template** natively: force the template on Player 1 (`KOF_REHEARSAL_FORCE=0x30:<id>`), play each input and trace state/action (`KOF_REHEARSAL_TRACE`) and child objects (`KOF_REHEARSAL_OBJECTS`).
4. **Write the moveset module** (like `guile_moveset.py`): one entry per template action, template timing, `cancels=False` where the donor data has no cancel (ADR 0003), blank for template sparks without donor art.
5. **Build ROMs only**, replay the probe and look at screenshots of every move and child object; fix palettes and layers.
6. **Scripted team match** from the selection screen to the result screen with every move; `--verify` it and the original-roster route `reg-pos0`.
7. **Profile**: merge the run's `misses.txt` into the entries list and rebuild once; re-run `--verify` for 100 % native.
8. **Rehearsal shortcut**: point `Jogar-Ensaio.cmd` at the new candidate and let the owner play.
9. **Record** intentional differences (timing follows the template, template inputs, template boxes) and open items in the ticket.

## 6. Diagnostics

- `KOF_REHEARSAL_TRACE=1`: Player 1 object's ID, state, action and frame word every frame. Replaying an owner session: convert the `[rehearsal-input]` lines of his log into an input script (P2 is the CPU, so the replay is exact).
- `KOF_REHEARSAL_OBJECTS=0x30`: every object owned by ID `$30` (8-character name at `+$10`, owner ID at `+$1E`), printed when it appears, changes action or frame word, or goes. A residual sprite is an object whose frame word has pose 0 and never goes.
- `KOF_REHEARSAL_DUMP=start-end@first-last`: up to 1 KiB of work RAM per frame.

## 7. Lessons from Dhalsim's specials (2026-12-11)

From the owner's playtest of [specials ticket 02](../special-ops-specials/issues/02-dhalsim-specials-aerial-commands-and-yoga-teleport.md); the ticket has the evidence. Labels: VR verified at runtime, VS verified statically, H hypothesis.

1. **SVC's attack box kind names the hit (VS).** 12 light, 13 heavy, 14 sweep, 17 launch, 24 dive or projectile, 27 flame. KOF 2003's box kind decides the reaction and the pushback, so collapsing every command attack into one stock kind loses this.
2. **SVC counts a new hit when the attack slot turns on again after a gap, or a new attack box record arrives on an active frame (VR: Dhalsim back + C and down-forward + C, Terry's close C).** Re-sending the box in KOF 2003 starts a new hit the same way, so the count follows SVC's drawing.
3. **Non-final hits of a multi-hit move need the stock non-final kind (`$20`, light) (VR).** KOF pushes the opponent right after the hitstop; SVC does not push him before the next hit. Stock two-hit close C attacks (Clark and 12 others) keep the heavy kind only because their gap is 1–2 frames.
4. **SVC's single-hit bit (`flags[0]` bit 6) counts only on frames whose attack slot is active (VR).** Copied from startup frames it makes the whole action single-hit in KOF. The normals compiler copies it the same way.
5. **An air move that ends in the jump's fall must clear `+$D6` (VR).** Otherwise air normals and aerial command attacks are refused for the rest of the fall.
6. **Elemental hits are `+$50` bits 3–5 on each attack step (VS):** 1 red fire (Kyo), 2 purple (Iori), 3 green (Ash), 4 electric. No per-attack fire byte was found in SVC (H), so the declaration names the element.
7. **Knockdown may follow SVC's kind 14/17/27 (H, one fighter).** Until a second fighter confirms it, the declaration keeps the knockdown flag.
8. **Measure in SVC at more than one distance.** From round start Dhalsim's down-forward + C hits once; a little closer it hits three times.
9. **Scenarios check what the player sees:** separate HP drops, knockdown state, burn palette, moves available after an air special. Total damage and state entry did not catch any of the playtest points.
10. **Test hypotheses before rebuilding.** Patching data in a copied candidate's `271-pd.bin` (attack tables, box records, step masks) takes effect at once; patching code does not, because the player is recompiled. `KOF_REHEARSAL_POKE` changes RAM on one frame.
11. **SVC's capture of the opponent's animations shows a knockdown** (launch `$11B`, fall, lying `$148`, wake-up `$048`) and can be checked automatically.

# Roteiro de importação: trazendo um personagem exclusivo do SVC para o KOF 2003

O que a primeira importação (Guile no ID `$30`, tickets 04 e 05) ensinou, escrito para o próximo lutador levar dias e não semanas. Leia junto com a [anatomia da vaga](slot-anatomy.md) e o [livro-caixa de sons](sound-ledger.md). Endereços são do 68000 do KOF 2003, salvo quando dizem SVC. Nada dos jogos aqui: só endereços, tamanhos, contagens e regras.

## 1. A arquitetura em uma imagem

Um lutador importado é **o código e os dados de um lutador original vestindo a arte do doador**.

| Camada | Vem de | Ferramenta |
|---|---|---|
| ID, tabelas, célula de seleção, mapa de apresentação | infraestrutura de vagas (tabelas de 64 entradas, `$30`–`$3E`) | `relocate_action_tables`, `selection_table`, `wire_slot_lookups`, `map_*` |
| Listas de comandos, atalhos de estado, scripts de golpe, rotinas próprias, linhas de acerto, tipos de caixa, formato dos scripts de passos | o **lutador-molde** (Ash Crimson `$00` para o Guile) | `build_candidate.TEMPLATE_ID` comanda todas as etapas |
| Quadros (banco próprio), tiles (par no Espaço acrescentado), paletas | SVC: tabela de poses, par gráfico, conjuntos de cores **e paletas de efeito** | `svc_solo_slice`, `relocate_frames`, `rehearsal_descriptor` |
| Scripts de passos das ações convertidas | passos do molde + registros do SVC (§3) | `svc_solo_slice.convert_action` |
| Placa de nome, retrato, ícone | arte do SVC recortada nos formatos do KOF | `name_plate`, `presentation_assets` |
| Vozes próprias | amostras do SVC em páginas da V que o driver não lê | `intro_voice` (linhas 0, 1 e 3 recusadas) |

O `build_candidate.py` roda a cadeia inteira a partir do controle validado e compila o player nativo (cerca de 17 minutos). **Mudança só de dados não pede recompilação**: o player lê os dados da ROM ao vivo, então `build_candidate_roms` mais o `KOF 2003.exe` do build anterior (apontado para o novo `--rom-path`) bastam enquanto só scripts de passos, quadros ou paletas mudam; o `--verify` comprova.

## 2. Escolhendo o lutador-molde

Escolha o lutador original cujos **golpes funcionam como os do doador**, porque é o código do molde que executa os golpes: comandos, regra de carga, projéteis, barra, cancelamentos e Leader Super vêm dele. Os especiais de carga do Guile batem um a um com os do Ash (`[←]→` com projétil, `[↓]↑` antiaéreo), então nenhuma linha de código 68000 foi escrita para o repertório. Consequências aceitas (decisão do dono para o Guile, 21/11/2026):

- os comandos de super e de Leader Super do molde (Ash: `qcf qcf` + soco/chute, Leader `A, B, C, D`) até uma etapa de pesquisa trazer os movimentos do doador;
- as caixas de acerto e de dano e as linhas de dano do molde;
- a tela de vitória e as intros de rival seguem o mapa de apresentação (também o molde).

O molde `$00` pediu uma correção: em quatro tabelas de 64 entradas o valor padrão dos IDs sem uso *é* a entrada do próprio `$00`, então o `wire_slot_lookups` só aceita entrada igual ao padrão para o `$00`.

## 3. Dois jeitos de converter uma ação

| Modo | Usar para | O que fica do molde | O que vem do SVC |
|---|---|---|---|
| tempo dos registros (padrão) | ações universais e normais simples | máscara, bytes de marcas, caixas, comando e som, distribuídos em proporção | um passo por registro do SVC: pose, deslocamento e **duração medida** |
| **tempo do molde** (`timing='template'`) | todo golpe que o código do molde conduz: especiais, supers, Leader Super, o empurrão C+D e todo objeto filho (projéteis, rastros, faíscas) | cada passo inteiro: duração, máscara, marcas (gatilhos de projétil e de cancelamento), caixas, comando e som | a pose mostrada no mesmo ponto da animação do SVC (linha do tempo em escala), seu deslocamento e camadas encadeadas |

O tempo do molde mantém nativos colisão, dano, prioridade, juggle e o tempo dos projéteis. O custo é o tempo visível: o golpe dura o que dura o do molde.

Opções de uma ação no tempo do molde: `cancels=False` tira as permissões de cancelamento do molde (nibble baixo do terceiro byte de marcas, lido em `$02868C`) e mantém os gatilhos do script nos nibbles altos (ADR 0003); `records=[(None, n)]` desenha o quadro vazio.

## 4. Armadilhas e a regra que cada uma virou

| Sintoma | Causa | Regra |
|---|---|---|
| Um sprite do lutador fica na tela, virado ou voando (chamas do Orochinagi, depois o "clone residual") | Objetos filhos leem o **diretório de passos do próprio lutador**; ações não convertidas apontam para a pose 0 e desenham a pose parada. Com rotinas próprias em stub, nunca terminam. | Rodar as rotinas reais do molde. Converter **toda** ação filha que o molde cria (`$390`–`$3A0` no Ash) em arte do doador ou quadro vazio. Varredura com `KOF_REHEARSAL_OBJECTS` (§6). |
| Golpe sem animação que congela o boneco ("Guard Break" do dono) | A ação nunca foi convertida e desenhava a pose 0 pelo tempo todo do molde. | Rastrear a sessão do dono (§6) para achar estado e ação antes de supor. |
| Um segundo Guile andando pela tela | O Ventôse forte do Ash cria outras ações de projétil (`$397`, `$399`) que o fraco (`$390`). | Listar as ações filhas golpe a golpe pela varredura de objetos. |
| Projéteis e rastros pretos | O SVC copia só 8 slots por conjunto de cores; os deslocamentos `$18`–`$1B` vêm das **paletas de efeito** do lutador, números `ID × $40 + $1300 + 0..3`. | O `svc_solo_slice` grava essas quatro nos slots 8–11 dos quatro blocos, sem mudança de matiz. |
| `SVC record … carries flags the converter does not map` | O bit 13 da palavra de pose encadeia o registro seguinte como mais uma camada (o braço do Sonic Boom). | O tempo do molde desenha os registros encadeados como camadas do KOF (até três). |
| A voz tocava três vezes | A voz própria entrava em todo primeiro uso de um passo do molde. | Voz própria (`sound` na especificação) só no passo 0. |
| C+D sem efeito visível e o lutador some voando | Visto nos rastreios nativos: C+D fora da defesa e trás + C+D iniciam a saída do Multi-Shift (estados `$39`, `$61`, faixa CHANGE), que espera fora da tela pelo parceiro; só C+D apertado na defesa dá o empurrão (estado `$62`, ação `$5E`). | Multi-Shift é do ticket 06; roteirizar o empurrão a partir da defesa, nunca C+D do neutro numa conferência solo. |
| O Leader Super não saiu no roteiro | Custa dois estoques e usa o comando do próprio molde (Ash: A, B, C, D). | Achar o contador de estoques antes de roteirizar o Leader Super (em aberto). |
| Mudança de dados com divergência misteriosa | — | Rodar `--verify`; somar cada entrada nova não coberta ao perfil (`entries.txt`) e recompilar uma vez antes de afirmar execução nativa. |

## 5. Lista de conferência do próximo lutador

1. **Escolher** com o dono o doador e o lutador-molde (comandos, projétil, carga ou movimento, Leader Super).
2. **Inventariar o SVC** no MAME com as sessões gravadas do dono (os scripts Lua do ticket 05 ficam em `private/work/first-import/t05/svc/`, ignorados pelo git): por golpe, a sequência do ponteiro de pose do P1 com a contagem de quadros e o ponteiro de cada outro objeto; anotar registros de várias camadas (bit 13) e as paletas de hardware `$18`–`$1B`.
3. **Inventariar o molde** no nativo: forçar o molde no jogador 1 (`KOF_REHEARSAL_FORCE=0x30:<id>`), executar cada comando e rastrear estado/ação e objetos filhos.
4. **Escrever o módulo do repertório** (como o `guile_moveset.py`): uma entrada por ação do molde, tempo do molde, `cancels=False` onde os dados do doador não cancelam (ADR 0003), quadro vazio para faíscas do molde sem arte do doador.
5. **Gerar só as ROMs**, repetir a sondagem e olhar capturas de cada golpe e objeto filho; corrigir paletas e camadas.
6. **Luta de equipe por roteiro** da seleção até a tela de resultado com todos os golpes; `--verify` nela e na rota do elenco original `reg-pos0`.
7. **Perfil**: somar o `misses.txt` da execução à lista de entradas e recompilar uma vez; repetir o `--verify` até 100 % nativo.
8. **Atalho do Ensaio**: apontar o `Jogar-Ensaio.cmd` para o candidato novo e deixar o dono jogar.
9. **Registrar** diferenças intencionais (tempo do molde, comandos do molde, caixas do molde) e pendências no ticket.

## 6. Diagnóstico

- `KOF_REHEARSAL_TRACE=1`: ID, estado, ação e palavra de quadro do jogador 1 a cada quadro. Para repetir uma sessão do dono, converter as linhas `[rehearsal-input]` do log em roteiro (o P2 é a CPU, então a repetição é exata).
- `KOF_REHEARSAL_OBJECTS=0x30`: todo objeto do ID `$30` (nome de 8 letras em `+$10`, ID do dono em `+$1E`), impresso quando aparece, muda de ação ou de quadro, ou some. Um sprite residual é um objeto com a pose 0 que nunca some.
- `KOF_REHEARSAL_DUMP=inicio-fim@primeiro-ultimo`: até 1 KiB da RAM por quadro.

## 7. Lições dos especiais do Dhalsim (11/12/2026)

Do teste do dono no [ticket 02 dos especiais](../special-ops-specials/issues/02-dhalsim-specials-aerial-commands-and-yoga-teleport.md), onde estão as evidências.

1. **O tipo da caixa de golpe do SVC diz que golpe é** (12 fraco, 13 forte, 14 rasteira, 17 lança, 24 mergulho ou projétil, 27 chama). No KOF esse tipo decide a reação e o empurrão; usar um tipo só para todos os golpes de comando perde isso.
2. **O SVC conta um acerto novo quando a caixa volta a ficar ativa depois de uma pausa ou é redesenhada num quadro ativo** (confirmado no Dhalsim e no C de perto do Terry). O KOF faz o mesmo ao reenviar a caixa.
3. **Nos golpes de vários acertos, os acertos do meio usam o tipo fraco (`$20`).** O KOF empurra logo depois do acerto e o SVC não. Os C de perto de dois acertos do KOF (Clark e outros 12) só usam o tipo forte porque o intervalo é de 1 a 2 quadros.
4. **A marca de "acerta uma vez" do SVC só vale nos quadros com o golpe ativo.** Copiada da preparação, trava o golpe num acerto. O conversor dos normais copia do mesmo jeito.
5. **Golpe aéreo que termina na queda do pulo precisa limpar `+$D6`**, senão o lutador não ataca na queda.
6. **Fogo e choque no KOF são os bits 3–5 do byte `+$50` de cada passo de ataque** (1 fogo vermelho do Kyo, 2 roxo do Iori, 3 verde do Ash, 4 elétrico). Não achamos no SVC um byte de fogo por golpe (hipótese), então a declaração diz o elemento.
7. **A derrubada talvez venha do tipo 14/17/27 do SVC** (hipótese, um lutador só); até outro lutador confirmar, a declaração marca a derrubada.
8. **Medir no SVC em mais de uma distância.**
9. **Os cenários conferem o que o jogador vê:** acertos separados, derrubada, cor da queimadura, golpes depois de um golpe aéreo.
10. **Testar hipóteses antes de recompilar:** mudar dados numa cópia do `271-pd.bin` do candidato vale na hora; mudar código não, porque o player é recompilado. `KOF_REHEARSAL_POKE` muda a RAM num quadro.
11. **A captura das animações do oponente no SVC mostra a derrubada** (lançado `$11B`, queda, deitado `$148`, levantando `$048`) e pode ser conferida sozinha.
