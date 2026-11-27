# Selection Stage Playbook / Roteiro da etapa de seleção

## 1. Stage Overview & Done Criteria / Visão geral e critérios de conclusão

Repeat the clean [ADR 0005](../adr/0005-curated-tier-and-template-free-architecture.md)
selection pattern: authentic donor artwork, one reusable KOF Name Alphabet, verified
palette allocations and four Group `$2C` lookup tables. Round 1 is Guile `$30`,
Dhalsim `$31`, Chun-Li `$32`. The [spec](../specs/special-ops-selection/spec.md)
defines the stage; its dated corrections and [ticket 07's owner approval](../specs/special-ops-selection/issues/07-visual-proof-and-candidate.md)
supersede initial crop/layout examples. Combat, voices, intro and leader behavior
belong to later stages; the selection artwork for Order Select belongs here.

Done means the trio is reachable by normal P1/P2 navigation on Row 11; Down wraps
to Row 0; hidden bosses and original fighters remain intact; names, portraits,
picked icons and order strips render correctly; A/B/C/D encode the native colour
bits while artwork retains its default illustration colours. Require real-ROM
tests, byte-identical reinstalls, inspected runtime screenshots, owner visual
approval, a rebuilt candidate with a working Rehearsal shortcut, Fighter
Declarations, this playbook, the stage skill and sourced [counts](stage-counts.md).
Record any unverified case explicitly rather than claiming a screenshot proves it.

**Banned anti-patterns:** `presentation_assets.py`, `neutral_template.py`,
`guile_moveset.py`, per-name letter-splicing in `name_plate.py`, borrowed fighter
private routines, tag/name-length sniffing in `src/kof2003_hooks.c`, dialogue-face
crops, cursor tiles as icons, colliding `ID + offset` presentation lookups and
`28 + 2·ID` selection palette allocation. Use only the clean tools below. The
[archival record](../legacy/guile-hugo-prototypes-archival.md) explains the failures;
it is never an execution guide. All ROMs, decoded pixels, previews, generated C,
traces and builds stay in ignored `private/`. Track only project code and metadata.

_PT-BR: Repetir o padrão limpo da ADR 0005: arte autêntica, Alfabeto de Nomes
reutilizável, paletas verificadas e quatro tabelas de busca do Grupo `$2C`.
A rodada 1 usa Guile `$30`, Dhalsim `$31` e Chun-Li `$32`. As correções datadas da
spec e a aprovação do ticket 07 prevalecem sobre os exemplos iniciais de recorte
e layout. Combate, vozes, intro e líder ficam para depois; a arte da ordem entra aqui._

_Pronto exige navegação normal de P1/P2 na Linha 11, retorno para Linha 0, chefes
e originais preservados, arte e nomes corretos, bits A/B/C/D nativos, testes com
ROM real, reinstalação idêntica, capturas do jogo inspecionadas, aprovação visual,
candidato recompilado com atalho funcionando, declarações, roteiro, skill e
contagens com fontes. Uma cobertura inferida deve continuar identificada._

_São proibidos todos os métodos listados acima: módulos de protótipo, molde de
lutador, recorte de letras por nome, sniffing, retratos de diálogo, tiles de cursor
e fórmulas que colidem. O arquivo histórico explica as falhas; não é um guia para
executá-las. Dados dos jogos e derivados ficam exclusivamente em `private/`._

## 2. Stage Tools / Ferramentas da etapa

Run PowerShell commands from the repository root. Python needs Pillow and pytest;
the optional crop UI needs Tk. Inputs below refer to owner-supplied, locally
prepared dumps; do not download or commit them.

| Tool | Role / Função |
|---|---|
| [selection_install.py](../../tools/kof2003/import_slot/selection_install.py) | `--install-shared` installs shared machinery; `--id` fills one supported slot and also ensures shared installation / instala infraestrutura e preenche um slot |
| [selection_source.py](../../tools/kof2003/import_slot/selection_source.py) | Decode authentic idle/held artwork and pre-pack sub-tile offsets / decodificar e alinhar arte |
| [selection_alphabet.py](../../tools/kof2003/import_slot/selection_alphabet.py) | Reusable native glyph dictionary and authored hyphen / alfabeto nativo e hífen próprio |
| [selection_theme.py](../../tools/kof2003/import_slot/selection_theme.py) | Apply approved `special_ops` frames, green fill and black lineart preservation / molduras, verde e preservação de traços |
| [crop_adjuster.py](../../tools/kof2003/import_slot/crop_adjuster.py) | Optional arrow-key crop UI; saving edits the fighter profile and runs private preparation / ajuste com setas; salvar altera perfil e prepara ROMs |
| [selection_runner.py](../../tools/kof2003/match/selection_runner.py) | Native capture, PNG checks and generated MAME replay / capturas nativas, checagens PNG e replay Lua |

The CLI currently accepts **only** `$30`–`$32`. Future fighters need a specified
extension of slot/profile dispatch, tile/palette reservations, navigation and
tests; the playbook does not make `$33` executable today. A future row also needs
an owner layout decision: Row 11 already ends at Y=207 and the clock uses 208–223.

```powershell
$stage = 'private/work/special-ops-selection/playbook-run'
$donor = 'private/work/decryption-mame/results'
$svcProgram = "$donor/svc-program-mame/maincpu.bin"
$svcGraphics = "$donor/svc-assets-mame/sprites.bin"
$kofGraphics = "$donor/kof2003-mame/sprites.bin"
python tools/kof2003/import_slot/selection_install.py --install-shared --program private/work/mvs-control-v0.1.0/roms/271-pd.bin --output "$stage/shared"
python tools/kof2003/import_slot/selection_install.py --id 0x30 --program "$stage/shared/program.bin" --svc-program $svcProgram --svc-graphics $svcGraphics --kof-graphics $kofGraphics --team special_ops --output "$stage/guile"
python tools/kof2003/import_slot/selection_install.py --id 0x31 --program "$stage/guile/program.bin" --added-graphics "$stage/guile/added-sprites.bin" --svc-program $svcProgram --svc-graphics $svcGraphics --kof-graphics $kofGraphics --team special_ops --output "$stage/dhalsim"
python tools/kof2003/import_slot/selection_install.py --id 0x32 --program "$stage/dhalsim/program.bin" --added-graphics "$stage/dhalsim/added-sprites.bin" --svc-program $svcProgram --svc-graphics $svcGraphics --kof-graphics $kofGraphics --team special_ops --output "$stage/chunli"
```

Each command must exit zero before the next runs. Outputs are `program.bin`,
`added-sprites.bin`, `metadata.json`. Carry **both** program and Added Space forward;
omitting the latter discards previous fighters' graphics. Theme application is
explicit in the CLI (`--team special_ops`); the profile's `team` field alone is
not applied by this CLI. Read script internals only for an extension or failure.

_PT-BR: Execute na raiz, com Pillow/pytest e ROMs próprias preparadas nos caminhos
indicados. Tk é necessário só para o ajustador. A CLI aceita apenas `$30`–`$32`;
novos IDs exigem extensão especificada e testada, e uma linha futura exige decisão
do dono sobre o rodapé. Só avance quando o comando terminar com código zero.
Transfira tanto `program.bin` quanto `added-sprites.bin` entre lutadores; sem o
segundo, perde-se a arte anterior. Na CLI, aplique o tema explicitamente com
`--team special_ops`. Consulte implementações apenas quando houver falha ou extensão._

## 3. Red/Green Test Battery / Bateria de testes red/green

The agreed seams are actual ROM installation/CLI output and runtime visual proof,
as defined by the spec. For behavior changes, use `/tdd`: first demonstrate the
failure at that seam, then fix and rerun the affected file. Documentation edits
need link/schema/command checks, not artificial red/green tests.

```powershell
$env:PYTHONPATH = 'tools/kof2003'
python -m pytest tools/kof2003/import_slot/tests/test_selection_install.py -q
python -m pytest tools/kof2003/import_slot/tests/test_selection_guile.py tools/kof2003/import_slot/tests/test_selection_dhalsim.py tools/kof2003/import_slot/tests/test_selection_chunli.py tools/kof2003/import_slot/tests/test_selection_alphabet.py tools/kof2003/import_slot/tests/test_selection_theme.py tools/kof2003/match/tests/test_selection_runner.py -q
```

At ticket 08, these commands cover 32 collected cases together (22 asset/alphabet/
installer, 5 theme, 5 runner). Private inputs missing means **skipped**, not
real-ROM verification. Tests cover geometry, source palettes, held-pose alignment,
native name glyphs, actual frame/step references, original lookup preservation,
navigation bounds, deterministic extraction and CLI reinstallation. PNG validation
checks file structure/size, not identity, UI state or every team-box position.
Inspect screenshots separately. Keep valid black palette entries; zero colour
words are not automatically invalid.

For each ID repeat its exact CLI command with `--program` and `--added-graphics`
set to that ID's first outputs and a fresh output directory. Require identical
SHA-256 for program, Added Space and metadata; record the hashes, not the bytes.
When behavior changes, also repeat with the themed candidate inputs.

Run the full **active** regression suite once at the end, excluding archived
prototype modules before collection:

```powershell
python -m pytest tools/kof2003 --ignore=tools/kof2003/import_slot/tests/test_build_candidate.py --ignore=tools/kof2003/import_slot/tests/test_guile_moveset.py --ignore=tools/kof2003/import_slot/tests/test_name_plate.py --ignore=tools/kof2003/import_slot/tests/test_neutral_template.py --ignore=tools/kof2003/import_slot/tests/test_presentation_assets.py --ignore=tools/kof2003/import_slot/tests/test_map_victory_screen.py -q
```

_PT-BR: Os seams acordados são a saída da instalação/CLI com ROM real e a prova
visual rodando. Alterações de comportamento usam `/tdd`; documentos exigem checar
links, estrutura e comandos. A bateria acima reúne 32 casos na conclusão do ticket
08. Testes pulados por falta de ROM não comprovam integração. Repita a CLI de cada
ID sobre os próprios resultados e compare os hashes dos três arquivos. A checagem
PNG não comprova conteúdo visual nem todas as posições das caixas. Preto válido
pode ter palavra zero. Execute a suíte ativa completa excluindo os seis módulos
arquivados antes da coleta, como no comando acima._

## 4. Step-by-Step Procedure / Procedimento passo a passo

1. Claim the implementation ticket and read its spec and ADR 0005. Establish the
   current input hashes and owner-approved layout. Preserve unrelated work.
2. Read the fighter's declaration and `selection_<fighter>.py` profile. Verify
   donor identity using the actual face, tilemap position and loaded palette.
   SVC `$2AFCA0` is column-major without a geometry header; follow the Table 40
   held-step chain, not a nearby descriptor. Source previews remain private.
3. Install shared machinery once, then chain per-ID installs as in section 2.
   Use the declared Name Alphabet; pre-shift the complete second illustration
   layer in pixels before cropping. Apply the approved theme. Names use native
   foreground control; held steps retain their terminator and MSB-first masks.
4. Run the focused tests and per-ID hash comparison. Verify four 64-word lookup
   families, animation IDs `>=512` for imports and preserved `$00`–`$24` entries.
   The cursor table at `$052A20` uses X `122/146/170`, Y `54` for cells 33–35
   (the initial spec's X `132/156/180` was corrected). Normal row limit is 11,
   total cell bound 41; Random remains limited to original common fighters.
   BACK objects retain raw Y=32: the taller grid places its visible top at 16.
5. Prepare the private candidate, regenerate native code from the resulting
   program and rebuild the player. On this workstation the established clean
   integration is:

   ```powershell
   python private/work/special-ops-trio/cand-selection/prepare.py
   & 'C:/Users/Admin/.local/share/retcomm/toolchains/cmake-clang-v1/latest/bin/cmake.exe' --build private/work/special-ops-trio/cand-selection/build --config Release
   ```

   These are **local integration prerequisites**, not tracked portable tooling.
   Inspect the private CMake cache/config first: it must consume this candidate's
   program and fifth graphics pair with a 128 MiB descriptor and omit legacy
   hooks. `prepare.py` rebuilds from profiles, not the illustrative CLI outputs
   above. Check output hashes agree before testing. If private build resources
   are absent, reconstruct the clean integration from ticket 07's record or
   report the missing dependency; never fall back to an archived builder.
6. Capture and inspect section 5's proofs. Repoint the ignored root
   `Jogar-Ensaio.cmd` to the new candidate's private launcher whenever ROM,
   patched code or player changes. Verify both smoke startup and a visible
   interactive SDL window. Saving in the crop UI prepares ROMs but does **not**
   rebuild the native executable; repeat the build and proof after saving.
7. Update declarations with actual profile values, private evidence pointers,
   budgets and remaining inferences. Record the four counts in the closing
   ticket comment and central table; count shared work once. Review standards
   and spec using `/code-review`, review the staged diff and commit only task
   files. Update the trio map with the resolution pointer.

_PT-BR: 1. Faça claim, leia spec/ADR e fixe hashes e layout aprovado.
2. Confira declaração e perfil, identidade visual, posição no mapa e paleta; o
mapa SVC é por colunas, sem cabeçalho, e a ilustração deve vir do passo mantido.
3. Instale infraestrutura e encadeie IDs, com alfabeto, alinhamento em pixels,
tema, terminadores, primeiro plano e máscaras nativas.
4. Rode testes e idempotência, preserve originais e Random; use X `122/146/170`,
Y `54`, limite 11/41 e Y bruto do BACK=32 para topo visual=16.
5. Prepare e recompile o candidato limpo; os comandos locais exigem as ferramentas
e fontes privadas já preparadas. Confira que o build usa o programa novo, quinto
par gráfico, descritor de 128 MiB e nenhum hook legado. A preparação usa os perfis,
não os resultados da CLI de exemplo; compare hashes. Falta de recursos privados
não autoriza o builder arquivado.
6. Confira capturas, repontamento, smoke e janela visível. Salvar crops prepara
ROMs, mas ainda é necessário recompilar o player e repetir a prova.
7. Sincronize declarações, contagens, ticket e mapa; revise e faça commit só da tarefa._

## 5. Owner Proof / Prova do dono

The selected level is inspected **runtime screenshots**, supplemented by the
Rehearsal shortcut. Source-art previews confirm extraction only. Use the current
candidate path (ticket 07), not the older `special-ops-selection/candidate` path
in the initial integration record.

```powershell
$env:PYTHONPATH = 'tools/kof2003'
python -m match.selection_runner --candidate private/work/special-ops-trio/cand-selection --generate-lua
python -m match.selection_runner --candidate private/work/special-ops-trio/cand-selection --verify-only
.\Jogar-Ensaio.cmd -Smoke
powershell -NoProfile -ExecutionPolicy Bypass -File private/work/special-ops-trio/cand-selection/Test-VisibleLauncher.ps1
```

| Proof in candidate `proof/` | Inspect / Conferir |
|---|---|
| `grid-overview.png` | Twelve visible rows, distinct trio cells, clock below at Y=208–223 / doze linhas, trio e relógio no rodapé |
| `character-select-trio.png` | Actual P1/P2 state, names, portraits, picked donor icons, mirrored placement / estado real de P1/P2 e arte correta |
| `order-select-trio.png` | All three strips on both sides with correct colours / três faixas dos dois lados |

The runner produces `selection_capture.lua` for MAME replay; it does not launch
MAME itself. Its filenames and success exit do not prove the pictured state.
If a milestone already advanced to Order Select, capture earlier frames or
additional sessions for the missing hover/box position. The historical all-box
coverage inference remains in [stage-counts.md](stage-counts.md); ticket 07's
approval alone is not a measurement resolving it.

Approved styling: cell `24×16` with a 1 px white rectangular border and green
fill; donor icon `32×32` centered inside a `34×32` framed area in a `48×32` canvas
(columns 34–47 transparent); portrait canvas `112×128`, white `106×113` rectangle
on Layer 1; authentic order art. Preserve black eyes and lineart. Coloured fill
behind the large portrait remains future work, not a completed feature.

For owner playtest: open `Jogar-Ensaio.cmd`, **5** credit, **1** start,
**Space/A/S/D** directions, **Num4/Num5/Num1/Num2** picks, **1** toggles team edit
during selection, **Esc** exits. Inspect the last visible row and ordering.
Combat readiness is outside this proof.

_PT-BR: A prova escolhida usa capturas do jogo inspecionadas, complementadas pelo
atalho. Use o candidato atual em `special-ops-trio/cand-selection`. Os comandos
geram três PNGs e replay Lua; MAME não é executado automaticamente. Nome do arquivo
e retorno de sucesso não comprovam o estado mostrado. Se já passou para a ordem,
capture antes ou em sessões extras para cobrir retratos e posições faltantes.
A inferência histórica das caixas segue na tabela até existir prova específica._

_Confira moldura branca e fundo verde na célula e avatar, área transparente do
avatar, moldura de `106×113` no retrato de `112×128`, faixas autênticas e traços
pretos preservados. Fundo colorido atrás do retrato grande ainda é melhoria futura.
Para jogar: abra o atalho; 5 coloca ficha, 1 inicia, Space/A/S/D movem,
Num4/Num5/Num1/Num2 escolhem, 1 alterna edição do time e Esc sai. A prova cobre
seleção e ordem, sem afirmar que o combate está pronto._

### Local shortcuts / Atalhos locais

Keep `Jogar-Ensaio.cmd` as the only `.cmd` at the repository root. It currently opens `check-selection-hud`, which uses the approved `cand-selection` build as its base and adds the approved match name plates and leader indicator. The crop adjuster and SVC recording shortcuts live in `private/atalhos/ferramentas/`. After changing a crop, the adjuster updates the Selection base. Reapply the HUD and regenerate the Ensaio player for the updated art. The earlier audio comparisons and upstream report shortcut live in `private/atalhos/diagnosticos/`. The unified match build is tracked in the [Pre-fight & Intro proof ticket](../specs/special-ops-pre-fight-intro/issues/08-visual-proof-candidate-and-rehearsal.md).

_PT-BR: Mantenha `Jogar-Ensaio.cmd` como único `.cmd` na raiz do repositório. Ele abre `check-selection-hud`, que parte do `cand-selection` aprovado e acrescenta as placas e o indicador de líder. Os atalhos do ajustador de recortes e de gravação do SVC ficam em `private/atalhos/ferramentas/`. Ao alterar um recorte, o ajustador atualiza a base da Seleção. Reaplique o HUD e recompile o player do Ensaio para conferir a arte atualizada. As comparações antigas de som e o atalho do relato ao autor do port ficam em `private/atalhos/diagnosticos/`. A compilação de luta integrada segue no [ticket de prova de Pré-luta e Intro](../specs/special-ops-pre-fight-intro/issues/08-visual-proof-candidate-and-rehearsal.md)._

## 6. Fighter Declaration Schema / Esquema da declaração do lutador

Keep one bilingual `docs/fighters/<slug>.md` per fighter, accumulating stages.
Use [Guile](../fighters/guile.md), [Dhalsim](../fighters/dhalsim.md) and
[Chun-Li](../fighters/chunli.md) as metadata references. Read live profiles for
current crops: owner crop tuning supersedes their initial extraction tables.

| Required field | Meaning / Significado |
|---|---|
| Identity and scope | Slot ID, name, donor table, stage ticket/spec and clean profile path / ID, nome, tabela, escopo e fontes |
| Head | Idle animation/frame, canvas, `(x,y,w,h)` crop, graphics pair and palette source / pose, recorte, par e paleta |
| Portrait | Held-step chain, both descriptors/dimensions, L2 pixel origin, common crop and source A/C palettes / camadas, deslocamento e cores |
| Order strip | Same source coordinate system, crop origin, `32×112` size and stage palettes / recorte e paletas da ordem |
| Icon | Real tilemap position, TL/TR/BL/BR tile addresses, palette and verified identity / quadrantes e identidade comprovada |
| Name | Text, alphabet provenance, authored glyphs, dimensions and native placement / texto, fonte, glifos e posição |
| Destination | Grid row/column/cell; four lookup entries; stage palette assignments; tile start/reservation; theme / posições e alocações |
| Budget | Actual installed tiles, distinct palettes, VROM pages and M1 rows / consumo real, sem presumir o orçamento antigo |
| Verification | Red/green and CLI results, input/output hashes, private runtime proof paths, owner approval and open inferences / testes e evidências |
| Counts | Closing ticket and central T/E/R/I ledger pointers, with shared attribution / ponteiros das contagens |

Store addresses, dimensions, hashes and counts only. Re-extract pixels from the
owner's private ROMs. For historical context, the original unthemed installation
used 153 tiles; the themed `48×32` icon adds two tiles, so current geometry uses
155 of each 256-tile reservation. Palette usage must be measured from the actual
metadata after styling; order and portrait palettes need not remain identical.

_PT-BR: Mantenha um arquivo bilíngue por lutador, acumulando etapas, com os campos
da tabela: identidade/escopo, cabeça, retrato, faixa, ícone, nome, destinos,
orçamento, provas e contagens. Os perfis vivos fornecem os recortes atuais, que
podem substituir as tabelas de extração iniciais. Registre só metadados permitidos.
A instalação original sem tema usava 153 tiles; o ícone temático de `48×32`
acrescenta dois, totalizando 155 na reserva de 256. Meça paletas no resultado
temático; paletas do retrato e da ordem podem deixar de ser idênticas._
