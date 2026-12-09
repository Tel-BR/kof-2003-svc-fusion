# First release assessment

Assessment of 2026-12-08, from the repository, its history and the upstream license files. It records decisions and evidence; it does not change code, licenses or published content.

## Decisions (owner, 2026-12-08)

- **License of the project's own code:** PolyForm Noncommercial 1.0.0. The `LICENSE` file, the Required Notice line and `THIRD_PARTY_NOTICES` are still to be written.
- **Scope of the first release:** wait for basic combat to close. Open tickets: `special-ops-basic-combat` 02, 10, 11, 12 and 13.
- **Distribution model:** a local preparer. The project distributes only its own tools and documentation. ROMs, BIOS, patched program images, generated C, executables and palettes stay on the user's machine.
- **MUGEN run poses** (Guile: Thedge and SailorMaRs1030; Chun-Li: RYO2005): included in the release and in the repository, with credit to the authors in the README, in `THIRD_PARTY_NOTICES` and in a credits file beside the poses. On 2026-12-09 the owner decided not to hold the release for the authors' permission and assumes that risk alone, because the MUGEN community usually accepts non-commercial reuse with credit. For the record: the packages' read-me files state no redistribution terms, and the Chun-Li read-me names SVC Chaos and Rage of the Dragons as its sources. Whether the run frames themselves come from either game was not established.
- **SVC donor data:** the preparer decrypts the user's own SVC dump with project code written from MAME's published algorithms, which are BSD-3-Clause and credited. The program region uses MAME's `svc_px_decrypt` (two 32-byte XOR keys, a bit permutation and block reordering), so it does not need the Metal Slug 5 recomp's learned mapping. The owner delegated this choice on 2026-12-09, on condition of no harm to the project. Nothing from the Metal Slug 5 recomp or from the port's PolyForm `tools/decrypt.c` is copied. The new code must reproduce, byte for byte, the files that [base-direction ticket 06](../wayfinder/base-direction/tickets/06-decryption-existing-tools.md) already verified against MAME 0.289, using synthetic inputs in the tests.

## Facts that corrected the mission brief

- Three fighters are already imported in the Rehearsal: Guile, Dhalsim and Chun-Li, in slots `$30`, `$31` and `$32`. The README said none was.
- The published `origin/main` stopped on 2026-11-16. Local `main` is 261 commits ahead of it, and the working branch `codex/special-ops-pre-fight-intro` is 80 commits ahead of `main`. That branch already contains `main` and three of the four other feature branches. Only `impl/crop-adjuster-ux-02` has one extra commit, and it is 11 commits behind.
- The PolyForm Noncommercial license covers the KOF 2003 port's own code (`src/`, `tools/decrypt.c`, tests, packaging, docs). Its `neogeorecomp/` toolkit is MIT, and the upstream notes leave the terms of code generated from ROMs unstated. [Upstream license status](https://github.com/omegakatana92/The-King-of-Fighters-2003/blob/v0.1.0/LICENSE-STATUS.md)
- The tracked files (499) contain no ROM, binary, image or disassembly listing. This comes from pattern searches (extensions, long hex runs, 68000 mnemonics), not from a proof.
- Basic combat is incomplete. The test suites on the owner's Windows PC (working tree with the uncommitted ticket 13 files) gave 965 passed, 6 failed and 54 skipped. Two failures are in the Crop Adjuster tests (the editors are out of the first release). Four are in `test_guile_round.py` and `test_dhalsim_round.py`, about which sounds each action requests, and need triage.

## What blocks a stranger from running the pipeline

| # | Blocker | Evidence |
| --- | --- | --- |
| 1 | The toolchain path is fixed to the owner's machine and SDL2 is expected under `private/work/` | `tools/kof2003/import_slot/build_candidate.py`, `compile_candidate` |
| 2 | SVC donor data comes from MAME-decrypted outputs under `private/work/decryption-mame/results/` (`svc-program-mame/maincpu.bin`, `svc-assets-mame/sprites.bin`, `svc-port/269-c5r.c5`, `269-c6r.c6`). No tracked step was found that produces them. | `build_candidate.py`, `svc_extract.py`, `kof_compiler.py`, `crop_adjuster.py` |
| 3 | The run-cycle poses come from the owner's MUGEN review data and must move into the repository with credits (owner decision of 2026-12-09) | `mugen_run.py`, `tests/test_mugen_run.py` (`private/work/mugen-svc-visual-review/review-data.json`) |
| 4 | Fetching the port, toolkit and SDL2 is a manual PowerShell recipe, not a script. Pins exist (port `196b3f8e…`, toolkit `c745e972…`, SDL2 2.32.10, SHA-256 for the release zip and SDL2). | `docs/specs/first-svc-character-import/native-mvs-windows.md` |
| 5 | About 70 references to `private/work/...` and 28 to `private/` in the tools and tests tie them to the owner's folder layout | `git grep private/ -- tools` |
| 6 | Many tests skip themselves when the SVC donor files are missing from `private/`, so on a clean machine they verify nothing until the preparer produces those files. Others need `KOF_ROUTE_F_TRIO_CANDIDATE` set to a private build. | `tests/test_crop_adjuster.py`, `test_chunli_round.py`, `editor_harness.py` and others |
| 7 | The build needs Clang, CMake, Ninja and PowerShell 7.4, and compiles one very large generated C file at `-O0`. Build time was not measured. | `native-mvs-windows.md` |
| 8 | Saved palettes and crop data are per-user and game-derived. They live in `private/color-edit/` and are ignored by git. | `.gitignore` |

## Proposed order of work

1. Consolidate branches (see the cleanup proposal below).
2. Add `LICENSE`, the Required Notice and `THIRD_PARTY_NOTICES`. Audit that no tracked file was copied from the PolyForm port.
3. Move the SVC decryption into tracked project code (item 2), written from MAME's tables with credit, and add the MUGEN credits (item 3).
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
5. **`private/`:** it holds eight `tmp*` folders, a `route-f-test-*` folder and loose notes. Propose a cleanup script and let the owner confirm. It totals about 23.7 GB (22 GB in `private/work`, 1.3 GB in `private/worktrees`).
6. **Guard against game data:** the `.gitignore` is a second barrier, and `git add -f` bypasses it. Add a check to the pre-commit hook that rejects `private/` paths and banned extensions. The hook currently never blocks a commit.
7. **Docs:** add an index for `docs/specs/` and `docs/wayfinder/`, which hold 15 specs and 6 maps, and a short `CONTRIBUTING` with the no-game-data rule.

## Decisions of the grilling session (2026-12-09)

- **Wording:** source-available for noncommercial use, not "open source" ([ADR 0010](../adr/0010-source-available-noncommercial-not-open-source.md)). The licensor named in the Required Notice is Tel Santana Leite (Tel-BR).
- **Platform:** Windows only in the first release. Linux and macOS are a later goal.
- **Local preparer** ([ADR 0011](../adr/0011-first-release-is-a-local-preparer-for-windows.md)): a zip with a portable Python and a `.cmd` launcher. It downloads pinned portable tools (Clang, CMake, Ninja, SDL2) and the third-party port with SHA-256 checked, keeps no copies of them, and stops with a clear message if one disappears. It uses the network only for those downloads, sends nothing and collects no telemetry.
- **Accepted dumps:** only the hashes already validated (`kof2003` Export, `svc`, Europe MVS v2 BIOS `sp-s2.sp1`). Any other hash is refused with the list of accepted ones.
- **Editors:** Crop Adjuster and Color Edit stay out of the first release, and so does their test group.
- **Test gate:** the tests in the release scope pass, and the four sound failures are triaged first.
- **Name and version:** `v0.1.0-preview`.
- **Vocabulary:** Preparer (*Preparador*) and Prepared Build (*Build preparado*) in release material. "Ensaio" (Rehearsal) stays the owner's term for his own testing until the work is done.
- **Support:** GitHub Issues for the community, with a template that asks for hashes and logs and forbids attaching game files. Local Markdown tickets stay for development.
- **Validation:** run on a second PC of the owner on his local network. That PC must have no compiler, no `private/` folder and no earlier checkout.
- **Build time:** measure it on that PC and document it. The preparer shows progress and resumes after an interruption. There is no time ceiling.

## Pending list for the first release

Blocking:
1. Close the five basic combat tickets (02, 10, 11, 12, 13). Ticket 13 is in progress with another agent and has uncommitted files.
2. Triage the four failing sound tests.
3. Write the preparer: hash check, portable tool download, pinned downloads with SHA-256, SVC decryption from MAME's algorithms (byte for byte against ticket 06's files), pipeline in a user-chosen folder, resumable build, the 6,000-frame verification, portable Python zip and launcher. Remove the fixed toolchain path and the coupling to `private/work`.
4. Move the MUGEN poses into the repository with a credits file, and let the pre-commit guard allow that folder.
5. Write `LICENSE` (PolyForm Noncommercial 1.0.0, Required Notice with the licensor above) and `THIRD_PARTY_NOTICES` (MAME BSD-3, neogeorecomp MIT, SDL2 zlib, the portable tools and Python, the MUGEN authors). Audit that no tracked file was copied from the PolyForm port.
6. Update the README (real status, Windows only, accepted dump hashes, build time, privacy promise, credits).
7. Consolidate branches and push, which needs the owner's authorization. Ticket 13 must be committed first.
8. Run the clean-machine validation and the 6,000-frame control.
9. Enable GitHub Issues with the template, then publish the `v0.1.0-preview` tag and archive with checksums, with the owner's explicit authorization.

Not blocking: archive the research branches, prune stale worktrees, tidy the repository root, index the docs, add `CONTRIBUTING`, and free disk space in `private/` (the owner's disk needs it). `private/` holds about 23.7 GB, 22 GB of it in `private/work`, where the `basic-combat-*` build folders alone hold at least 12 GB. Nothing was deleted: the owner confirms each folder, and the Approved Candidate behind the Rehearsal shortcut must be kept.

Open facts not verified: whether the GitHub repository is already public, and whether the four sound failures come from committed work or from ticket 13's uncommitted files.

---

# Avaliação do primeiro release

Avaliação de 08/12/2026, feita a partir do repositório, do histórico e dos arquivos de licença do projeto original. Ela registra decisões e evidências; não altera código, licenças nem conteúdo publicado.

## Decisões (dono, 08/12/2026)

- **Licença do código próprio:** PolyForm Noncommercial 1.0.0. O arquivo `LICENSE`, a linha de Required Notice e o `THIRD_PARTY_NOTICES` ainda serão escritos.
- **Escopo do primeiro release:** esperar o combate básico fechar. Tickets abertos: `special-ops-basic-combat` 02, 10, 11, 12 e 13.
- **Modelo de distribuição:** um preparador local. O projeto distribui só as próprias ferramentas e a documentação. ROMs, BIOS, imagens de programa remendadas, C gerado, executáveis e paletas ficam na máquina de quem usa.
- **Poses de corrida MUGEN** (Guile: Thedge e SailorMaRs1030; Chun-Li: RYO2005): entram no release e no repositório, com crédito aos autores no README, no `THIRD_PARTY_NOTICES` e num arquivo de créditos junto dos poses. Em 09/12/2026 o dono decidiu não segurar o release à espera da permissão dos autores e assume esse risco sozinho, porque a comunidade MUGEN costuma aceitar reuso sem fins lucrativos com crédito. Para registro: os arquivos de leia-me dos pacotes não declaram termos de redistribuição, e o da Chun-Li cita o SVC Chaos e o Rage of the Dragons como fontes. Não ficou estabelecido se os quadros de corrida em si vêm de algum desses jogos.
- **Dados doadores do SVC:** o preparador decifra o dump do SVC do próprio usuário com código do projeto escrito a partir dos algoritmos publicados do MAME, que são BSD-3-Clause e serão creditados. A região do programa usa o `svc_px_decrypt` do MAME (duas chaves XOR de 32 bytes, uma permutação de bits e reordenação de blocos), então não precisa do mapeamento aprendido do Metal Slug 5 recomp. O dono delegou essa escolha em 09/12/2026, com a condição de não haver prejuízo ao projeto. Nada do Metal Slug 5 recomp nem do `tools/decrypt.c` do port (PolyForm) é copiado. O código novo precisa reproduzir, byte a byte, os arquivos que o [ticket 06 do base-direction](../wayfinder/base-direction/tickets/06-decryption-existing-tools.md) já verificou contra o MAME 0.289, e os testes usam entradas sintéticas.

## Fatos que corrigiram o documento de missão

- Três lutadores já estão importados no Ensaio: Guile, Dhalsim e Chun-Li, nos slots `$30`, `$31` e `$32`. O README dizia que nenhum estava.
- O `origin/main` publicado parou em 16/11/2026. A `main` local está 261 commits à frente, e a branch de trabalho `codex/special-ops-pre-fight-intro` está 80 commits à frente da `main`. Essa branch já contém a `main` e três das outras quatro branches de funcionalidade. Só a `impl/crop-adjuster-ux-02` tem um commit a mais, e está 11 commits atrás.
- A licença PolyForm Noncommercial cobre o código próprio do port de KOF 2003 (`src/`, `tools/decrypt.c`, testes, empacotamento, docs). O toolkit `neogeorecomp/` dele é MIT, e as notas do projeto original não dizem quais termos valem para o código gerado a partir das ROMs. [Status da licença no projeto original](https://github.com/omegakatana92/The-King-of-Fighters-2003/blob/v0.1.0/LICENSE-STATUS.md)
- Os 499 arquivos rastreados não contêm ROM, binário, imagem nem listagem de disassembly. Isso vem de buscas por padrão (extensões, sequências longas de hexadecimal, mnemônicos do 68000), não de uma prova.
- O combate básico está incompleto. As suítes de teste no PC Windows do dono (árvore de trabalho com os arquivos do ticket 13 sem commit) deram 965 aprovados, 6 reprovados e 54 pulados. Duas falhas são nos testes do Crop Adjuster (os editores ficam fora do primeiro release). Quatro são em `test_guile_round.py` e `test_dhalsim_round.py`, sobre quais sons cada ação pede, e precisam de triagem.

## O que impede um desconhecido de rodar o pipeline

| # | Obstáculo | Evidência |
| --- | --- | --- |
| 1 | O caminho da toolchain é fixo na máquina do dono e o SDL2 é esperado em `private/work/` | `tools/kof2003/import_slot/build_candidate.py`, `compile_candidate` |
| 2 | Os dados doadores do SVC vêm de saídas decifradas pelo MAME em `private/work/decryption-mame/results/` (`svc-program-mame/maincpu.bin`, `svc-assets-mame/sprites.bin`, `svc-port/269-c5r.c5`, `269-c6r.c6`). Não achei passo versionado que as produza. | `build_candidate.py`, `svc_extract.py`, `kof_compiler.py`, `crop_adjuster.py` |
| 3 | Os poses do ciclo de corrida vêm dos dados de revisão MUGEN do dono e precisam entrar no repositório com créditos (decisão do dono em 09/12/2026) | `mugen_run.py`, `tests/test_mugen_run.py` (`private/work/mugen-svc-visual-review/review-data.json`) |
| 4 | Baixar o port, o toolkit e o SDL2 é uma receita manual em PowerShell, não um script. Há versões fixas (port `196b3f8e…`, toolkit `c745e972…`, SDL2 2.32.10, SHA-256 do zip da versão e do SDL2). | `docs/specs/first-svc-character-import/native-mvs-windows.md` |
| 5 | Cerca de 70 referências a `private/work/...` e 28 a `private/` nas ferramentas e nos testes prendem tudo à organização de pastas do dono | `git grep private/ -- tools` |
| 6 | Muitos testes se pulam quando faltam os arquivos doadores do SVC em `private/`, então numa máquina limpa eles não verificam nada até o preparador produzir esses arquivos. Outros exigem `KOF_ROUTE_F_TRIO_CANDIDATE` apontando para um build privado. | `tests/test_crop_adjuster.py`, `test_chunli_round.py`, `editor_harness.py` e outros |
| 7 | O build exige Clang, CMake, Ninja e PowerShell 7.4, e compila um arquivo C gerado muito grande com `-O0`. O tempo de build não foi medido. | `native-mvs-windows.md` |
| 8 | Paletas salvas e dados de corte são por usuário e derivam do jogo. Ficam em `private/color-edit/`, ignoradas pelo git. | `.gitignore` |

## Ordem de trabalho proposta

1. Consolidar as branches (veja a proposta de limpeza abaixo).
2. Adicionar `LICENSE`, o Required Notice e o `THIRD_PARTY_NOTICES`. Auditar que nenhum arquivo versionado foi copiado do port PolyForm.
3. Levar a decifragem do SVC para código versionado do projeto (item 2), escrita a partir das tabelas do MAME com crédito, e acrescentar os créditos MUGEN (item 3).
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
5. **`private/`:** tem oito pastas `tmp*`, uma pasta `route-f-test-*` e anotações soltas. Propor um script de limpeza e deixar o dono confirmar. Ela soma cerca de 23,7 GB (22 GB em `private/work`, 1,3 GB em `private/worktrees`).
6. **Guarda contra dados de jogo:** o `.gitignore` é a segunda barreira e o `git add -f` passa por cima dela. Acrescentar ao hook de pre-commit uma checagem que rejeite caminhos em `private/` e extensões proibidas. Hoje o hook nunca bloqueia um commit.
7. **Docs:** criar um índice para `docs/specs/` e `docs/wayfinder/`, que somam 15 specs e 6 mapas, e um `CONTRIBUTING` curto com a regra de não enviar dados dos jogos.

## Decisões da sessão de grill (09/12/2026)

- **Redação:** código visível para uso não comercial, não "código aberto" ([ADR 0010](../adr/0010-source-available-noncommercial-not-open-source.md)). O titular na linha de Required Notice é Tel Santana Leite (Tel-BR).
- **Plataforma:** só Windows no primeiro release. Linux e macOS ficam como meta futura.
- **Preparador local** ([ADR 0011](../adr/0011-first-release-is-a-local-preparer-for-windows.md)): um zip com Python portátil e um lançador `.cmd`. Ele baixa ferramentas portáteis fixas (Clang, CMake, Ninja, SDL2) e o port de terceiros com o SHA-256 conferido, não guarda cópias deles e para com mensagem clara se um sumir. Usa a rede só para esses downloads, não envia nada e não coleta telemetria.
- **Dumps aceitos:** só os hashes já validados (`kof2003` Export, `svc`, BIOS Europe MVS v2 `sp-s2.sp1`). Qualquer outro hash é recusado com a lista dos aceitos.
- **Editores:** Crop Adjuster e Color Edit ficam fora do primeiro release, e o grupo de testes deles também.
- **Critério de testes:** os testes do escopo do release passam, e as quatro falhas de som são triadas antes.
- **Nome e versão:** `v0.1.0-preview`.
- **Vocabulário:** Preparador (*Preparer*) e Build preparado (*Prepared Build*) no material do release. "Ensaio" (Rehearsal) continua sendo o termo do dono para os testes dele até o trabalho terminar.
- **Suporte:** GitHub Issues para a comunidade, com um modelo que pede hashes e logs e proíbe anexar arquivos de jogo. Os tickets Markdown locais continuam para o desenvolvimento.
- **Validação:** rodar num segundo PC do dono, na rede local dele. Esse PC não pode ter compilador, pasta `private/` nem checkout anterior.
- **Tempo de build:** medir nesse PC e documentar. O preparador mostra o progresso e retoma depois de uma interrupção. Não há teto de tempo.

## Lista de pendências do primeiro release

Bloqueantes:
1. Fechar os cinco tickets de combate básico (02, 10, 11, 12, 13). O ticket 13 está em andamento com outro agente e tem arquivos sem commit.
2. Fazer a triagem dos quatro testes de som que falham.
3. Escrever o preparador: conferência de hashes, download das ferramentas portáteis, downloads fixos com SHA-256, decifragem do SVC a partir dos algoritmos do MAME (byte a byte contra os arquivos do ticket 06), pipeline numa pasta escolhida, build retomável, verificação de 6.000 quadros, zip com Python portátil e lançador. Remover o caminho fixo da toolchain e o acoplamento a `private/work`.
4. Levar os poses MUGEN para o repositório com um arquivo de créditos, e deixar a guarda do pre-commit permitir essa pasta.
5. Escrever o `LICENSE` (PolyForm Noncommercial 1.0.0, Required Notice com o titular acima) e o `THIRD_PARTY_NOTICES` (MAME BSD-3, neogeorecomp MIT, SDL2 zlib, as ferramentas portáteis e o Python, os autores MUGEN). Auditar que nenhum arquivo versionado foi copiado do port PolyForm.
6. Atualizar o README (estado real, só Windows, hashes dos dumps aceitos, tempo de build, promessa de privacidade, créditos).
7. Consolidar as branches e publicar, o que exige autorização do dono. O ticket 13 precisa ter commit antes.
8. Rodar a validação em máquina limpa e o controle de 6.000 quadros.
9. Habilitar o GitHub Issues com o modelo e depois publicar a tag e o arquivo `v0.1.0-preview` com checksums, com autorização expressa do dono.

Não bloqueantes: arquivar as branches de pesquisa, limpar worktrees antigos, arrumar a pasta raiz, indexar os docs, criar o `CONTRIBUTING` e liberar espaço em disco em `private/` (o disco do dono precisa disso). A `private/` tem cerca de 23,7 GB, 22 GB deles em `private/work`, onde só as pastas de build `basic-combat-*` somam pelo menos 12 GB. Nada foi apagado: o dono confirma cada pasta, e o Candidato aprovado por trás do atalho do Ensaio precisa ser mantido.

Fatos em aberto não verificados: se o repositório no GitHub já é público, e se as quatro falhas de som vêm de trabalho commitado ou dos arquivos sem commit do ticket 13.
