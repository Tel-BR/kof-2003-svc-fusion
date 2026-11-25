# Trio selection implementation verification

**Current handoff (ticket 08, 2026-11-24):** the historical intermediate status
and launcher path below are superseded by ticket 07's approval section at the
end of this record and the [selection playbook](../../playbooks/selection.md).
The current candidate is `private/work/special-ops-trio/cand-selection/`;
`crop_adjuster.py` is the actual crop tool. The [stage ledger](../../playbooks/stage-counts.md)
preserves the limits of the recorded metrics and visual coverage.

_PT-BR: O estado intermediário e caminho antigo abaixo foram substituídos pela
aprovação do ticket 07 no fim deste registro e pelo roteiro de seleção. O candidato
atual fica em `private/work/special-ops-trio/cand-selection/`, e o ajustador é
`crop_adjuster.py`. As limitações das contagens e da cobertura ficam no registro central._

2026-11-24. This records the implementation of tickets 04, 05, 06 and 07;
ticket 08 delivers the final stage playbook and counts.

## Results

- 22 selection tests passed against the local real dumps, including the shared
  Name Alphabet and installer. Each of `--id 0x30`, `--id 0x31`, `--id 0x32`
  ran again against its own output: program, Added Space and metadata hashes
  remained identical. Final checks: `private/work/special-ops-selection/final-cli/`.
- Active regression suite: **335 passed, 5 skipped**. Tests for the archived
  `build_candidate`, `guile_moveset`, `name_plate`, `neutral_template`,
  `presentation_assets` and `map_victory_screen` modules were excluded, so the
  verification did not import or execute those prohibited methods. Log:
  `private/work/special-ops-selection/candidate/pytest-active.log`.
- Native/interpreter comparison: **2,043,159 blocks, zero state mismatches,
  zero interpreted instructions, zero uncovered entry points**. The runtime
  separately reports 1,107 cycle-count differences; these are not state
  mismatches and have not been eliminated. Log: `candidate/proof/verify.log`
  under the private path above.
- Each fighter uses 153 populated tiles in its own 256-tile reservation,
  four distinct palettes, six stage palette assignments, zero VROM pages and
  zero M1 descriptor rows. The first tiles are `$80000`, `$80100`, `$80200`.

## Native visual evidence

All paths below are relative to
`private/work/special-ops-selection/candidate/proof/`. They are private game
images and must not be copied into git:

| Evidence | Inspected behavior |
|---|---|
| `grid-overview-final.png` | 12 rows, raised grid, footer TIME COUNT; Guile P1 / Chun-Li P2 |
| `dhalsim-both.png` | Dhalsim portrait and name on both sides |
| `chunli-guile.png` | Chun-Li P1 / Guile P2; independent mirrored portrait rendering |
| `picked1.png`, `picked2.png` | Genuine donor icons while team members are picked |
| `order-select-final.png` | All three authentic strips on both sides |

The final pick immediately advances to Order Select; no still showing all three
filled boxes before that transition was obtained. The same installed icon frame
is routed through the native box-position machinery; ticket 07 should retain the
full position/capture matrix as a reusable visual regression runner. These are
actual player screenshots, not reconstructed previews. The native runner used
its own input-script interface (`trio.txt`, `edit-trio.txt`, `hover2-dhalsim.txt`,
`hover2-chunli.txt` in the same private directory), rather than a prototype harness.

The owner approved all three labeled donor previews. The later owner decision
places the grid top at screen Y=16, the trio at Y=192..207 and TIME COUNT below it.
BACK OBJ retains raw Y=32 because its height increase lifts its visual top;
decreasing raw Y was the wrong direction and was caught in screenshot review.
Names use an opaque native black background and the native foreground queue bit
so full-height donor artwork cannot cover them. Held steps include their native
terminator. The source-address corrections and their causes are in the spec and
Fighter Declarations, including the mistaken intermediate Sagat identification.

## Rehearsal and reproducibility

`Jogar-Ensaio.cmd` now opens
`private/work/special-ops-selection/candidate/Jogar-Ensaio.ps1` and its clean native
player. Running the shortcut with `-Smoke` successfully starts it and exits zero.
ROM images, builds, source archives, launcher and screenshots remain ignored.

The private source archives are pinned to port `196b3f8` and runtime `c745e972`.
The private CMake configuration omits the legacy-hook source. The runtime carries
the owner's P1 key layout; temporary read-only diagnostics were removed before
the final build. Native generation uses the new program, a 128 MiB descriptor
and a fifth graphics pair. `candidate/prepare.py` rebuilds the asset inputs;
`candidate/config/` and `candidate/build/` retain the native build configuration.
Consolidating this private integration into the reusable ticket-07 runner is the
next task, not an invitation to use the archived builder.

Final SHA-256 identities:

| Artifact | SHA-256 |
|---|---|
| Native player | `3e988a8efd904c269bb444a21361a1b565284da72593247901c6d392dac3db5c` |
| Program | `0a2248f51d9ccfcd50c4364a6abaf499f716963707c85c4e7f74bc87ab1465c8` |
| Added graphics C9 | `9ba3d9f08c09de8523797cf04c70760354b163e3bdbf740af489ab03391d21cb` |
| Added graphics C10 | `60bdaf9f396fd33bdc03cdf014accbc8090b29f84cf60e5b460013124d51141a` |

To inspect manually: open the shortcut, press **5** for credit, **1** to start,
then navigate with **Space/A/S/D** and pick with **Num4/Num5/Num1/Num2**. During
selection, **1** changes team-edit mode. The trio is the last visible row. Inspect
selection and ordering; combat behavior is outside these tickets. **Esc** exits.

## Standards

The initial independent review found corrupted UTF-8 text in Guile's declaration;
it was repaired. No prohibited imports or game data were added to tracked files.

## Spec

The initial independent review found stale normative Chun-Li source parameters;
they were synchronized with the owner-approved correction. Runtime integration
then added red/green fixes for held-step control, foreground labels and the
bottom-anchored grid. Four actual family lookup additions were replaced; the
three extra sites mentioned in ticket 02 add `$130` and were not established as
lookups for these four assets. Ticket 02's broader audit remains separate.

## Português (Brasil)

Os tickets 04–06 foram implementados e integrados em 24/11/2026. Isso não encerra
os tickets 07 e 08, de executor reutilizável de provas e entregáveis da etapa.
Passaram os 22 testes da seleção com ROMs reais, a idempotência das três CLIs e a
suíte ativa (**335 verdes, 5 pulados**). Os seis módulos arquivados listados acima
ficaram fora da execução, respeitando a regra zero. A comparação nativo versus
interpretador verificou **2.043.159 blocos sem divergências de estado**, sem
instruções interpretadas nem entradas descobertas. Foram registradas separadamente
1.107 diferenças de contagem de ciclos, ainda não eliminadas.

As capturas nativas privadas da tabela comprovam os retratos e nomes dos três
lutadores em P1/P2, os ícones durante a escolha, a grade elevada e as três faixas
na ordem. A confirmação final avança diretamente para a ordem: não foi obtido um
print com as três caixas preenchidas antes dessa transição. O quadro de ícone é
compartilhado pelas posições nativas; a matriz completa de capturas por posição
deve virar regressão reutilizável no ticket 07. As capturas são do player real,
sem reconstrução gráfica nem harness dos protótipos.

O dono aprovou as prévias dos três e escolheu o relógio no rodapé, com a grade
16 px acima. O topo visual fica em Y=16 e o trio em Y=192..207. O BACK OBJ mantém
Y bruto=32 porque a altura ampliada sobe seu topo. A tentativa anterior de reduzir
Y bruto descia a grade e foi corrigida após inspeção. A faixa preta e a prioridade
nativa deixam os nomes à frente dos retratos; os registros de pose mantida têm o
terminador necessário. Os erros de endereço e o engano intermediário com Sagat
permanecem documentados para aprendizado.

O atalho abre o candidato em `private/work/special-ops-selection/candidate/`,
sem hooks legados. A inicialização pelo próprio atalho com `-Smoke` passou. Fontes
fixados, ROMs, imagens, build e lançador continuam privados; os hashes acima
identificam a versão. Para testar: **5** coloca ficha, **1** inicia, **Space/A/S/D**
movem e **Num4/Num5/Num1/Num2** escolhem. **1** alterna a edição do time durante
a seleção; **Esc** sai. O escopo é seleção e ordem, não os golpes em combate.

As revisões independentes de padrões e spec encontraram, respectivamente,
acentuação corrompida no Guile e parâmetros normativos desatualizados da Chun-Li;
ambos foram corrigidos. O próximo passo é consolidar o executor limpo do ticket
07, tomando este registro como contexto. A ferramenta futura de ajuste de crops
com as setas está registrada no mapa do trio.

## Visible launcher regression (2026-11-24)

The owner found that the normal shortcut played audio without a visible window.
The player process was identified by its exact candidate executable path, had no
visible main window, and was stopped. The launcher incorrectly used
`Start-Process -WindowStyle Hidden` for both interactive and smoke launches.
Normal launches now use `Normal`; only `-Smoke` uses `Hidden` and `--headless`.
Neither the ROM image nor the player build changed.

The private regression script `candidate/Test-VisibleLauncher.ps1` invokes the
actual root shortcut and checks Windows' window enumeration for a visible SDL
window belonging to the newly launched candidate process. It failed before the
fix and passed afterward. It stops only the process it launched. This replaces
the earlier inference from a successful smoke check: startup without a window
does not prove that the interactive launcher works.

_PT-BR: O dono encontrou áudio sem janela ao abrir o atalho normal. O processo foi
identificado pelo caminho exato do candidato, estava sem janela principal visível
e foi encerrado. O lançador usava `WindowStyle Hidden` tanto para o jogo interativo
quanto para o teste. Agora o lançamento normal usa `Normal`; só `-Smoke` usa
`Hidden` e `--headless`. ROM e player não mudaram._

_O teste privado `candidate/Test-VisibleLauncher.ps1` chama o atalho real e exige
uma janela SDL visível do processo recém-aberto. Falhou antes e passou depois da
correção; ao terminar, encerra somente o processo criado pelo teste. O aprendizado
é explícito: passar em `-Smoke` não comprova que o lançador interativo abre janela._

## Ticket 07 Visual Acceptance & Rehearsal Battery (2026-11-24)

The owner reviewed the automated proof screenshots (`grid-overview.png`, `character-select-trio.png`, `order-select-trio.png`) and approved the candidate selection battery:
1. Selection grid cell (24×16 px): 1px white rectangular border with team green background, preserving pure black lineart and character eyes (index 15 at $0000).
2. Team slot avatar box (34×32 px in 48×32 canvas): 1px white rectangular border with team green background, centering the 32×32 donor avatar and keeping columns 34..47 transparent.
3. Large portrait (112×128 px): 106×113 px 1px white rectangular framing on Layer 1 matching native KOF 2003 geometry (Ash and Terry).
4. Rehearsal shortcut: `Jogar-Ensaio.cmd` starts the clean native candidate with the owner's custom input bindings.

**Recorded Future Follow-Up / Backlog:**
- Add colored/thematic background behind the character inside the large victory portrait frame (112×128 px) during character select.

_PT-BR: O dono revisou as capturas de prova automatizadas e aprovou a bateria de seleção do candidato:_
_1. Célula da grade (24×16 px): moldura retangular branca de 1 px com fundo verde do time e traços pretos dos olhos preservados ($0000)._
_2. Caixa do avatar (34×32 px em tela 48×32): moldura retangular branca de 1 px com fundo verde e avatar centralizado._
_3. Retrato grande (112×128 px): moldura retangular branca de 106×113 px na Camada 1, idêntica ao padrão nativo do KOF 2003 (Ash e Terry)._
_4. Atalho do Ensaio: `Jogar-Ensaio.cmd` inicia o candidato nativo limpo com os controles personalizados do dono._
_**Item futuro registrado:** adicionar plano de fundo colorido atrás do lutador dentro da moldura retangular do retrato grande (112×128 px)._
