# First release assessment

Assessment of 2026-12-08, from the repository, its history and the upstream license files. It records decisions and evidence; it does not change code, licenses or published content.

## Decisions (owner, 2026-12-08)

- **License of the project's own code:** PolyForm Noncommercial 1.0.0. The `LICENSE` file, the Required Notice line and `THIRD_PARTY_NOTICES` are still to be written.
- **Scope of the first release:** wait for basic combat to close. Open tickets: `special-ops-basic-combat` 02, 10, 11, 12 and 13.
- **Distribution model:** a local preparer. The project distributes only its own tools and documentation. ROMs, BIOS, patched program images, generated C, executables and palettes stay on the user's machine.
- **MUGEN run poses** (Guile: Thedge and SailorMaRs1030; Chun-Li: RYO2005): to be included in the release, with credit to the authors in the README and in `THIRD_PARTY_NOTICES`. Two conditions stay open. The authors' written permission must cover public redistribution inside the release, and the hard rule in `AGENTS.md` (nothing derived from the games in git) needs an explicit decision for these poses, which derive from SVC sprites. Until both are settled, the run falls back to the SVC dash.
- **SVC donor data:** the preparer decrypts the user's own SVC dump with project code, based on the local adaptations that [base-direction ticket 06](../wayfinder/base-direction/tickets/06-decryption-existing-tools.md) validated against MAME. It needs credit to MAME (BSD-3) and a check of the Metal Slug 5 recomp's license before anything from it is reused.

## Facts that corrected the mission brief

- Three fighters are already imported in the Rehearsal: Guile, Dhalsim and Chun-Li, in slots `$30`, `$31` and `$32`. The README said none was.
- The published `origin/main` stopped on 2026-11-16. Local `main` is 261 commits ahead of it, and the working branch `codex/special-ops-pre-fight-intro` is 80 commits ahead of `main`. That branch already contains `main` and three of the four other feature branches. Only `impl/crop-adjuster-ux-02` has one extra commit, and it is 11 commits behind.
- The PolyForm Noncommercial license covers the KOF 2003 port's own code (`src/`, `tools/decrypt.c`, tests, packaging, docs). Its `neogeorecomp/` toolkit is MIT, and the upstream notes leave the terms of code generated from ROMs unstated. [Upstream license status](https://github.com/omegakatana92/The-King-of-Fighters-2003/blob/v0.1.0/LICENSE-STATUS.md)
- The tracked files (499) contain no ROM, binary, image or disassembly listing. This comes from pattern searches (extensions, long hex runs, 68000 mnemonics), not from a proof.
- Basic combat is incomplete and the test suites were not run during this assessment.

## What blocks a stranger from running the pipeline

| # | Blocker | Evidence |
| --- | --- | --- |
| 1 | The toolchain path is fixed to the owner's machine and SDL2 is expected under `private/work/` | `tools/kof2003/import_slot/build_candidate.py`, `compile_candidate` |
| 2 | SVC donor data comes from MAME-decrypted outputs under `private/work/decryption-mame/results/` (`svc-program-mame/maincpu.bin`, `svc-assets-mame/sprites.bin`, `svc-port/269-c5r.c5`, `269-c6r.c6`). No tracked step was found that produces them. | `build_candidate.py`, `svc_extract.py`, `kof_compiler.py`, `crop_adjuster.py` |
| 3 | The run-cycle poses come from the owner's MUGEN review data. Their provenance and rights are unresolved. | `mugen_run.py`, `tests/test_mugen_run.py` (`private/work/mugen-svc-visual-review/review-data.json`) |
| 4 | Fetching the port, toolkit and SDL2 is a manual PowerShell recipe, not a script. Pins exist (port `196b3f8e…`, toolkit `c745e972…`, SDL2 2.32.10, SHA-256 for the release zip and SDL2). | `docs/specs/first-svc-character-import/native-mvs-windows.md` |
| 5 | About 70 references to `private/work/...` and 28 to `private/` in the tools and tests tie them to the owner's folder layout | `git grep private/ -- tools` |
| 6 | Many tests load donor files from `private/`. On a clean machine they fail instead of skipping. | `tests/test_crop_adjuster.py`, `test_chunli_round.py`, `editor_harness.py` and others |
| 7 | The build needs Clang, CMake, Ninja and PowerShell 7.4, and compiles one very large generated C file at `-O0`. Build time was not measured. | `native-mvs-windows.md` |
| 8 | Saved palettes and crop data are per-user and game-derived. They live in `private/color-edit/` and are ignored by git. | `.gitignore` |

## Proposed order of work

1. Consolidate branches (see the cleanup proposal below).
2. Add `LICENSE`, the Required Notice and `THIRD_PARTY_NOTICES`. Audit that no tracked file was copied from the PolyForm port.
3. Move the SVC decryption into tracked project code (item 2), and obtain the authors' written permission for the MUGEN poses (item 3).
4. Write the preparer: check input hashes, fetch the pinned upstream pieces and verify their SHA-256, run the pipeline in a user-chosen folder, build, and run the 6,000-frame verification.
5. Split the tests into those that use synthetic inputs and those that need the user's files, and run both groups on Windows.
6. Rehearse on a clean machine with only the user's own dumps.
7. Release: a tag and an archive of code and checksums only, with the owner's explicit authorization.

## Ready when

- A person with only their own dumps reaches a trio fight on a clean machine by following the README.
- The test suites pass on Windows, and the native MVS control still reports zero state divergences.
- A scan finds no game data in tracked files or in the release archive.
- `LICENSE`, the Required Notice and `THIRD_PARTY_NOTICES` exist, and the MUGEN authors are credited there and in the README.
- The preparer verifies the SHA-256 of every input and every download.
- The README states the real status, and the five combat tickets are closed or listed as known limits.

## Repository cleanup proposal (not executed)

1. **Merge:** merge the one extra commit of `impl/crop-adjuster-ux-02` into `codex/special-ops-pre-fight-intro`, then fast-forward `main`. Push only with the owner's authorization. The uncommitted files of ticket 13 (assignee `codex`) must be committed by that work first.
2. **Research branches:** 25 `research/*` branches are one to five commits ahead of `main`. Check that each note already exists on the integration line, tag the branch as `archive/...`, then delete the branch.
3. **Worktrees:** five stale worktree entries are marked `prunable`. `git worktree prune` removes only the records. Two are `locked` by other sessions and should be left alone.
4. **Root folder:** `Editar-Cores-e-Cortes.cmd` is tracked while its sibling launchers are ignored. Move it under `tools/` or ignore it, and say which in the docs. `.qwen/` is untracked: ignore it or track it on purpose.
5. **`private/`:** it holds eight `tmp*` folders, a `route-f-test-*` folder and loose notes. Propose a cleanup script and let the owner confirm. Its size was not measured.
6. **Guard against game data:** the `.gitignore` is a second barrier, and `git add -f` bypasses it. Add a check to the pre-commit hook that rejects `private/` paths and banned extensions. The hook currently never blocks a commit.
7. **Docs:** add an index for `docs/specs/` and `docs/wayfinder/`, which hold 15 specs and 6 maps, and a short `CONTRIBUTING` with the no-game-data rule.

---

# Avaliação do primeiro release

Avaliação de 08/12/2026, feita a partir do repositório, do histórico e dos arquivos de licença do projeto original. Ela registra decisões e evidências; não altera código, licenças nem conteúdo publicado.

## Decisões (dono, 08/12/2026)

- **Licença do código próprio:** PolyForm Noncommercial 1.0.0. O arquivo `LICENSE`, a linha de Required Notice e o `THIRD_PARTY_NOTICES` ainda serão escritos.
- **Escopo do primeiro release:** esperar o combate básico fechar. Tickets abertos: `special-ops-basic-combat` 02, 10, 11, 12 e 13.
- **Modelo de distribuição:** um preparador local. O projeto distribui só as próprias ferramentas e a documentação. ROMs, BIOS, imagens de programa remendadas, C gerado, executáveis e paletas ficam na máquina de quem usa.
- **Poses de corrida MUGEN** (Guile: Thedge e SailorMaRs1030; Chun-Li: RYO2005): entram no release, com crédito aos autores no README e no `THIRD_PARTY_NOTICES`. Duas condições seguem em aberto. A permissão escrita dos autores precisa cobrir a redistribuição pública dentro do release, e a regra obrigatória do `AGENTS.md` (nada derivado dos jogos no git) precisa de uma decisão explícita para esses poses, que derivam de sprites do SVC. Até as duas se resolverem, a corrida volta ao dash do SVC.
- **Dados doadores do SVC:** o preparador decifra o dump do SVC do próprio usuário com código do projeto, a partir das adaptações locais que o [ticket 06 do base-direction](../wayfinder/base-direction/tickets/06-decryption-existing-tools.md) validou contra o MAME. Precisa de crédito ao MAME (BSD-3) e de checar a licença do Metal Slug 5 recomp antes de reaproveitar qualquer coisa dele.

## Fatos que corrigiram o documento de missão

- Três lutadores já estão importados no Ensaio: Guile, Dhalsim e Chun-Li, nos slots `$30`, `$31` e `$32`. O README dizia que nenhum estava.
- O `origin/main` publicado parou em 16/11/2026. A `main` local está 261 commits à frente, e a branch de trabalho `codex/special-ops-pre-fight-intro` está 80 commits à frente da `main`. Essa branch já contém a `main` e três das outras quatro branches de funcionalidade. Só a `impl/crop-adjuster-ux-02` tem um commit a mais, e está 11 commits atrás.
- A licença PolyForm Noncommercial cobre o código próprio do port de KOF 2003 (`src/`, `tools/decrypt.c`, testes, empacotamento, docs). O toolkit `neogeorecomp/` dele é MIT, e as notas do projeto original não dizem quais termos valem para o código gerado a partir das ROMs. [Status da licença no projeto original](https://github.com/omegakatana92/The-King-of-Fighters-2003/blob/v0.1.0/LICENSE-STATUS.md)
- Os 499 arquivos rastreados não contêm ROM, binário, imagem nem listagem de disassembly. Isso vem de buscas por padrão (extensões, sequências longas de hexadecimal, mnemônicos do 68000), não de uma prova.
- O combate básico está incompleto e as suítes de teste não foram executadas nesta avaliação.

## O que impede um desconhecido de rodar o pipeline

| # | Obstáculo | Evidência |
| --- | --- | --- |
| 1 | O caminho da toolchain é fixo na máquina do dono e o SDL2 é esperado em `private/work/` | `tools/kof2003/import_slot/build_candidate.py`, `compile_candidate` |
| 2 | Os dados doadores do SVC vêm de saídas decifradas pelo MAME em `private/work/decryption-mame/results/` (`svc-program-mame/maincpu.bin`, `svc-assets-mame/sprites.bin`, `svc-port/269-c5r.c5`, `269-c6r.c6`). Não achei passo versionado que as produza. | `build_candidate.py`, `svc_extract.py`, `kof_compiler.py`, `crop_adjuster.py` |
| 3 | Os poses do ciclo de corrida vêm dos dados de revisão MUGEN do dono. A procedência e os direitos estão em aberto. | `mugen_run.py`, `tests/test_mugen_run.py` (`private/work/mugen-svc-visual-review/review-data.json`) |
| 4 | Baixar o port, o toolkit e o SDL2 é uma receita manual em PowerShell, não um script. Há versões fixas (port `196b3f8e…`, toolkit `c745e972…`, SDL2 2.32.10, SHA-256 do zip da versão e do SDL2). | `docs/specs/first-svc-character-import/native-mvs-windows.md` |
| 5 | Cerca de 70 referências a `private/work/...` e 28 a `private/` nas ferramentas e nos testes prendem tudo à organização de pastas do dono | `git grep private/ -- tools` |
| 6 | Muitos testes carregam arquivos doadores de `private/`. Numa máquina limpa eles falham em vez de serem pulados. | `tests/test_crop_adjuster.py`, `test_chunli_round.py`, `editor_harness.py` e outros |
| 7 | O build exige Clang, CMake, Ninja e PowerShell 7.4, e compila um arquivo C gerado muito grande com `-O0`. O tempo de build não foi medido. | `native-mvs-windows.md` |
| 8 | Paletas salvas e dados de corte são por usuário e derivam do jogo. Ficam em `private/color-edit/`, ignoradas pelo git. | `.gitignore` |

## Ordem de trabalho proposta

1. Consolidar as branches (veja a proposta de limpeza abaixo).
2. Adicionar `LICENSE`, o Required Notice e o `THIRD_PARTY_NOTICES`. Auditar que nenhum arquivo versionado foi copiado do port PolyForm.
3. Levar a decifragem do SVC para código versionado do projeto (item 2) e obter a permissão escrita dos autores dos poses MUGEN (item 3).
4. Escrever o preparador: conferir os hashes das entradas, baixar as peças fixas do projeto original e verificar o SHA-256 de cada uma, rodar o pipeline numa pasta escolhida, compilar e rodar a verificação de 6.000 quadros.
5. Separar os testes entre os que usam entradas sintéticas e os que precisam dos arquivos do usuário, e rodar os dois grupos no Windows.
6. Ensaiar numa máquina limpa, só com os dumps do próprio usuário.
7. Publicar: uma tag e um arquivo só com código e checksums, com autorização expressa do dono.

## Pronto quando

- Uma pessoa só com os próprios dumps chega a uma luta do trio numa máquina limpa seguindo o README.
- As suítes de teste passam no Windows e o controle MVS nativo continua com zero divergências de estado.
- Uma varredura não encontra dados dos jogos nos arquivos versionados nem no arquivo do release.
- `LICENSE`, o Required Notice e o `THIRD_PARTY_NOTICES` existem, e os autores MUGEN são creditados neles e no README.
- O preparador verifica o SHA-256 de cada entrada e de cada download.
- O README descreve o estado real, e os cinco tickets de combate estão fechados ou listados como limites conhecidos.

## Proposta de limpeza do repositório (não executada)

1. **Integração:** juntar o commit extra da `impl/crop-adjuster-ux-02` na `codex/special-ops-pre-fight-intro` e avançar a `main` até ela. Push só com autorização do dono. Os arquivos sem commit do ticket 13 (responsável `codex`) precisam ser commitados antes por esse trabalho.
2. **Branches de pesquisa:** 25 branches `research/*` estão de uma a cinco commits à frente da `main`. Conferir que cada nota já existe na linha de integração, marcar a branch como `archive/...` e depois apagá-la.
3. **Worktrees:** cinco registros de worktree antigos estão marcados como `prunable`. O `git worktree prune` remove só os registros. Dois estão `locked` por outras sessões e devem ficar como estão.
4. **Pasta raiz:** o `Editar-Cores-e-Cortes.cmd` é versionado enquanto os lançadores irmãos são ignorados. Mover para `tools/` ou ignorar, e dizer qual nas docs. A pasta `.qwen/` não está versionada: ignorar ou versionar de propósito.
5. **`private/`:** tem oito pastas `tmp*`, uma pasta `route-f-test-*` e anotações soltas. Propor um script de limpeza e deixar o dono confirmar. O tamanho não foi medido.
6. **Guarda contra dados de jogo:** o `.gitignore` é a segunda barreira e o `git add -f` passa por cima dela. Acrescentar ao hook de pre-commit uma checagem que rejeite caminhos em `private/` e extensões proibidas. Hoje o hook nunca bloqueia um commit.
7. **Docs:** criar um índice para `docs/specs/` e `docs/wayfinder/`, que somam 15 specs e 6 mapas, e um `CONTRIBUTING` curto com a regra de não enviar dados dos jogos.
