# The roadmap dashboard is regenerated before every commit

The owner opens the roadmap dashboard, `ROADMAP.html` at the repository root, directly in a browser. The dashboard is generated from the Markdown tracker. A versioned Git hook regenerates it before each commit so the dashboard reflects tracker changes as agents commit their work.

The hook lives in `tools/git-hooks/pre-commit` and is enabled once per clone with `git config core.hooksPath tools/git-hooks`. Worktrees share that setting. From any checkout or worktree, the hook runs the main checkout's generator, which reads the main checkout's tracker plus the claims saved in every worktree, so commits made in parallel all refresh the same dashboard. The hook never blocks a commit: if Python or the generator fails, it prints a warning and the commit goes on. To refresh the dashboard on demand, run `python tools/roadmap/build_roadmap.py` from the repository root and reload the browser tab.

Git ignores both `ROADMAP.html` and the generated copy at `private/roadmap/roadmap.html`. This avoids merge conflicts and large diffs from a generated file that every parallel branch would otherwise change. Update the Markdown tracker to change what the dashboard shows.

Consequences: a fresh clone needs the one-time `git config` above, and `AGENTS.md` says so. An agent that commits with hooks disabled (`--no-verify`, or a tool that bypasses hooks) runs `python tools/roadmap/build_roadmap.py` itself before reporting completion. A commit takes about one second longer.

## O painel do roadmap é regenerado antes de cada commit

O dono abre o painel do roadmap, `ROADMAP.html` na raiz do repositório, direto no navegador. O painel é gerado a partir dos arquivos Markdown do tracker. Um hook versionado do Git regenera o painel antes de cada commit para refletir as alterações conforme os agentes fazem seus commits.

O hook fica em `tools/git-hooks/pre-commit` e é ligado uma vez por clone com `git config core.hooksPath tools/git-hooks`. As worktrees compartilham essa configuração. De qualquer checkout ou worktree, o hook roda o gerador do checkout principal, que lê os tickets do checkout principal e os claims salvos em todas as worktrees; assim, commits feitos em paralelo atualizam o mesmo painel. O hook nunca impede um commit: se o Python ou o gerador falharem, ele mostra um aviso e o commit segue. Para atualizar o painel sob demanda, rode `python tools/roadmap/build_roadmap.py` a partir da raiz do repositório e recarregue a aba do navegador.

O Git ignora tanto o `ROADMAP.html` quanto a cópia gerada em `private/roadmap/roadmap.html`. Isso evita conflitos de merge e diffs grandes de um arquivo gerado que seria alterado em todas as branches paralelas. Para mudar o que o painel mostra, atualize os arquivos Markdown do tracker.

Consequências: um clone novo precisa do `git config` acima uma vez, e o `AGENTS.md` diz isso. Um agente que commitar com os hooks desligados (`--no-verify` ou uma ferramenta que ignore hooks) roda `python tools/roadmap/build_roadmap.py` antes de informar a conclusão. Cada commit leva cerca de um segundo a mais.
