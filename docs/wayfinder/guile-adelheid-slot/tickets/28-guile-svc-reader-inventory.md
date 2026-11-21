---
id: 28
title: "Inventory everything SVC reads by Guile's fighter ID"
label: wayfinder:research
mode: AFK
status: closed
assignee: claude-research
blocked_by: []
research:
---

## Question

Which data does SVC Chaos look up by Guile's fighter ID, and where? The Kyo
Rehearsal in KOF 2003 exposed five classes of ID-indexed data that the earlier
research had missed ([slot anatomy](../../../specs/first-svc-character-import/slot-anatomy.md)).
Export needs the same completeness on the SVC side. Without modifying SVC, use
MAME as the reading instrument: read watchpoints on the fighter object's ID and
on the team slot during creation, an intro and a scripted set of moves (walk,
normals, command normals, a throw given and received, specials, supers, Guard
Cancels); collect every reader routine; derive the tables from them; and map
each one to its KOF 2003 counterpart using the slot-anatomy kinds (ID tables,
command lists, command-to-action, per-opponent rows, frames, sound,
presentation, identity lists). Record addresses, sizes and counts only.

_PT-BR: quais dados o SVC Chaos busca pelo ID de lutador do Guile, e onde? O
Ensaio com o Kyo no KOF 2003 expôs cinco classes de dados indexados por ID que a
pesquisa anterior tinha deixado passar ([anatomia da vaga](../../../specs/first-svc-character-import/slot-anatomy.md)).
A exportação precisa da mesma completude do lado do SVC. Sem modificar o SVC,
usar o MAME como instrumento de leitura: watchpoints de leitura no ID do objeto
de lutador e na vaga da equipe durante a criação, uma intro e um conjunto de
golpes por roteiro (andar, normais, normais de comando, arremesso aplicado e
recebido, especiais, supers, Guard Cancels); reunir toda rotina leitora; achar as
tabelas a partir delas; e associar cada uma à equivalente no KOF 2003 pelos tipos
da anatomia da vaga (tabelas por ID, listas de comandos, comando → ação, linhas
por adversário, quadros, som, apresentação, listas de identidade). Registrar só
endereços, tamanhos e contagens._

## Progress, 2026-11-20

Started on the owner's instruction. Two results, one of them the question's first missing piece.

**The fighter object's ID field is found, and Guile's SVC ID with it.** An SVC fighter object starts at `$10A100` (the second at `$10A380`) and holds the fighter ID as a byte at **`+$71`**, with copies at **`+$77`** and **`+$1D6`**; the same three offsets also appear doubled at `+$181` (the ID times two, i.e. a word offset into a table). Guile is ID **`$13`**. Method: `tools/kof2003/match/svc_id_readers.lua` dumps `$300` bytes of both objects at chosen frames while a recorded session plays back; two recorded sessions were compared (`session-150700`, `session-152733`), both with Guile as player 1 and a different opponent each. Of the 26 object bytes that are constant through a match and differ between the two fighters, only these three carry the same value for Guile in both sessions while following the opponent in player 2. This is the SVC counterpart of KOF 2003's word at `+$1E` with its copy at `+$19F` ([slot anatomy](../../../specs/first-svc-character-import/slot-anatomy.md) §1).

**The instrument the ticket assumed does not work, and that is worth knowing before the next attempt.** MAME memory taps on work RAM see nothing: over a whole recorded match the only reads of those three offsets were the BIOS memory test at boot, from BIOS code. Debugger watchpoints (`-debug -debugger none`) are accepted but their `printf` output has nowhere to go with no debugger console. So "put a read watchpoint on the ID and collect the readers" cannot be done as written. The routes left, in the order they look cheapest: disassemble the decrypted SVC program (`private/work/decryption-mame/results/svc-learned-maincpu.bin`, verified against MAME's own export) through the debugger's `dasm` into files under `private/`, and search statically for the `(d16,An)` displacements `$0071`, `$0077` and `$01D6`, the way the KOF 2003 research read code; or build an SVC native player from `svc-port`, which gives commented C like KOF 2003's, at the cost of a port.

Nothing else of the question is answered yet: the readers, the tables, their sizes and counts, and the mapping to the slot-anatomy kinds are all still open.

_PT-BR: **o campo de ID do objeto de lutador foi achado, e com ele o ID do Guile no SVC.** O objeto começa em `$10A100` (o segundo em `$10A380`) e guarda o ID como byte em **`+$71`**, com cópias em **`+$77`** e **`+$1D6`**; os mesmos três aparecem dobrados em `+$181` (o ID vezes dois, deslocamento de palavra numa tabela). O Guile é o ID **`$13`**. Método: o `svc_id_readers.lua` despeja `$300` bytes dos dois objetos em quadros escolhidos enquanto uma sessão gravada é repetida; duas sessões foram comparadas, as duas com o Guile no jogador 1 e um adversário diferente em cada. Dos 26 bytes do objeto que ficam constantes durante a luta e diferem entre os dois lutadores, só esses três carregam o mesmo valor para o Guile nas duas sessões enquanto acompanham o adversário no jogador 2. É o equivalente, no SVC, à palavra em `+$1E` com cópia em `+$19F` do KOF 2003._

_**O instrumento que o ticket supunha não funciona, e isso vale saber antes da próxima tentativa.** Os taps de memória do MAME não veem leitura de RAM: numa luta gravada inteira, as únicas leituras desses três deslocamentos foram o teste de memória da BIOS no boot. Watchpoints do depurador são aceitos, mas o `printf` deles não tem para onde ir sem console. Então "pôr watchpoint de leitura no ID e reunir os leitores" não dá para fazer como está escrito. As rotas que sobram, da mais barata para a mais cara: desmontar o programa decifrado do SVC pelo `dasm` do depurador para arquivos em `private/` e procurar estaticamente os deslocamentos `$0071`, `$0077` e `$01D6`, como a pesquisa do KOF 2003 leu código; ou construir um player nativo do SVC a partir do `svc-port`, que dá C comentado como o do KOF 2003, ao custo de um porte._

_Nada mais da pergunta está respondido: os leitores, as tabelas, tamanhos e contagens e o mapeamento aos tipos da anatomia da vaga seguem em aberto._

## Progress, 2026-11-20 (static route)

Took the route the first note left: reading the decrypted program instead of the MAME taps. Detail and addresses in the [research note](../../../specs/first-svc-character-import/research-svc-id-readers.md); the tool is `tools/kof2003/match/svc_id_static.py` (tests in `match/tests`), output in `private/work/svc-readers/`.

**Done.** The fighter ID's writer and its readers are inventoried. Creation copies the ID from the team data (`$10AC24` P1, `$10AC48` P2, ID at `+$0C+member`) into `+$71`, maps it into `+$1D6` through a 38-byte table at `$17ED6`, and stores ID×2, ×4, ×8, ×16 at `+$180`–`+$186`. The same routine (`$17CC0`–`$17E3C`) copies one row per ID from **13 ROM tables of 36 rows** (row sizes 1 to 64 bytes; Guile's rows are `base + $13 × row`, listed in the note) plus a per-opponent row (`$0AB92A`, `$A8` bytes per fighter). Read on every use: a 36-entry dispatch whose entries are all one routine, a flag table and a bit set (`$0A65BA`, `$0A65DE`), distance matrices (`$232800`, three variants of 36 × 36 × 4 bytes), 4 KiB per fighter at `$201000`, and six small tables through the premultiplied words. The roster is 36 IDs (`$00`–`$23`); 31 identity tests compare against 12 different IDs and **none against Guile's `$13`**.

**Corrections to the first note.** Nothing in the code reads an ID back from `+$77` (the sites on it are input handling, and it is saved with `+$71` in a 16-byte block), so the "copy at `+$77`" is unconfirmed, not disproved; the "ID doubled at `+$181`" is the low byte of the word at `+$180`. The program file is stored with each 16-bit word byte-swapped, and its code ends at `$07FFFF`.

**Still open (so the ticket stays open).** Who reads the copied rows and what the `$15D2E` blocks are; command lists and command → action tables (not located); frames and palettes by ID; sound by ID (research 26 and 30 hold the table, not the reader); the selection, intro and victory screens' reads of the team data. Run-time confirmation is not possible with MAME's taps; the SVC native player from `svc-port` would give it.

_PT-BR: **Feito.** Escrita e leitores do ID de lutador inventariados, pela rota de ler o programa decifrado. A criação copia o ID da equipe (`$10AC24` J1, `$10AC48` J2, ID em `+$0C+membro`) para `+$71`, mapeia para `+$1D6` por uma tabela de 38 bytes em `$17ED6` e guarda ID×2, ×4, ×8 e ×16 em `+$180`–`+$186`. A mesma rotina (`$17CC0`–`$17E3C`) copia uma linha por ID de **13 tabelas da ROM de 36 linhas** (linhas de 1 a 64 bytes; as linhas do Guile são `base + $13 × linha`, listadas na nota) e uma linha por adversário (`$0AB92A`, `$A8` bytes por lutador). Lidas a cada uso: um despacho de 36 entradas todas iguais, uma tabela de marcas e um conjunto de bits (`$0A65BA`, `$0A65DE`), matrizes de distância (`$232800`, três variantes de 36 × 36 × 4 bytes), 4 KiB por lutador em `$201000` e seis tabelas pequenas pelas words pré-multiplicadas. O elenco tem 36 IDs (`$00`–`$23`); 31 testes de identidade comparam com 12 IDs e **nenhum com o `$13` do Guile**._

_**Correções à primeira nota.** Nada no código lê um ID de volta em `+$77` (os pontos nele tratam entrada de controle e ele é salvo junto com `+$71` num bloco de 16 bytes), então a "cópia em `+$77`" fica não confirmada, não refutada; o "ID dobrado em `+$181`" é o byte baixo da word `+$180`. O arquivo do programa guarda cada word de 16 bits com os bytes trocados e o código termina em `$07FFFF`._

_**Ainda em aberto (o ticket continua aberto).** Quem lê as linhas copiadas e o que são os blocos de `$15D2E`; listas de comandos e comando → ação (não localizadas); quadros e paletas por ID; som por ID (as pesquisas 26 e 30 têm a tabela, não o leitor); as leituras da vaga da equipe pelas telas de seleção, intro e vitória. Confirmar em execução não dá com os taps do MAME; o player nativo do SVC a partir do `svc-port` daria._

## Progress, 2026-11-20 (readers of the copied rows, frames, sound, team slot)

Took the five items the last note left open, with the same tool (`svc_id_static.py`, now with `--through` to follow a pointer to its uses, `--lookup` to list row-picking calls, and `--also` for more offsets). Sections 2.4–2.8 of the [research note](../../../specs/first-svc-character-import/research-svc-id-readers.md) hold the addresses; only addresses, sizes and counts are recorded.

**The copied rows.** They sit in a data block whose address is in the fighter object at `+$1A6` (`$10CE60` P1, `$10D024` P2). Following it from the 111 loads finds 136 uses in 106 routines; 31 of them, in 4 routines, reach the rows: two rescale or refresh the first four rows (`$01CD58`, `$01CE00`), one reads a value per attack index from the **opponent's** block (`$019FD4`), and three small groups use the recovery step and interval of two gauges (`$01A21C`–`$01A2A0`). The other 105 are flags kept in the block, not data by ID. Three rows (`$00C`, `$010`, `$128`) were not found read. The 4 KiB blocks at `$201000` are decision data for the computer opponent.

**Frames and palettes.** Two routines (`$025C70`, `$025C86`) pick a frame record from a table by the mapped ID (or the opponent's); 197 calls name **195 tables of 36 rows**, one per action, so Guile's record in each is `table + $13 × size` (list in `private/`). What a record holds was not read. The palette number is `ID × $80 + colour × $10` plus a mode offset, passed to the copy routines `$003D6C`/`$0040BA`; where those get the colours was not traced.

**Sound.** Four readers pick a sound number by a per-fighter word (`$01C81C`, `$01C828`, `$0298BA`, `$026D46`); all choose shared numbers from the global table, so nothing is a reader by `$13`.

**Selection, intro, victory.** Only creation (`$017E44`) reads the team slot's ID, colour and member index; the selection flow reads the phase byte and counters. Intro and victory use the fighter object's ID (an inference from the code reached statically, not a run).

**Commands.** No table indexed by the fighter ID holds command lists or maps a command to an action. Command evaluation is probably shared code; that is also an inference.

**Corrections.** The first note's row for `$01C81C` and `$0298CC`–`$0298E8` ("tables not resolved") is now explained: they are sound tables (2.6). The purpose of the `$15D2E` blocks, left open before, is the computer opponent's decision data. Every number comes from the Windows capstone build (110,134 instructions); the Linux build decodes the same file differently and was not used.

**Still open (so the ticket stays open).** Run-time confirmation of the two inferences (MAME cannot; the SVC native player from `svc-port` could); the three unread rows; what the frame records and the palette source hold; the callees of the team slot's address that were not read.

_PT-BR: peguei os cinco itens que a última nota deixou em aberto, com a mesma ferramenta (`svc_id_static.py`, agora com `--through` para seguir um ponteiro até os usos, `--lookup` para listar as chamadas que escolhem linha e `--also` para mais deslocamentos). As seções 2.4–2.8 da nota de pesquisa guardam os endereços; só endereços, tamanhos e contagens são registrados._

_**As linhas copiadas.** Ficam num bloco de dados cujo endereço está no objeto do lutador em `+$1A6` (`$10CE60` no J1, `$10D024` no J2). Seguir o ponteiro a partir das 111 cargas acha 136 usos em 106 rotinas; 31 deles, em 4 rotinas, chegam às linhas: duas reescalam ou renovam as quatro primeiras linhas (`$01CD58`, `$01CE00`), uma lê um valor por índice de ataque do bloco do **adversário** (`$019FD4`) e três grupos pequenos usam o passo e o intervalo de recuperação de dois medidores (`$01A21C`–`$01A2A0`). Os outros 105 são marcas guardadas no bloco, não dado por ID. Três linhas (`$00C`, `$010`, `$128`) não se mostraram lidas. Os blocos de 4 KiB em `$201000` são dados de decisão do adversário controlado pelo computador._

_**Quadros e paletas.** Duas rotinas (`$025C70`, `$025C86`) escolhem um registro de quadro numa tabela pelo ID mapeado (ou o do adversário); 197 chamadas citam **195 tabelas de 36 linhas**, uma por ação, então o registro do Guile em cada uma é `tabela + $13 × tamanho` (lista em `private/`). O que um registro guarda não foi lido. O número da paleta é `ID × $80 + cor × $10` mais um deslocamento de modo, passado às rotinas de cópia `$003D6C`/`$0040BA`; de onde elas tiram as cores não foi rastreado._

_**Som.** Quatro leitores escolhem um número de som por uma word por lutador (`$01C81C`, `$01C828`, `$0298BA`, `$026D46`); todos escolhem números compartilhados da tabela global, então nenhum é leitor pelo `$13`._

_**Seleção, intro e vitória.** Só a criação (`$017E44`) lê ID, cor e índice de membro da vaga da equipe; o fluxo da seleção lê o byte de fase e contadores. Intro e vitória usam o ID do objeto do lutador (inferência do código alcançado estaticamente, não uma execução)._

_**Comandos.** Nenhuma tabela indexada pelo ID do lutador guarda listas de comandos ou liga comando a ação. A avaliação de comandos provavelmente é código compartilhado; isso também é inferência._

_**Correções.** A linha de `$01C81C` e `$0298CC`–`$0298E8` da primeira nota ("tabelas não resolvidas") agora está explicada: são tabelas de som (2.6). A finalidade dos blocos de `$15D2E`, deixada em aberto antes, é dado de decisão do adversário controlado pelo computador. Todo número vem do capstone do Windows (110.134 instruções); a versão Linux decodifica o mesmo arquivo de outro jeito e não foi usada._

_**Ainda em aberto (o ticket continua aberto).** Confirmar em execução as duas inferências (o MAME não faz; o player nativo do SVC a partir do `svc-port` poderia); as três linhas não lidas; o que os registros de quadro e a origem das paletas guardam; os destinos de chamada com o endereço da vaga da equipe que não foram lidos._

## Progress, 2026-11-20 (palette source, what the frame rows hold)

Took the two items the last note left open, with `svc_id_static.py` run under the Windows capstone 5.0.9 (a venv
under `private/work/venv-capstone509`, from the wheel in `private/work/wheels`; the run reproduces 110,134
instructions, 197 lookup calls and 195 tables). New mode `--records 0x13 --lookup 0x25c70,0x25c86`; details and
addresses in section 2.9 of the [research note](../../../specs/first-svc-character-import/research-svc-id-readers.md).

**Palettes: the source is traced.** `$003D6C`/`$0040BA` switch the cartridge's bank window (`n = 3`, restored to
`n = 2`) and read palette `number` at file offset `$562538 + number × $20`: a header word equal to the number, then 15
colours. The number is `ID × $80 + colour × $10 + mode + $100` (`$0034F6`, `$003532`) or `ID × $40 + $1300` (`$0034DC`).
Every one of the 2,304 fighter palettes and 288 portrait palettes starts with its own number, which is the check on the
bank rule. Guile's sets are at `$577538 + $200 × set` (8 sets of 8 palettes; the two of ticket 05 are sets 0 and 1) and
his portrait set at `$591D38`; 52 of his 72 palettes have varied colours and 20 are uniform (one colour repeated), which
is common (28 of the 36 fighters have some), so they read as unused slots.

**Frame rows: what they hold, and a correction.** A row is a byte script: 6-byte sprite entries (tile number and
attribute), 6-byte boxes or commands opened by `$FD`/`$FB`/`$FA`, and 2-byte markers. Of the 195 tables only **8** are
per-ID pointer tables over all 36 rows (Guile's row is distinct in each), 10 more hold pointers for part of the IDs, 1 is
self-contained records, and **176 are windows into a contiguous script**: no table has every row ending on a unit
boundary. For those, `table + $13 × size` is where Guile's script begins, not an isolated record, and its length is not
`size`. So "195 tables of 36 rows, one per action" in the last note overstates how many are per-ID record tables. The
grammar is read off the data (59% of the 6,336 row starts are a valid unit, against about 4% for random bytes); the
routine that runs the scripts was not located.

**Still open (so the ticket stays open).** What runs the frame scripts and what it does with the row size; how long Guile's
script is in each table; the 41% of row starts that are not a valid unit (the count of "windows" is a residual that depends
on that grammar); run-time confirmation of the two inferences of the last note; the three unread rows; the
callees of the team slot's address that were not read.

_PT-BR: peguei os dois itens que a última nota deixou em aberto, com o `svc_id_static.py` rodando no capstone 5.0.9 do
Windows (um venv em `private/work/venv-capstone509`, a partir do wheel em `private/work/wheels`; a execução reproduz
110.134 instruções, 197 chamadas de busca e 195 tabelas). Modo novo `--records 0x13 --lookup 0x25c70,0x25c86`; detalhes e
endereços na seção 2.9 da [nota de pesquisa](../../../specs/first-svc-character-import/research-svc-id-readers.md)._

_**Paletas: a origem está rastreada.** `$003D6C`/`$0040BA` trocam a janela de banco do cartucho (`n = 3`, restaurado para
`n = 2`) e leem a paleta `número` no arquivo em `$562538 + número × $20`: uma word de cabeçalho igual ao número e 15 cores.
O número é `ID × $80 + cor × $10 + modo + $100` (`$0034F6`, `$003532`) ou `ID × $40 + $1300` (`$0034DC`). Todas as 2.304
paletas de lutador e as 288 de retrato começam com o próprio número, que é a conferência da regra do banco. Os conjuntos
do Guile ficam em `$577538 + $200 × conjunto` (8 conjuntos de 8 paletas; os dois do ticket 05 são os conjuntos 0 e 1) e o
conjunto de retrato em `$591D38`; 52 das 72 paletas dele têm cores variadas e 20 são uniformes (uma cor repetida), o que
é comum (28 dos 36 lutadores têm), então parecem vagas não usadas._

_**Linhas de quadro: o que guardam, e uma correção.** Uma linha é um script de bytes: entradas de sprite de 6 bytes (número
de tile e atributo), caixas ou comandos de 6 bytes abertos por `$FD`/`$FB`/`$FA` e marcas de 2 bytes. Das 195 tabelas só
**8** são de ponteiros por ID nas 36 linhas (a linha do Guile é distinta em cada), 10 têm ponteiros para parte dos IDs, 1 é
de registros isolados e **176 são janelas num script contíguo**: nenhuma tabela tem todas as linhas terminando em fronteira
de unidade. Nelas, `tabela + $13 × tamanho` é onde o script do Guile começa, não um registro isolado, e o comprimento dele
não é `tamanho`. Então "195 tabelas de 36 linhas, uma por ação", da nota anterior, exagera quantas são tabelas de registro
por ID. A gramática foi lida dos dados (59% dos 6.336 começos de linha são uma unidade válida, contra cerca de 4% de bytes
ao acaso); a rotina que roda os scripts não foi localizada._

_**Ainda em aberto (o ticket continua aberto).** O que roda os scripts de quadro e o que faz com o tamanho da linha; quanto
mede o script do Guile em cada tabela; os 41% de começos de linha que não são uma unidade válida (a contagem de "janelas"
é um resíduo que depende dessa gramática); a confirmação em execução das duas inferências da última nota; as três
linhas não lidas; os destinos de chamada com o endereço da vaga da equipe que não foram lidos._

## Progress, 2026-11-20 (who reads the frame pointer)

Took the three items the last note left open (what runs the frame scripts, how long Guile's script is in each
table, whether the "windows" are windows), with `svc_id_static.py` under the Windows capstone 5.0.9 (110,134
instructions, 197 lookup calls and 195 tables, as before). `--records` now writes `hold-tables.tsv` in place of
`frame-tables.tsv`; details in section 2.10 of the [research note](../../../specs/first-svc-character-import/research-svc-id-readers.md).

**The reader is found, and it reads another bank.** 196 of the 197 calls are followed in the same fighter state by a
call to a routine that reads `+$C2` every frame: `$026E96` (172 calls), `$026EFE` (20) or `$040F4E` (4), found by the
tool's walk (`runner_after`, which follows the continuation a state stores in `(a4)`); for the last call the walk ends at
the routine's return. They select bank `n = 0`, which maps the window onto the file at
the same address, and read one 4-byte record per frame of the animation that drives the move (the opponent's frame
number with `$026E96`): x and y offsets, a 9-bit animation number put in the posed fighter's `+$72`, and 7 flag bits
(bit 6 ends it). None reads `+$C6`. The row is picked by the ID of the fighter being posed, so each table is a **throw
or hold** and each row is how one fighter it catches is placed and shown. That reading of who is posed is an inference
from the code; the format is checked by the data (six flag values and 89 animation numbers in 58,680 records at
`n = 0`, against 123 and 512 at `n = 2`).

**The "windows" are not windows, and 2.9's frame rows are withdrawn.** The last note read the tables at `n = 2`; under
the reader's bank every row is a whole number of records (every size is a multiple of 4). The script grammar, the
pointer/records/windows split and the 41% of invalid row starts described bytes at file `$45xxxx`, not these tables.
The tool's script grammar is replaced by the record reader.

**Guile's measure.** His row in each table is `size` bytes at `table + $13 × size` (the runners do not check its end): 6,520 bytes, 1,630 records,
1 to 46 per table; 154 rows close with the end flag, 143 differ from every other fighter's, 39 are fighter `$00`'s
bytes. 8 more tables, from a list at `$05BB7E` read by the call at `$05B99E`, add 360 bytes; 24 gaps between the
tables (56,880 bytes) hold the same format and are not yet tied to readers.

**Still open (so the ticket stays open).** What `+$C6` is for; the 24 gaps; flag bits 0 and 1; a fighter's own
animations (`+$72` through `$007146`, not indexed by these lookups) and whether any of that is chosen by the fighter ID;
the run-time confirmations, the three unread rows and the team slot's callees left by the earlier notes.

_PT-BR: peguei os três itens que a última nota deixou em aberto (o que roda os scripts de quadro, quanto mede o script do
Guile em cada tabela, se as "janelas" são janelas), com o `svc_id_static.py` no capstone 5.0.9 do Windows (110.134
instruções, 197 chamadas de busca e 195 tabelas, como antes). O `--records` agora escreve `hold-tables.tsv` no lugar de
`frame-tables.tsv`; detalhes na seção 2.10 da [nota de pesquisa](../../../specs/first-svc-character-import/research-svc-id-readers.md)._

_**O leitor foi achado, e ele lê outro banco.** 196 das 197 chamadas são seguidas, no mesmo estado do lutador, por uma
chamada a uma rotina que lê `+$C2` a cada quadro: `$026E96` (172 chamadas), `$026EFE` (20) ou `$040F4E` (4), achadas pelo percurso da ferramenta (`runner_after`, que
segue a continuação que um estado guarda em `(a4)`); para a última chamada o percurso termina no retorno da rotina. Elas selecionam o banco `n = 0`, que mapeia a janela no
próprio arquivo no mesmo endereço, e leem um registro de 4 bytes por quadro da animação que conduz o golpe (o número de
quadro do adversário, no `$026E96`): deslocamentos x e y, um número de animação de 9 bits posto no `+$72` do lutador
posicionado e 7 bits de marcas (o bit 6 encerra). Nenhuma lê `+$C6`. A linha é escolhida pelo ID do lutador posicionado,
então cada tabela é um **arremesso ou agarrão** e cada linha é como um lutador que ele pega é posicionado e mostrado. Essa
leitura de quem é posicionado é inferência do código; o formato é conferido pelos dados (seis valores de marca e 89
números de animação em 58.680 registros com `n = 0`, contra 123 e 512 com `n = 2`)._

_**As "janelas" não são janelas, e as linhas de quadro do 2.9 ficam retiradas.** A última nota leu as tabelas com
`n = 2`; no banco do leitor toda linha é um número inteiro de registros (todo tamanho é múltiplo de 4). A gramática de
script, a divisão ponteiros/registros/janelas e os 41% de começos de linha inválidos descreviam bytes do arquivo em
`$45xxxx`, não estas tabelas. A gramática de script da ferramenta foi trocada pelo leitor de registros._

_**A medida do Guile.** A linha dele em cada tabela mede `tamanho` bytes em `tabela + $13 × tamanho` (os executores não conferem o fim): 6.520
bytes, 1.630 registros, de 1 a 46 por tabela; 154 linhas fecham com a marca de fim, 143 diferem das de todos os outros
lutadores, 39 são os bytes do lutador `$00`. Mais 8 tabelas, de uma lista em `$05BB7E` lida pela chamada em `$05B99E`,
somam 360 bytes; 24 vãos entre as tabelas (56.880 bytes) têm o mesmo formato e ainda não estão ligados a leitores._

_**Ainda em aberto (o ticket continua aberto).** Para que serve o `+$C6`; os 24 vãos; os bits 0 e 1 das marcas; as
animações do próprio lutador (`+$72` pela `$007146`, que essas buscas não indexam) e se algo disso é escolhido pelo ID do
lutador; as confirmações em execução, as três linhas não lidas e os destinos de chamada da vaga da equipe deixados pelas
notas anteriores._

## Progress, 2026-11-20 (run-time check with watchpoints)

On the owner's suggestion, made the run-time instrument the ticket first asked for. MAME's debugger watchpoints do
see the game read work RAM; the first attempt only lacked a way to read their output. `svc_id_readers.lua` gained a
watch mode (`ID_WATCH`, `ID_WATCH_FROM`) that reads the debugger console back every frame, and `mame_run.py --debug`
starts MAME with `-debug -debugger none`. Details in section 2.11 of the
[research note](../../../specs/first-svc-character-import/research-svc-id-readers.md).

Run on the two recorded sessions with Guile as player 1, it caught four holds. In each, only `$026F98` (called by
`$026E96`) read the posed fighter's `+$C2` once per frame, and the tables were the ones the static directory lists
(rows `$13` for Guile twice, `$14` for Dhalsim twice). Captures at those moments show the posed fighter as the one
caught, which settles the last note's inference for these four. They also give Dhalsim's SVC ID, `$14`. Nothing read
`+$C6` during any hold: the lookup writes the row size and another state overwrites it afterwards.

**Still open (so the ticket stays open).** The 24 gaps between the tables; flag bits 0 and 1; a fighter's own
animations through `$007146`; the run-time checks of the intro, victory and command inferences (the watch mode can do
them with sessions that cover those moments); the three unread rows and the team slot's callees.

_PT-BR: por sugestão do dono, fiz o instrumento em execução que o ticket pedia no começo. Os watchpoints do depurador do
MAME veem, sim, o jogo ler a RAM; faltava à primeira tentativa um jeito de ler o que eles escrevem. O `svc_id_readers.lua`
ganhou um modo de vigia (`ID_WATCH`, `ID_WATCH_FROM`) que lê o console do depurador a cada quadro, e o `mame_run.py
--debug` abre o MAME com `-debug -debugger none`. Detalhes na seção 2.11 da
[nota de pesquisa](../../../specs/first-svc-character-import/research-svc-id-readers.md)._

_Rodado nas duas sessões gravadas com o Guile no jogador 1, pegou quatro agarrões. Em cada um, só a `$026F98` (chamada
pela `$026E96`) leu o `+$C2` do lutador posicionado, uma vez por quadro, e as tabelas eram as que o diretório estático
lista (linha `$13` do Guile duas vezes, `$14` do Dhalsim duas vezes). Capturas nesses momentos mostram o lutador
posicionado como o agarrado, o que resolve a inferência da última nota para esses quatro. Elas também dão o ID do
Dhalsim no SVC, `$14`. Nada leu o `+$C6` durante nenhum agarrão: a busca grava o tamanho da linha e outro estado o
sobrescreve depois._

_**Ainda em aberto (o ticket continua aberto).** Os 24 vãos entre as tabelas; os bits 0 e 1 das marcas; as animações
do próprio lutador pela `$007146`; as conferências em execução das inferências de intro, vitória e comandos (o modo de
vigia faz isso com sessões que passem por esses momentos); as três linhas não lidas e os destinos de chamada da vaga da
equipe._

## Handoff, 2026-11-20 (where the ticket stands)

**Found and corrected today.** (1) The frame pointer (`+$C2`, set by `$025C70`/`$025C86`) names **hold tables**: 4-byte
records per frame, read under bank `n = 0` by `$026E96`/`$026EFE`/`$040F4E`, one row per fighter caught; section 2.9's
"frame scripts" and "windows" came from reading bank `n = 2` and are withdrawn (research 2.10). (2) Guile's rows: 6,520
bytes, 1,630 records over 195 tables. (3) MAME watchpoints do work through the debugger console; the watch mode of
`svc_id_readers.lua` confirmed four holds and that `+$C6` is never read during a hold (research 2.11). (4) Dhalsim is
SVC ID `$14`.

**Next: one short recording (about 8 actions, not the 46 of ticket 33).** Guile as player 1, recorded with MAME's
`-record` from coin and start, without skipping anything: pick Guile and a colour; let the intro play; one command
normal; Sonic Boom and Somersault Kick; one super; one Guard Cancel; a throw given and a throw received (forward and
back if possible); win the match and let the victory screen and quote play. Then replay it with
`mame_run.py --playback … --debug --lua match\svc_id_readers.lua` and `ID_WATCH` on `+$71`, `+$1D6`, `+$180`–`+$186`
and the team slot, to check the inferences of research §4 (intro and victory read the object's ID; commands are shared).

**Still open.** The 24 gaps between hold tables (56,880 bytes); flag bits 0 and 1; a fighter's own animations
(`+$72` through `$007146`); the three unread data-block rows; the team slot's callees.

_PT-BR: **Achado e corrigido hoje.** (1) O ponteiro de quadro (`+$C2`, gravado por `$025C70`/`$025C86`) nomeia **tabelas
de agarrão**: registros de 4 bytes por quadro, lidos no banco `n = 0` por `$026E96`/`$026EFE`/`$040F4E`, uma linha por
lutador agarrado; os "scripts de quadro" e as "janelas" do 2.9 vieram da leitura no banco `n = 2` e foram retirados
(pesquisa 2.10). (2) Linhas do Guile: 6.520 bytes, 1.630 registros em 195 tabelas. (3) Os watchpoints do MAME funcionam
pelo console do depurador; o modo de vigia do `svc_id_readers.lua` confirmou quatro agarrões e que o `+$C6` nunca é
lido durante um agarrão (pesquisa 2.11). (4) O Dhalsim é o ID `$14` no SVC._

_**Próximo: uma gravação curta (cerca de 8 ações, não as 46 do ticket 33).** Guile no jogador 1, gravado com o
`-record` do MAME desde a ficha e o start, sem pular nada: escolher o Guile e uma cor; deixar a intro rodar; um normal
de comando; Sonic Boom e Somersault Kick; um super; um Guard Cancel; um arremesso aplicado e um recebido (para frente e
para trás, se der); vencer a luta e deixar a tela de vitória e a frase rodarem. Depois repetir a gravação com
`mame_run.py --playback … --debug --lua match\svc_id_readers.lua` e `ID_WATCH` em `+$71`, `+$1D6`, `+$180`–`+$186` e na
vaga da equipe, para conferir as inferências do item 4 da pesquisa (intro e vitória leem o ID do objeto; comandos são
compartilhados)._

_**Ainda em aberto.** Os 24 vãos entre as tabelas de agarrão (56.880 bytes); os bits 0 e 1 das marcas; as animações do
próprio lutador (`+$72` pela `$007146`); as três linhas do bloco de dados não lidas; os destinos de chamada da vaga da
equipe._

## Progress, 2026-11-20 (recording helper)

On the owner's request, recordings no longer depend on the computer opponent. `Start-SvcRecording.ps1` (shortcut
`Gravar-SVC.cmd`) records with both players on the keyboard (`manual-p1p2.cfg`: P2 on the arrows, buttons Num / * 8 9,
start 2) and `match/svc_p2_bot.lua`, which keeps P2 standing, jumping, crouching or blocking on a key and gives P1 an
infinite super (power gauge `+$E8` held at `$6300`) or the Exceed held available (health `+$138` at `$70`, half of `$E0`,
and the data-block word `+$1BA` at `$258`, the two conditions read at `$01CBA0`). The P1 switches write memory, which
`-record` does not keep; the helper logs them in the session's `bot.tsv` and `mame_run.py --helper` replays them, which
a check showed gives a playback identical to the recording in memory (and a different one without it).

_PT-BR: a pedido do dono, as gravações deixam de depender do adversário do computador. O `Start-SvcRecording.ps1` (atalho
`Gravar-SVC.cmd`) grava com os dois jogadores no teclado (`manual-p1p2.cfg`: P2 nas setas, botões Num / * 8 9, start 2) e o
`match/svc_p2_bot.lua`, que mantém o P2 parado, pulando, agachado ou defendendo por tecla e dá ao P1 super infinito
(barra `+$E8` em `$6300`) ou o Exceed sempre disponível (vida `+$138` em `$70`, metade de `$E0`, e a word `+$1BA` do bloco
de dados em `$258`, as duas condições lidas em `$01CBA0`). As chaves do P1 escrevem na memória, o que o `-record` não
guarda; o ajudante as anota no `bot.tsv` da sessão e o `mame_run.py --helper` as refaz, o que deu, na conferência, uma
reprodução idêntica à gravação na memória (e diferente sem ele)._

**Capture list.** The helper now walks a list of steps (`match/svc-guile-capture.tsv`): Num 0 next, Num . back. Each step
shows on screen with the next one and sets P2's mode and the switches, including `T`, which holds P2's health full, and
the bot.tsv marks the frame where each step starts. The list joins what this ticket still needs (intro, command moves,
supers, Exceed, Guard Cancel, throws given and received, victory) with what [33](33-confirm-voice-roles-in-mame.md) left
unsettled or unobserved: the Spin Back Knuckle voice (+4), the possible second round-win line (+11), launch and
knockdown hurt (+28 to +31), being thrown by P2, Guile's knockout by ear, a won match and time over.

_PT-BR: **Roteiro de captura.** O ajudante agora percorre uma lista de passos (`match/svc-guile-capture.tsv`): Num 0
avança, Num . volta. Cada passo aparece na tela junto com o seguinte e ajusta o modo do P2 e as chaves, incluindo a `T`,
que mantém a vida do P2 cheia, e o bot.tsv marca o quadro em que cada passo começa. A lista junta o que este ticket ainda
precisa (intro, golpes de comando, supers, Exceed, Guard Cancel, arremessos aplicados e recebidos, vitória) com o que o
[33](33-confirm-voice-roles-in-mame.md) deixou sem resolver ou sem observar: a voz do Spin Back Knuckle (+4), a possível
segunda frase de vitória de round (+11), as vozes de lançado e derrubado (+28 a +31), o arremesso recebido do P2, o
nocaute do Guile de ouvido, uma luta vencida e o tempo esgotado._

**Round timer.** The timer is the BCD byte `$10AC14` (60 at a round's start, one count about every 70 frames; the HUD
copies it to `$101032`). The helper's switch `R` holds it at 60; the capture list keeps it on except in the time-over
step. A check in a real fight found the helper's data-block pointer address wrong (`$10A1A6` instead of `$10A100 + $1A6 =
$10A2A6`), so the Exceed, P2-health and timer switches wrote nothing during a fight until the fix; after it, a replay
held P1's health at `$70`, P2's at `$E0`, the gauge at `$6300`, the Exceed word at `$258` and the timer at 60.

_PT-BR: **Relógio do round.** O relógio é o byte BCD `$10AC14` (60 no começo do round, uma contagem a cada cerca de 70
quadros; a HUD o copia para `$101032`). A chave `R` do ajudante o segura em 60; o roteiro a deixa ligada, menos no passo do
tempo esgotado. Uma conferência numa luta de verdade achou errado o endereço do ponteiro do bloco de dados no ajudante
(`$10A1A6` em vez de `$10A100 + $1A6 = $10A2A6`), então as chaves de Exceed, vida do P2 e relógio não escreviam nada
durante a luta até a correção; depois dela, uma reprodução segurou a vida do P1 em `$70`, a do P2 em `$E0`, a barra em
`$6300`, a marca do Exceed em `$258` e o relógio em 60._

## Progress, 2026-11-21 (the owner's helper-driven recording)

The owner recorded `session-001826` with the helper and the capture list; the replay with `--helper` matches it (Exceed,
throws and the end screens fall in their steps). Two results, details in section 2.12 of the
[research note](../../../specs/first-svc-character-import/research-svc-id-readers.md) and in
[33](33-confirm-voice-roles-in-mame.md) (voices):

- **The static inventory missed a class of readers**: code that reads the fighter ID through the RAM base (`$2170(a5)` is
  P1's `+$70`, `$23F0(a5)` P2's). The watch caught 9 such readers; the static sweep with those offsets finds 14 uses,
  among them **five 36-entry word tables at `$1DF74`–`$1E0DB` indexed by the ID** and two more identity tests (`$1C`,
  `$0A`; none against Guile's `$13`).
- During the command moves and specials every reader was already in the inventory (no ID-indexed command table);
  during the intro and the end of the fight the readers read the fighter object's ID. The team slot was not watched.

_PT-BR: o dono gravou a `session-001826` com o ajudante e o roteiro; a reprodução com `--helper` bate com ela (Exceed,
arremessos e telas finais caem nos passos certos). Dois resultados, detalhes na seção 2.12 da
[nota de pesquisa](../../../specs/first-svc-character-import/research-svc-id-readers.md) e no
[33](33-confirm-voice-roles-in-mame.md) (vozes): **o inventário estático deixou passar uma classe de leitores**, código que
lê o ID pela base da RAM (`$2170(a5)` é o `+$70` do J1, `$23F0(a5)` o do J2); a vigia pegou 9 desses leitores e a varredura
estática com esses deslocamentos acha 14 usos, entre eles **cinco tabelas de words de 36 entradas em `$1DF74`–`$1E0DB`
indexadas pelo ID** e mais dois testes de identidade (`$1C`, `$0A`; nenhum contra o `$13` do Guile). Durante os golpes de
comando e especiais todo leitor já estava no inventário (nenhuma tabela de comandos por ID); durante a intro e o fim da
luta os leitores leem o ID do objeto do lutador. A vaga da equipe não foi vigiada._

## Resolution, 2026-11-21 (closing all five open points)

All five remaining open questions are investigated and resolved. Details in sections 2.8, 2.13 and 2.14 of the
[research note](../../../specs/first-svc-character-import/research-svc-id-readers.md):

1. **The five word tables at `$1DF74`–`$1E0DB`:** They are 16-bit PC-relative offset tables pointing to 32-bit function
   routines. Routine `$01CEB2` (called at initialization from `$01CE72` for P1, `$01CE94` for P2) loads 5 function pointers
   into `$10D22C` (P1) or `$10D240` (P2), stored in the fighter object at `+$194`. These routines are the **fighter's command
   input evaluators** (Command-to-Action) for five combat situations:
   - Table 0 (`$1DF74`): Ground normal throws (forward/back + button close to opponent; Guile: `$0217A4`).
   - Table 1 (`$1DFBC`): Air throws (Flying Buster Drop; altitude >= `$20`; Guile: `$0217F0`).
   - Table 2 (`$1E004`): Standing specials, supers, Exceed, and command normals (Guile: `$021836`).
   - Table 3 (`$1E04C`): Crouching specials, supers, and command normals (Guile: `$02197C`).
   - Table 4 (`$1E094`): Jumping / aerial attacks and air specials (Guile: `$021A26`).
   When controller input matches, the routine writes the target action handler address into `$198(a4)` and returns an exit code
   in `d0` (`$1E0DC`=0/no match, `$1E0E0`=1, `$1E0E4`=2, `$1E0E8`=3, `$1E0EC`=0x10002). This settles where commands and
   command-to-action live: SVC Chaos implements command evaluation via per-fighter code routines, not passive data tables.
2. **Team slot reading during intro and victory:** All 14 callees that receive the team slot address (`$10AC24` / `$10AC48`)
   were disassembled and inspected: none reads `+$0C`…`+$0E`. Only creation (`$017E44`) reads the ID from the team slot once.
   Intro and victory screens strictly read the fighter object's ID fields (directly or via `$2170(a5)` / `$23F0(a5)` and
   `$22D6(a5)` / `$2556(a5)` at `$0103E4` and `$076970`), never the team slot.
3. **The 24 gaps between hold tables (56,880 bytes):** Comprise exactly 14,220 4-byte records, each gap being an exact
   multiple of 36 × 4 bytes (144 bytes). All 14,220 records are valid active hold records (0 fills) with valid coordinates,
   animation numbers, and flags. They are **additional hold/throw tables** missed by the initial linear `--lookup` scan because
   their callers load table pointers via conditional branches (`lea TableA; bne ...; lea TableB; jsr $25C70`, e.g. `$03A366`
   loading `$25C530` in Gap 04; `$053A54` loading `$278F10` and `$054D0A` loading `$279270` in Gap 10; `$054DFE` loading
   `$279930` in Gap 11; `$054D8A` and `$054E70` loading `$279FF0` in Gap 12) or via sequence lists such as `$05BB7E`
   (referencing tables in Gap 16).
4. **Hold record flags (bits 0, 1, 6):**
   - **Bit 0**: Triggers damage application (`$019F9C` and `$01C40E`), accessing the opponent's data block (`+$1A6`), calculating
     damage from attack strength (`+$F0(a4)`) against defense tables (`$0A712A`/`$0A832A`), reducing opponent health/gauges
     (`+$138`/`+$13E`), and setting hit spark coordinates (`+$1D8`, `+$1DA`, `+$1DC`).
   - **Bit 1**: Triggers the release/escape/knockdown check (`$01C5A4`), testing escape conditions (`+$12D(a4)`), resetting hold
     lock bytes at `$10D21C`, and signaling throw release.
   - **Bit 6**: Ends the hold sequence (`HOLD_LAST = 0x40`).
5. **Fighter's own animations (`$007146`):** The routine at `$007146` (via helper `$007464`) evaluates animations and is directly
   indexed by fighter ID (word at `+$70`) and animation number (`+$72`):
   - Looks up `$0A17E4` (36 longs by `ID × 4`) to obtain the animation index table (`$0A189C`).
   - Looks up `$0A172C` (36 longs by `ID × 4`) to load sprite property longwords into `+$3C(a4)`.
   - Selects cartridge bank `n = 2` (`$2FFFF2` = `$2000`, `$2FFFF0` = 0).
   - Looks up `$0A24D2` (36 longs by `ID × 4`) to obtain the fighter's animation script pointer table under bank `n = 2`
     (for Guile `$13`, `$25AA9E`, file offset `$45AA9E`).
   - Reads the 32-bit script pointer at `(table + anim_index × 4)` and runs the byte script in `$0071E8`/`$0071F8` (interpreting
     sprite tile entries, bounding boxes `$FD`/`$FB`/`$FA`, and frame durations). This confirms that section 2.9's scripts at file
     `$45xxxx` under bank `n = 2` are the fighter's own animations.

Ticket 28 is fully answered and closed.

_PT-BR: **Resolução, 2026-11-21 (fechando todos os cinco pontos em aberto).** Todas as cinco questões em aberto foram investigadas
e resolvidas. Detalhes nas seções 2.8, 2.13 e 2.14 da [nota de pesquisa](../../../specs/first-svc-character-import/research-svc-id-readers.md):_

_1. **As cinco tabelas de words em `$1DF74`–`$1E0DB`:** São tabelas de offsets relativos de 16 bits somados à base da tabela. A rotina
   `$01CEB2` (chamada na inicialização em `$01CE72` para J1, `$01CE94` para J2) carrega 5 ponteiros de função em `$10D22C` (J1) ou
   `$10D240` (J2), guardados no objeto do lutador em `+$194`. São os **avaliadores de comandos do lutador** (comando → ação) para cinco
   situações de combate: arremesso normal no chão (Tabela 0, `$1DF74`; Guile: `$0217A4`), arremesso aéreo (Tabela 1, `$1DFBC`; Guile:
   `$0217F0`), comandos em pé (Tabela 2, `$1E004`; Guile: `$021836`), comandos agachado (Tabela 3, `$1E04C`; Guile: `$02197C`) e
   ataques/especiais aéreos (Tabela 4, `$1E094`; Guile: `$021A26`). Ao casar o comando, a rotina grava o endereço da ação em `$198(a4)`
   e devolve o código de saída em `d0`. Isso resolve onde comando → ação vive: no SVC Chaos comandos são avaliados por código por lutador,
   não por tabelas passivas de dados._
_2. **Leitura da vaga da equipe na intro e na vitória:** Todos os 14 destinos de chamada que recebem o endereço da vaga (`$10AC24` /
   `$10AC48`) foram conferidos: nenhum lê `+$0C`…`+$0E`. Só a criação (`$017E44`) lê o ID da vaga. A intro e a vitória leem estritamente
   os campos de ID do objeto do lutador (`+$70`/`+$71`, `+$1D6`, ou `$2170(a5)` / `$23F0(a5)` e `$22D6(a5)` / `$2556(a5)` em `$0103E4`
   e `$076970`), nunca a vaga da equipe._
_3. **Os 24 vãos entre tabelas de agarrão (56.880 bytes):** Somam exatamente 14.220 registros de 4 bytes (múltiplos exatos de 36 × 4 bytes).
   Todos são registros ativos de agarrão (0 preenchimentos nulos) com coordenadas, animações e marcas válidas. São **tabelas adicionais de
   agarrão** que a busca linear `--lookup` inicial perdeu por serem carregadas por desvios condicionais (`lea TabelaA; bne ...; lea TabelaB;
   jsr $25C70`, como `$03A366` carregando `$25C530` no Vão 04; `$053A54` e `$054D0A` no Vão 10; `$054DFE` no Vão 11; `$054D8A`/`$054E70`
   no Vão 12) ou listas sequenciais como `$05BB7E` (referenciando tabelas no Vão 16)._
_4. **Marcas de registro de agarrão (bits 0, 1, 6):** O bit 0 dispara aplicação de dano (`$019F9C`/`$01C40E`), calculando dano pela força do
   golpe (`+$F0(a4)`) contra tabelas de defesa (`$0A712A`/`$0A832A`), subtraindo medidores do adversário (`+$138`/`+$13E`) e gerando
   coordenadas de impacto (`+$1D8`, `+$1DA`, `+$1DC`). O bit 1 dispara conferência de quebra/escape/derrubada (`$01C5A4`), testando condição
   de escape (`+$12D(a4)`), limpando marcas de trava em `$10D21C` e sinalizando soltura/impacto no chão. O bit 6 encerra o agarrão._
_5. **Animações do próprio lutador (`$007146`):** O avaliador em `$007146` (via `$007464`) é diretamente indexado pelo ID do lutador (`+$70`)
   e número da animação (`+$72`): consulta `$0A17E4` (índices de animação compartilhados), `$0A172C` (propriedades de sprite em `+$3C`),
   seleciona o banco do cartucho `n = 2` e consulta `$0A24D2` para achar a tabela de scripts de animação do lutador (para o Guile `$13`,
   `$25AA9E`, arquivo `$45AA9E`), cujas entradas apontam para os scripts de bytes interpretados por `$0071E8`/`$0071F8`. Isso confirma que
   os scripts de bytes da seção 2.9 no arquivo em `$45xxxx` sob o banco `n = 2` são as animações do próprio lutador._

_O ticket 28 está completamente respondido e encerrado._
