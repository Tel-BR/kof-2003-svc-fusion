# KOF 2003 × SVC Chaos Recomp

A native PC port that unites the rosters of The King of Fighters 2003 and SNK vs. Capcom: SVC Chaos, bringing fighters from one game into the other.

_PT-BR: um port nativo para PC que une os elencos de The King of Fighters 2003 e SNK vs. Capcom: SVC Chaos, trazendo personagens de um jogo para o outro._

## Language / Linguagem

### Games / Jogos

**Base Game**:
The game whose engine and fighting system receive the fighters.
_Avoid_: host, main game

_PT-BR — **Jogo base**: o jogo cujo motor e sistema de luta recebem os personagens. Evitar: host, jogo principal._

**Donor Game**:
The game the Imported Characters come from.
_Avoid_: source game, guest

_PT-BR — **Jogo doador**: o jogo de onde vêm os personagens importados. Evitar: jogo fonte, guest._

### Characters / Personagens

**Shared Character**:
A fighter present in both games; the reference used to correlate the two engines.
_Avoid_: common character, repeated character

_PT-BR — **Personagem compartilhado**: presente nos dois jogos; referência para correlacionar os motores. Evitar: personagem comum, repetido._

**Character Version**:
A Shared Character as represented in one of the two games, such as Terry from KOF 2003 or Terry from SVC Chaos. In the planned local Versus mode, either version can be selected under either game's rules.

_PT-BR — **Versão do personagem**: um personagem compartilhado tal como aparece em um dos jogos, como Terry do KOF 2003 ou Terry do SVC Chaos. No Versus local planejado, qualquer uma das versões pode ser escolhida sob as regras de qualquer um dos jogos._

**Exclusive Character**:
A fighter present only in the Donor Game.

_PT-BR — **Personagem exclusivo**: presente apenas no jogo doador._

**Imported Character**:
Any fighter brought from the Donor Game into the Base Game, whether shared or exclusive.
_Avoid_: ported character, converted character

_PT-BR — **Personagem importado**: qualquer personagem trazido do jogo doador para o jogo base, seja compartilhado ou exclusivo. Evitar: portado, convertido._

### Graphics / Gráficos

**Graphics Set**:
All the tile data the native player loads and draws from; 64 MiB today, growing to 128 MiB, the most a tile number can address.
_Avoid_: crom, graphics set size, tile ROM

_PT-BR — **Conjunto gráfico**: todos os dados de tiles que o player nativo carrega e de onde desenha; hoje 64 MiB, crescendo para 128 MiB, o máximo que um número de tile alcança. Evitar: crom, tile ROM._

**Added Space**:
The half of the grown Graphics Set above tile `$80000`, which holds no KOF 2003 data and is reserved for tiles of Imported Characters.
_Avoid_: expansion, extra graphics, new C files

_PT-BR — **Espaço acrescentado**: a metade do conjunto gráfico ampliado acima do tile `$80000`, que não guarda dados do KOF 2003 e é reservada aos tiles dos personagens importados. Evitar: expansão, gráficos extras, arquivos C novos._

**Rehearsal**:
The trial that precedes Guile: a complex regular fighter is cloned into a new ID with its tiles in the Added Space, to prove the growth of the Graphics Set, the relocated ID tables and a new ID before any Imported Character depends on them.
_Avoid_: dry run, clone test

_PT-BR — **Ensaio**: a prova que antecede o Guile: um lutador regular e complexo é clonado num ID novo com os tiles no espaço acrescentado, para provar a ampliação do conjunto gráfico, as tabelas de ID movidas e um ID novo antes de qualquer personagem importado depender deles. Evitar: teste a seco, teste de clone._

### Selection screen / Tela de seleção

**Wing**:
A block of trio cells and one solo column on the left or right of the center column of the selection grid, holding Imported Characters in two rows (decided in wayfinder ticket 11).
_Avoid_: side panel, extension

_PT-BR — **Asa**: bloco de células de trio mais uma coluna solo, à esquerda ou à direita da coluna central da grade de seleção, com personagens importados em duas linhas (decidido no ticket 11). Evitar: painel lateral, extensão._

**Solo Cell**:
A selection cell for one fighter who ends team selection and fights alone under the boss rule, placed beside a Wing's trio cells.
_Avoid_: single slot, boss slot

_PT-BR — **Célula solo**: célula de seleção de um só lutador que encerra a seleção de time e luta sozinho pela regra de chefe, ao lado das células de trio de uma asa. Evitar: vaga única, vaga de chefe._

**Secret Row**:
Row 11 of the center column, holding the hidden fighters Adelheid, Chizuru and Kusanagi, selectable by default; Mukai sits off-screen below Chizuru.
_Avoid_: boss row, hidden row

_PT-BR — **Linha secreta**: linha 11 da coluna central, com os lutadores ocultos Adelheid, Chizuru e Kusanagi, selecionáveis por padrão; o Mukai fica fora da tela abaixo da Chizuru. Evitar: linha de chefes, linha oculta._

**Cursor Ring**:
The 11-column path the selection cursor follows on rows 0 and 1, through both Wings, both solo columns and the center, skipping empty cells.
_Avoid_: wrap, loop

_PT-BR — **Anel de cursor**: caminho de 11 colunas que o cursor de seleção percorre nas linhas 0 e 1, pelas duas asas, pelas duas colunas solo e pelo centro, pulando células vazias. Evitar: volta, laço._

### Sound / Som

**Native Audio Route** *(Route F)*:
The native PC audio path that plays an Imported Character's own voices and character-specific sound effects alongside the Base Game's stock sound output, without modifying the Base Game's sample memory or sound driver.
_Avoid_: external audio hack, custom sound driver, side-channel audio

_PT-BR — **Rota de áudio nativa** *(Rota F)*: o caminho nativo de áudio no PC que toca as vozes próprias e efeitos exclusivos de um personagem importado junto à saída de som original do jogo base, sem alterar a memória de amostras nem o driver de som do jogo base. Evitar: hack de áudio externo, driver de som customizado, áudio paralelo._

**Pending Voice**:
A character-specific voice of an Imported Character that SVC plays but that did not fit the free sound space, so the fighter stays without it until the space grows; it is recorded in a per-fighter register so the voice can be added later.
_Avoid_: missing voice, skipped sample

_PT-BR — **Voz pendente**: voz própria de um personagem importado que o SVC toca mas que não coube no espaço de som livre, então o lutador fica sem ela até o espaço crescer; fica anotada num registro por lutador para poder ser acrescentada depois. Evitar: voz faltando, amostra pulada._


### Import process / Processo de importação

**Import Stage**:
One slice of an Imported Character's journey into the Base Game, such as selection, idle stance or basic movement, done for every fighter of an Import Round before the next slice starts.
_Avoid_: phase, milestone, step

_PT-BR — **Etapa de importação**: um pedaço do caminho de um personagem importado para o jogo base, como seleção, postura parada ou movimentação básica, feito para todos os lutadores de uma rodada antes de começar o pedaço seguinte. Evitar: fase, marco, passo._

**Import Round**:
A group of three Imported Characters taken together through every Import Stage, so that what repeats across them can be told apart from what belongs to one fighter.
_Avoid_: batch, wave, sprint

_PT-BR — **Rodada de importação**: um grupo de três personagens importados levados juntos por todas as etapas, para separar o que se repete entre eles do que é de um só lutador. Evitar: lote, onda, sprint._

**Stage Playbook**:
What repeats in an Import Stage across fighters, kept as tools, the stage's tests and a written procedure, so that the next Import Round only runs it.
_Avoid_: recipe, template, pattern file

_PT-BR — **Roteiro da etapa**: o que se repete numa etapa entre os lutadores, guardado como ferramentas, os testes da etapa e um procedimento escrito, para a rodada seguinte só executá-lo. Evitar: receita, molde, arquivo de padrões._

**Approved Candidate**:
The playable build an agent last published for the Rehearsal shortcut and the owner accepted. Editor Candidates start from it, and the shortcut can always be returned to it.
_Avoid_: base build, current build, stable build

_PT-BR — **Candidato aprovado**: o build jogável que um agente publicou por último no atalho do Ensaio e o dono aceitou. Os candidatos do editor partem dele, e o atalho sempre pode voltar para ele. Evitar: build base, build atual, build estável._

**Editor Candidate**:
A playable build assembled by the Crop Adjuster from the Approved Candidate plus the owner's saved crops and colors, so the owner can play his edits without an agent.
_Avoid_: owner build, test build, preview build

_PT-BR — **Candidato do editor**: build jogável que o Ajustador de Recorte monta a partir do candidato aprovado com os recortes e as cores salvos pelo dono, para ele jogar as próprias edições sem precisar de um agente. Evitar: build do dono, build de teste, build de prévia._

**Fighter Declaration**:
What belongs to one Imported Character in an Import Stage and must be stated for that fighter alone, because no Stage Playbook can derive it.
_Avoid_: override, special case, per-fighter hack

_PT-BR — **Declaração do lutador**: o que é de um só personagem importado numa etapa e precisa ser dito só para ele, porque nenhum roteiro da etapa consegue deduzir. Evitar: exceção, caso especial, gambiarra por lutador._

**Shared Repertoire**:
The actions both games have, and the only ones an Imported Character's behaviour is compared on against SVC captures; anything exclusive to one game is checked on its own side.
_Avoid_: common moves, overlap

_PT-BR — **Repertório Comum**: as ações que os dois jogos têm, e as únicas em que o comportamento de um personagem importado é comparado com capturas do SVC; o que é exclusivo de um jogo é conferido só no seu lado. Evitar: golpes comuns, sobreposição._

**Name Alphabet**:
One glyph per letter in one of the Base Game's name fonts (the selection name label or the match HUD name plate), from which every Imported Character's name is spelt; a glyph the font lacks is drawn to match.
_Avoid_: borrowed letters, spliced plate, letter cutting

_PT-BR — **Alfabeto de nomes**: um glifo por letra numa das fontes de nome do jogo base (o nome da seleção ou a placa de nome do placar), com o qual se escreve o nome de todo personagem importado; o glifo que a fonte não tiver é desenhado no mesmo estilo. Evitar: letras emprestadas, placa costurada, recorte de letras._

**Template Fighter** *(Deprecated)*:
An obsolete paradigm (abandoned in ADR 0005) where an original KOF 2003 fighter's command lists, move scripts, own routines, hit data, and boxes were borrowed by an Imported Character while drawing the donor's art. Proved to produce compromised hybrid fighters (e.g. Ash-Guile). Replaced by template-free native C state machines.
_Avoid_: source fighter, base character, clone source

_PT-BR — **Lutador-molde** *(Descontinuado)*: paradigma obsoleto (abandonado na ADR 0005) no qual as listas de comandos, scripts de golpe, rotinas próprias, dados de acerto e caixas de um lutador original do KOF 2003 eram pegos emprestados por um personagem importado enquanto desenhava a arte do doador. Provou gerar lutadores híbridos e comprometidos (ex.: Ash-Guile). Substituído por máquinas de estado nativas em C sem molde. Evitar: lutador de origem, personagem base, origem do clone._

**Curated Tier**:
The focused roster of 4–8 iconic, high-impact fighters (beginning with Ryu) selected under ADR 0005 to receive full artisanal native C state engines, authentic VROM audio profiles, and genuine SROM art assets.
_Avoid_: partial roster, cut content

_PT-BR — **Elenco Curado**: o elenco focado de 4 a 8 lutadores icônicos de alto impacto (iniciando por Ryu) selecionado sob a ADR 0005 para receber motores de estado nativos em C completos e artesanais, perfis sonoros autênticos na VROM e ativos de arte genuínos na SROM. Evitar: elenco parcial, corte de conteúdo._

**Native Dispatch Hook**:
A custom C routine registered in the native player's dispatcher that intercepts a fighter routine address to run an Imported Character's own move, projectile, state, or physics logic directly in C instead of running a Template Fighter's or hand-patched 68000 routine.
_Avoid_: C patch, ROM hook, custom opcode

_PT-BR — **Gancho nativo de despacho**: uma rotina em C própria registrada no dispatcher do player nativo que intercepta um endereço de rotina de lutador para rodar a lógica própria de golpe, projétil, estado ou física de um personagem importado diretamente em C, em vez de rodar uma rotina 68000 de um lutador-molde ou remendada à mão. Evitar: patch em C, hook de ROM, opcode customizado._

### Release / Lançamento

**Preparer**:
The tool the project publishes. It checks the user's own game dumps and builds a Prepared Build on the user's machine, and nothing derived from the games leaves that machine.
_Avoid_: installer, patcher, game download

_PT-BR — **Preparador**: a ferramenta que o projeto publica. Ela confere os dumps dos jogos do próprio usuário e gera um build preparado na máquina dele, e nada derivado dos jogos sai dessa máquina. Evitar: instalador, patcher, download do jogo._

**Prepared Build**:
The playable game a Preparer generates from the user's own dumps and keeps on the user's machine. It is never published.
_Avoid_: release build, game package

_PT-BR — **Build preparado**: o jogo jogável que o preparador gera a partir dos dumps do próprio usuário e que fica na máquina dele. Nunca é publicado. Evitar: build de release, pacote do jogo._

**Known Limit**:
Something the Prepared Build does not do yet, listed in the README with what happens instead and the open ticket that covers it. Never something that freezes the game or leaves a fighter stuck.
_Avoid_: known issue, known bug, missing feature

_PT-BR — **Limite conhecido**: algo que o build preparado ainda não faz, listado no README com o que acontece no lugar e o ticket aberto que cobre isso. Nunca algo que trava o jogo ou deixa um lutador preso. Evitar: problema conhecido, bug conhecido, recurso faltando._
