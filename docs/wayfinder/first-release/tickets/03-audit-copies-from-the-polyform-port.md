---
id: "03"
title: "Audit tracked files for code copied from the PolyForm port"
label: wayfinder:task
mode: AFK
status: open
assignee:
blocked_by: []
research:
---

# 03 Audit tracked files for code copied from the PolyForm port

## Question

Does any tracked file of this repository contain code copied from the KOF 2003 port (PolyForm Noncommercial 1.0.0)? The [assessment](../../../release/first-release-assessment.md) says nothing from the port's `tools/decrypt.c` or from the Metal Slug 5 recomp is copied, but no audit backs that up, and the licensor line in the project's `LICENSE` depends on it.

- Get the pinned port checkout (port commit `196b3f8e…`, see `docs/specs/first-svc-character-import/native-mvs-windows.md`) **outside the repository or under `private/`**, never inside the tracked tree. Reading third-party code is fine; copying it into the repository is not (`AGENTS.md`).
- Compare the tracked `src/`, `tools/` and tests against it: long identical lines, identical function bodies, identical comments and identifiers that are not obvious names. Also check the files named in the assessment's blocker list.
- Record, per finding: the repository path, the port path, the size of the overlap in lines, and whether it looks like a copy, a shared standard idiom or a name that only looks alike. Do not paste the code into the finding.
- Verdict: clean, or the list of files that need a decision (a notice, a rewrite or an owner call). The decision is not taken here.

### Português (Brasil)

Algum arquivo versionado deste repositório contém código copiado do port de KOF 2003 (PolyForm Noncommercial 1.0.0)? A [avaliação](../../../release/first-release-assessment.md) diz que nada do `tools/decrypt.c` do port nem do Metal Slug 5 recomp foi copiado, mas nenhuma auditoria sustenta isso, e a linha do titular no `LICENSE` do projeto depende dela.

- Obter o checkout fixo do port (commit `196b3f8e…`, veja `docs/specs/first-svc-character-import/native-mvs-windows.md`) **fora do repositório ou dentro de `private/`**, nunca dentro da árvore versionada. Ler código de terceiros pode; copiar para o repositório não (`AGENTS.md`).
- Comparar `src/`, `tools/` e os testes versionados com ele: linhas longas idênticas, corpos de função idênticos, comentários e identificadores idênticos que não sejam nomes óbvios. Conferir também os arquivos citados na lista de obstáculos da avaliação.
- Registrar, por achado: o caminho no repositório, o caminho no port, o tamanho da coincidência em linhas e se parece cópia, idioma padrão compartilhado ou nome parecido por acaso. Não colar o código no achado.
- Veredito: limpo, ou a lista de arquivos que precisam de decisão (aviso, reescrita ou palavra do dono). A decisão não é tomada aqui.
