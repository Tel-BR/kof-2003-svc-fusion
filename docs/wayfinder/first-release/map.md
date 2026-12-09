---
label: wayfinder:map
title: "Map: first release v0.1.0-preview"
status: open
---

# Map: first release v0.1.0-preview

## Destination

The way to the first release, `v0.1.0-preview` (a local Preparer for Windows, [ADR 0011](../../adr/0011-first-release-is-a-local-preparer-for-windows.md)), is clear. Every blocking item of the [first release assessment](../../release/first-release-assessment.md) is one of three things: decided and recorded here; executed here, when it is a small chore (consolidating branches locally, `LICENSE`, `THIRD_PARTY_NOTICES`, audits, README); or ready to hand to `/to-spec` (the Preparer, the SVC decryption, the MUGEN poses install, the test split). Publishing is not part of this map.

_PT-BR: o caminho até o primeiro release, `v0.1.0-preview` (um preparador local para Windows, [ADR 0011](../../adr/0011-first-release-is-a-local-preparer-for-windows.md)), está claro. Cada pendência bloqueante da [avaliação do primeiro release](../../release/first-release-assessment.md) é uma destas três coisas: decidida e registrada aqui; executada aqui, quando é uma tarefa pequena (juntar branches localmente, `LICENSE`, `THIRD_PARTY_NOTICES`, auditorias, README); ou pronta para ir ao `/to-spec` (o preparador, a decifragem do SVC, a instalação dos poses MUGEN, a divisão dos testes). Publicar não faz parte deste mapa._

## Notes

- **Starting point.** The [first release assessment](../../release/first-release-assessment.md) holds the owner's decisions of 2026-12-08 and 2026-12-09, the blockers and the pending list. [ADR 0010](../../adr/0010-source-available-noncommercial-not-open-source.md) (source-available, noncommercial) and [ADR 0011](../../adr/0011-first-release-is-a-local-preparer-for-windows.md) (local Preparer) stand. Use the [glossary](../../../GLOSSARY.md): **Preparer** and **Prepared Build** in release material; "Rehearsal" stays the owner's word for his own testing.
- **This map executes small chores (owner decision, 2026-12-09).** This overrides "plan, don't do" for small chores only: documentation and legal files, audits and local git housekeeping that need no design. Anything that writes tool or test code (the Preparer, the decryption, the poses install, the pre-commit guard, the test split) is not executed here: it goes through `/to-spec` → `/to-tickets` → `/implement`, and `AGENTS.md` forbids skipping `/to-spec`.
- **Order (owner decision, 2026-12-09).** Ticket numbers follow the assessment's "Proposed order of work": branches, licence and notices, decryption and MUGEN, Preparer, tests. The two parallel gates, [Basic combat gate for the release](tickets/13-basic-combat-gate.md) and [Triage the four failing sound tests](tickets/14-triage-sound-test-failures.md), can start on day one and only hold back the release test gate and the final validation, not the Preparer.
- **Hard limits for every session on this map (owner, 2026-12-09).** No push, no tag, no publication, no deletion under `private/` without the owner's express authorization. Local commits only. No game data in any ticket, finding or commit: hashes, addresses, sizes and counts are fine, bytes, disassembly and images are not (`AGENTS.md`).
- **MUGEN run poses (owner statement, 2026-12-09).** There are few (only the run animation); they exist in no SNK game, which is why they were chosen; it is not known whether their authors drew them from scratch or derived them; the owner credits the authors and is trying to reach them, which may fail because the files are very old. The poses are not game data from the ported games, so the question left is how the repository treats credited community assets, not whether they are game data.
- **Do not touch** the uncommitted files of `special-ops-basic-combat` ticket 13 (claimed by another agent). The branch consolidation waits for that work to commit them.
- **Research findings** stay on throwaway local branches `research/<NN>-<slug>` and are never pushed (`docs/agents/issue-tracker.md`).
- **Where each pending item went.**

| Pending item (assessment) | Where it lives |
| --- | --- |
| 1. Close the five basic combat tickets | [Basic combat gate for the release](tickets/13-basic-combat-gate.md); the five tickets stay in `docs/specs/special-ops-basic-combat/` |
| 2. Triage the four failing sound tests | [Triage the four failing sound tests](tickets/14-triage-sound-test-failures.md) |
| 3. The Preparer | [Inventory private/ couplings](tickets/08-inventory-private-couplings.md), [Preparer workspace model](tickets/10-preparer-workspace-model.md), [Pinned portable tools](tickets/09-pinned-portable-tools-and-downloads.md), [MAME decryption research](tickets/05-mame-decryption-of-svc-donor-files.md), [Port or toolkit source loss](tickets/15-port-and-toolkit-source-loss.md), [Owner's local toolchain](tickets/16-identify-owner-local-toolchain.md); the rest is in "Not yet specified" |
| 4. MUGEN poses and the pre-commit guard | [Where the MUGEN poses come from](tickets/06-mugen-run-poses-provenance.md), [MUGEN poses and the no-game-data rule](tickets/07-mugen-poses-and-the-no-game-data-rule.md) |
| 5. `LICENSE` and `THIRD_PARTY_NOTICES` | [Notice obligations research](tickets/02-third-party-license-and-notice-obligations.md), [Audit for copies from the PolyForm port](tickets/03-audit-copies-from-the-polyform-port.md), [Write LICENSE and THIRD_PARTY_NOTICES](tickets/04-write-license-and-third-party-notices.md) |
| 6. README | "Not yet specified" (waits for hashes, build time and the poses decision) |
| 7. Consolidate branches and push | [Consolidate the release branches locally](tickets/01-consolidate-release-branches-locally.md); the push is out of scope |
| 8. Clean-machine validation | "Not yet specified"; the test side is [Release test gate](tickets/12-release-test-gate.md) |
| 9. GitHub Issues and the tag | Out of scope (publication); the issue template is in "Not yet specified" |

_PT-BR:_

- _**Ponto de partida.** A [avaliação do primeiro release](../../release/first-release-assessment.md) reúne as decisões do dono de 08 e 09/12/2026, os obstáculos e a lista de pendências. A [ADR 0010](../../adr/0010-source-available-noncommercial-not-open-source.md) (código visível, uso não comercial) e a [ADR 0011](../../adr/0011-first-release-is-a-local-preparer-for-windows.md) (preparador local) valem. Use o [glossário](../../../GLOSSARY.md): **Preparador** e **Build preparado** no material do release; "Ensaio" continua sendo a palavra do dono para os testes dele._
- _**Este mapa executa tarefas pequenas (decisão do dono, 09/12/2026).** Isso muda o "planejar, não fazer" só para tarefas pequenas: arquivos de documentação e de licença, auditorias e arrumação local do git que não exigem projeto. O que escreve código de ferramenta ou de teste (o preparador, a decifragem, a instalação dos poses, a guarda do pre-commit, a divisão dos testes) não é executado aqui: segue por `/to-spec` → `/to-tickets` → `/implement`, e o `AGENTS.md` proíbe pular o `/to-spec`._
- _**Ordem (decisão do dono, 09/12/2026).** A numeração dos tickets segue a "Ordem de trabalho proposta" da avaliação: branches, licença e avisos, decifragem e MUGEN, preparador, testes. Os dois portões em paralelo, [Basic combat gate for the release](tickets/13-basic-combat-gate.md) e [Triage the four failing sound tests](tickets/14-triage-sound-test-failures.md), podem começar no primeiro dia e só seguram o critério de testes do release e a validação final, não o preparador._
- _**Limites para toda sessão neste mapa (dono, 09/12/2026).** Nada de push, tag, publicação nem de apagar coisas em `private/` sem autorização expressa do dono. Só commits locais. Nenhum dado de jogo em ticket, achado ou commit: hashes, endereços, tamanhos e contagens podem; bytes, disassembly e imagens não (`AGENTS.md`)._
- _**Poses de corrida MUGEN (declaração do dono, 09/12/2026).** São poucos (só a animação de corrida); não existem em nenhum jogo da SNK, e foi por isso que foram escolhidos; não se sabe se os autores os desenharam do zero ou os derivaram; o dono credita os autores e tenta contato com eles, o que pode não dar certo porque os arquivos são muito antigos. Os poses não são dado de jogo dos jogos portados, então a questão que resta é como o repositório trata assets da comunidade com crédito, não se eles são dado de jogo._
- _**Não mexer** nos arquivos sem commit do ticket 13 de `special-ops-basic-combat` (com outro agente). A junção das branches espera esse trabalho dar commit neles._
- _**Achados de pesquisa** ficam em branches locais descartáveis `research/<NN>-<slug>` e nunca são enviados com push (`docs/agents/issue-tracker.md`)._
- _**Para onde foi cada pendência:** veja a tabela acima._

## Decisions so far

<!-- One line per closed ticket: title as a link to its file, then a one-line gist -->

- [Research license and notice obligations of every third-party piece](tickets/02-third-party-license-and-notice-obligations.md): Only the embeddable Python and the MAME-derived decryption ship in the zip and carry a notice duty; every other piece is downloaded, not redistributed, and only recommended in the notices. / _Só o Python embarcável e a decifragem derivada do MAME vão no zip e exigem aviso; o resto é baixado, não redistribuído, e o aviso é só recomendável._
- [Research the pinned portable tools and downloads for the Windows Preparer](tickets/09-pinned-portable-tools-and-downloads.md): Pins found (llvm-mingw 20260616 = Clang 22.1.8, CMake 3.31.12, Ninja 1.13.2, SDL2 2.32.10, port and toolkit commits, Python 3.11.9 in the zip), about 255 MB per machine; PowerShell 7.4 is not needed; the port and toolkit sources are the high-risk pins. / _Versões fixadas encontradas, cerca de 255 MB por máquina; o PowerShell 7.4 não é necessário; o port e o toolkit são as fontes de risco alto._
- [Decide the basic combat gate for the release](tickets/13-basic-combat-gate.md): 10, 02 and the owner's Goro/Iori received-grab bug (scalable fix) are mandatory; 12 and the rest of 13 become README-listed Known Limits once everything else is ready, never anything that freezes the game; the owner closes play tickets after playing, the agent closes 11. / _10, 02 e o bug dos agarrões do Goro e do Iori (correção escalável) são obrigatórios; o 12 e as sobras do 13 viram limites conhecidos no README quando o resto estiver pronto, nunca algo que trave; o dono fecha os de jogo depois de jogar, o agente fecha o 11._
- [MUGEN poses and the no-game-data rule](tickets/07-mugen-poses-and-the-no-game-data-rule.md): The run poses ship in the release and the repository, credited to the authors, on the owner's own risk; they are not game data, and nothing about them is put to the owner again. / _Os poses de corrida entram no release e no repositório, com crédito aos autores, por conta e risco do dono; não são dado de jogo, e nada sobre eles volta a ser perguntado ao dono._

## Not yet specified

- **Preparer flow.** Resumable build checkpoints, progress display, the log format (it must carry hashes and no game bytes), the 6,000-frame verification step, the layout of the portable Python zip and the `.cmd` launcher. Also carries from ticket 09: a per-file SHA-256 manifest for the port and toolkit commits, distinct messages for "file gone" and "file changed", parsing `verify.log` instead of the exit code, vendoring any NumPy into the pip-less embeddable Python. Graduates once [Preparer workspace model](tickets/10-preparer-workspace-model.md) and [Port or toolkit source loss](tickets/15-port-and-toolkit-source-loss.md) are closed ([Pinned portable tools](tickets/09-pinned-portable-tools-and-downloads.md) is closed).
- **Handing the decryption to `/to-spec`.** What the spec must contain beyond what [MAME decryption research](tickets/05-mame-decryption-of-svc-donor-files.md) finds (synthetic test inputs, the byte-for-byte contract with base-direction ticket 06).
- **Poses install and the pre-commit guard.** How the poses folder is stored, credited and allowed past the guard. Goes to `/to-spec` with no owner question left on the poses.
- **Test split implementation.** Graduates after [Release test gate](tickets/12-release-test-gate.md).
- **Clean-machine validation.** The protocol on the owner's second PC (no compiler, no `private/`, no earlier checkout), the 6,000-frame control and the build-time measurement. Graduates once the Preparer flow is specified.
- **README update (small chore, executed here).** Real status, Windows only, accepted dump hashes, build time, privacy promise, credits. Waits for the hash list, the measured build time and the poses decision.
- **GitHub Issues template (small chore, executed here).** Asks for hashes and logs and forbids attaching game files. Graduates with the Preparer log format. Enabling Issues is a publication act and stays out of scope.
- **Final cut into specs.** In which order the Preparer, the decryption, the poses install and the test split go through `/to-spec`.

_PT-BR:_

- _**Fluxo do preparador.** Pontos de retomada do build, exibição de progresso, formato do log (precisa levar hashes e nenhum byte de jogo), a etapa de verificação de 6.000 quadros, o desenho do zip com Python portátil e do lançador `.cmd`. Leva também do ticket 09: manifesto de SHA-256 por arquivo para os commits do port e do toolkit, mensagens distintas para "arquivo sumiu" e "arquivo mudou", ler o `verify.log` em vez do código de saída, embutir o NumPy no Python sem pip. Vira ticket quando o [Preparer workspace model](tickets/10-preparer-workspace-model.md) e o [Port or toolkit source loss](tickets/15-port-and-toolkit-source-loss.md) estiverem fechados (o [Pinned portable tools](tickets/09-pinned-portable-tools-and-downloads.md) já fechou)._
- _**Entregar a decifragem ao `/to-spec`.** O que a spec precisa conter além do que a [pesquisa sobre a decifragem do MAME](tickets/05-mame-decryption-of-svc-donor-files.md) achar (entradas sintéticas de teste, o contrato byte a byte com o ticket 06 do base-direction)._
- _**Instalação dos poses e guarda do pre-commit.** Como a pasta dos poses é guardada, creditada e liberada pela guarda. Vai ao `/to-spec` sem pergunta nenhuma ao dono sobre os poses._
- _**Implementação da divisão dos testes.** Vira ticket depois do [Release test gate](tickets/12-release-test-gate.md)._
- _**Validação em máquina limpa.** O protocolo no segundo PC do dono (sem compilador, sem `private/`, sem checkout anterior), o controle de 6.000 quadros e a medição do tempo de build. Vira ticket quando o fluxo do preparador estiver especificado._
- _**Atualização do README (tarefa pequena, executada aqui).** Estado real, só Windows, hashes dos dumps aceitos, tempo de build, promessa de privacidade, créditos. Espera a lista de hashes, o tempo de build medido e a decisão sobre os poses._
- _**Modelo do GitHub Issues (tarefa pequena, executada aqui).** Pede hashes e logs e proíbe anexar arquivos de jogo. Vira ticket com o formato do log do preparador. Habilitar o Issues é ato de publicação e fica fora do escopo._
- _**Corte final em specs.** Em que ordem o preparador, a decifragem, a instalação dos poses e a divisão dos testes passam pelo `/to-spec`._

## Out of scope

- Publishing: the push, the `v0.1.0-preview` tag and archive, enabling GitHub Issues. They come after this map and only with the owner's express authorization (assessment, pending item 9). / _Publicação: o push, a tag e o arquivo `v0.1.0-preview`, habilitar o GitHub Issues. Vêm depois deste mapa e só com autorização expressa do dono (avaliação, pendência 9)._
- Closing the five basic combat tickets themselves. They stay in `docs/specs/special-ops-basic-combat/`; this map only decides the gate. / _Fechar os cinco tickets de combate básico em si. Ficam em `docs/specs/special-ops-basic-combat/`; este mapa só decide o portão._
- The non-blocking cleanup: research branches, stale worktrees, the repository root, the docs index, `CONTRIBUTING`, disk space under `private/`. / _A limpeza não bloqueante: branches de pesquisa, worktrees antigos, pasta raiz, índice dos docs, `CONTRIBUTING`, espaço em disco em `private/`._
- Crop Adjuster and Color Edit, their tests, and Linux and macOS. / _Crop Adjuster e Color Edit, os testes deles, e Linux e macOS._
