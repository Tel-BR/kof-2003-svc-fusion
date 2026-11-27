---
title: "Register one match slot on top of Selection"
triage: ready-for-agent
status: closed
assignee: claude
---

# 01 Register one match slot on top of Selection

[Parent specification](../spec.md)

## What to build

Prepare a match image for one synthetic Imported Character from an input that already has the Selection Import Stage configured. Reuse the verified selection setup, install the shared match structures and register the slot from its Fighter Declaration. The result must resolve the slot's own resources through the shared lookups.

_PT-BR: Preparar uma imagem de luta para um Personagem Importado sintético a partir de uma entrada que já tem a Etapa de Importação de Seleção configurada. Reaproveitar a seleção verificada, instalar as estruturas compartilhadas de luta e registrar o slot pela sua Declaração do Lutador. As consultas compartilhadas devem encontrar os recursos próprios do slot._

## Blocked by

None. This ticket can start immediately.

_PT-BR: Sem dependências. Este ticket já pode começar._

## Acceptance criteria

- [x] The preparation command accepts an input with the expected Selection setup and registers a synthetic slot using independently declared state, action, command, frame, palette and sound routing data for this stage.
- [x] The output keeps the Selection and Order Select entries, original fighter lookups and native announcer configuration intact. Imported lookups resolve the declared slot without Template Fighter data.
- [x] The command verifies or installs each shared structure according to its existing ownership and fills only the requested slot's entries.
- [x] An unexpected selection hook, missing required slot routing or invalid placement yields a diagnostic and leaves the input intact with no published output.
- [x] A command-line test exercises the successful and rejected cases with synthetic inputs.

_PT-BR_

- [x] O comando de preparação aceita uma entrada com a configuração esperada de Seleção e registra um slot sintético com os dados próprios de estados, ações, comandos, quadros, paletas e roteamento de som exigidos pela etapa.
- [x] A saída preserva as entradas de Seleção e Escolha de Ordem, as consultas dos lutadores originais e a configuração nativa do narrador. As consultas do slot encontram os dados declarados sem recorrer a Lutador-molde.
- [x] O comando verifica ou instala cada estrutura compartilhada conforme o responsável por ela e preenche apenas as entradas do slot solicitado.
- [x] Um ponto de integração de seleção inesperado, a ausência de roteamento obrigatório do slot ou uma alocação inválida gera uma mensagem de diagnóstico, preserva a entrada e impede a publicação da saída.
- [x] Um teste pela linha de comando cobre os casos aceitos e rejeitados com dados sintéticos.

## Comments

### 2026-11-26 — Resolution / Resolução

`tools/kof2003/import_slot/match_install.py` is the preparation command. Run it from the repository root with every path under `private/`: `python tools/kof2003/import_slot/match_install.py --program <selection>/program.bin --declaration <slot>/declaration.json --output <new directory>`. It first checks the Selection Import Stage with `selection_install.check_installed`, which now verifies the navigation values, the Group `$2C` directory and mapping pointers and the BACK OBJ map pointers as well as the hook code. It then installs the shared match structures once, marked `MATCH-STAGE-V1` at `$55600`, and registers one slot from its Fighter Declaration. A rerun on an image that already has the shared setup verifies that setup and does not reinstall it. Tests: `tools/kof2003/import_slot/tests/test_match_install.py` (26 CLI cases with invented images).

- **Shared setup.** The 37-row tables and the pair matrix are relocated to 64 rows at `$44020`–`$52A1F`, in the layout of `relocate_action_tables.py`, without copying a template row. The four ID guards are raised. The match registry, frame-bank, command-list and sound-route tables use `$55600`–`$5594F`, and three frame-bank readers follow at `$55950`–`$559D1`. The readers take over the six selection frame-bank sites and the three directory sites. An ID without its own bank falls through to the selection helper at `$54B00`, so Group `$2C` keeps the selection bank.
- **Per-slot declaration.** It must supply `state` (721 fixed-area pointers), `routines_1`/`routines_2`, `commands` (12-byte records ending with `$FFFFFFFF`), `sound` (request words ending with `$FFFF`), `frames` (directory at the start of its own bank, `$300000` or later), `steps` (inside that bank's readable window), `palettes` (4 × 16 palettes at a palette index), `rows` (its rows in every relocated table, its matrix row and its column for original IDs) and `tiles` (an Added Space range outside the selection tiles `$80000`–`$802FF`). A missing field, a `template*` field, a table byte-identical to an original fighter's state or routine table, an out-of-range or overlapping placement, or a non-empty target produces a diagnostic. In those cases nothing is written.
- **Fixed slot space** for declared resources is `$56000`–`$5FFFF`. Metadata records the input and output SHA-256, the slot, every range and the counts.
- **Real dump check** (in memory, nothing written): the shared setup accepts the selection image built from the control `271-pd.bin` and accepts a rerun. `$56000`–`$5FFFF`, the palette range at index `$7000` and the first 64 KiB at `$300000` and `$800000` are empty. The first 64 KiB at `$600000` is **not** empty. The test uses `$600000` only as a synthetic bank.

**Open after this ticket** (from the code review, recorded for [03](03-compose-and-verify-three-match-slots.md) and the playable integration):

1. No original game code reads the command and sound lists yet. They resolve only through this stage's own tables at `$55750` and `$55850`. The engine's command directories `$79872`/`$798F2` and the command-to-action header `$B3204` still hold the slot's shared default, which in the stock image is fighter `$00`'s own entry (slot anatomy §2). A playable slot therefore needs a native reader of the registered list, generalised from the `KOF_SLOT30_*` addresses in `src/kof2003_hooks.h`, or a decoded format for those directories. The situation sound tables at `$6CF1E` stay guarded at IDs ≤ `$24`, so imported IDs inherit no template sound from them.
2. `round_intro._check_fighter` still reads the legacy frame-bank table of `relocate_frames.py` (`$53340`), not `FRAME_BANKS` (`$55650`).
3. This stage did not reuse `relocate_frames.py` and `relocate_action_tables.py` directly. The first expects stock code at the frame sites that Selection already owns and would bypass Selection's Group `$2C` bank. The second copies a template row into the slot. Their constants and layouts are reused.
4. The borrowing check compares whole tables only, so a copy with one changed entry passes. Commands and sound have no original counterpart to compare against.
5. The special-intro tables, victory screen, opponent rows and hit-box kinds that the legacy pipeline covered are not part of this stage.

_PT-BR:_

_O comando de preparação é o `tools/kof2003/import_slot/match_install.py` (caminhos sempre em `private/`; uso acima). Primeiro ele confere a Etapa de Importação de Seleção com `selection_install.check_installed`, que agora verifica também a navegação, os ponteiros de diretório e de mapeamento do Grupo `$2C` e os mapas do BACK OBJ, além do código dos pontos de integração. Depois instala uma única vez as estruturas compartilhadas da luta (marca `MATCH-STAGE-V1` em `$55600`) e registra um slot pela sua Declaração do Lutador. Testes: `tests/test_match_install.py`, com 26 casos pela linha de comando sobre imagens inventadas._

- _**Preparação compartilhada.** As tabelas de 37 linhas e a matriz de pares passam a ter 64 linhas em `$44020`–`$52A1F`, sem copiar linha de Lutador-molde, e as quatro verificações de ID são ampliadas. O registro, os bancos de quadros, as listas de comandos e as rotas de som ficam em `$55600`–`$5594F`, seguidos de três leitores de banco em `$55950`–`$559D1`. Os leitores assumem os seis pontos de banco da seleção e os três de diretório. Um ID sem banco próprio cai no ajudante da seleção em `$54B00`, então o Grupo `$2C` continua no banco da seleção._
- _**Declaração por slot.** Exige estados (721 ponteiros), as duas tabelas de rotinas, comandos, som, quadros (banco próprio a partir de `$300000`), passos (dentro da janela legível), paletas, linhas das tabelas e uma faixa de tiles no Espaço Acrescentado fora dos tiles da seleção. Cada falha gera um diagnóstico e nada é gravado: campo ausente, campo `template*`, tabela idêntica à de um lutador original, alocação fora da faixa ou sobreposta, ou destino ocupado. O espaço fixo dos slots é `$56000`–`$5FFFF`. Os metadados registram os hashes, o slot, as faixas e as contagens._
- _**Conferência com o dump real** (em memória, sem gravar): a preparação compartilhada aceita a imagem de seleção feita do `271-pd.bin` de controle, inclusive numa segunda execução. `$56000`–`$5FFFF`, as paletas a partir do índice `$7000` e os primeiros 64 KiB de `$300000` e `$800000` estão vazios. Os primeiros 64 KiB de `$600000` **não** estão vazios. Esse banco só aparece no teste sintético._

_**Em aberto** (da revisão de código, para o [03](03-compose-and-verify-three-match-slots.md) e a integração jogável): (1) nenhum código original do jogo lê ainda as listas de comandos e de som registradas. Os diretórios `$79872`/`$798F2` e o cabeçalho `$B3204` continuam com o padrão compartilhado, que no original é a entrada do lutador `$00`. Um slot jogável precisa de leitor nativo da lista registrada ou do formato decodificado desses diretórios. As tabelas de som de situação em `$6CF1E` continuam bloqueadas para IDs acima de `$24`. (2) O `round_intro` ainda lê a tabela de bancos antiga (`$53340`). (3) `relocate_frames.py` e `relocate_action_tables.py` não foram reaproveitados diretamente: o primeiro espera código original nos pontos que a seleção já usa, e o segundo copia linha de molde. As constantes e os layouts deles foram reaproveitados. (4) A verificação de empréstimo compara só tabelas inteiras. (5) Tabelas de intro especial, tela de vitória, linhas de oponente e tipos de caixa ficam fora desta etapa._
