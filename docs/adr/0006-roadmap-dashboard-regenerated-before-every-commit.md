# The roadmap dashboard is regenerated before every commit

The owner follows the project through the roadmap dashboard, `private/roadmap/roadmap.html`, which `tools/roadmap/build_roadmap.py` generates from the Markdown tracker. The owner wants it current whenever it is opened, even straight from the browser, so it is regenerated before every commit. A versioned git hook does it, not a rule that agents must remember, because the repository is worked on by several agents from different vendors, often at the same time, and a remembered rule is the step that gets skipped.

The hook lives in `tools/git-hooks/pre-commit` and is enabled once per clone with `git config core.hooksPath tools/git-hooks`. Worktrees share that setting. From any checkout or worktree, the hook runs the main checkout's generator, which reads the main checkout's tracker plus the claims saved in every worktree, so commits made in parallel all refresh the same dashboard. The hook never blocks a commit: if Python or the generator fails, it prints a warning and the commit goes on. `Abrir-Roadmap.cmd` also regenerates the dashboard each time it opens it.

The generated HTML stays out of git, under `private/`. If it were committed, every parallel branch would change the same generated file and almost every merge would conflict on it, and its large diffs would bury the real changes. The Markdown tracker remains the only source; nobody edits the HTML.

Consequences: a fresh clone needs the one-time `git config` above, and `AGENTS.md` says so. An agent that commits with hooks disabled (`--no-verify`, or a tool that bypasses hooks) runs `python tools/roadmap/build_roadmap.py` itself before reporting completion. A commit takes about one second longer.

## O painel do roadmap é regenerado antes de cada commit

O dono acompanha o projeto pelo painel do roadmap, `private/roadmap/roadmap.html`, que o `tools/roadmap/build_roadmap.py` gera a partir dos tickets em Markdown. O dono quer o painel atualizado sempre que o abrir, mesmo direto pelo navegador, então ele é regenerado antes de cada commit. Quem faz isso é um hook de git versionado, e não uma regra que os agentes precisam lembrar: o repositório é trabalhado por vários agentes de fornecedores diferentes, muitas vezes ao mesmo tempo, e uma regra de memória é justamente o passo que acaba pulado.

O hook fica em `tools/git-hooks/pre-commit` e é ligado uma vez por clone com `git config core.hooksPath tools/git-hooks`. As worktrees compartilham essa configuração. De qualquer checkout ou worktree, o hook roda o gerador do checkout principal, que lê os tickets do checkout principal e os claims salvos em todas as worktrees; assim, commits feitos em paralelo atualizam o mesmo painel. O hook nunca impede um commit: se o Python ou o gerador falharem, ele mostra um aviso e o commit segue. O `Abrir-Roadmap.cmd` também regenera o painel toda vez que o abre.

O HTML gerado fica fora do git, em `private/`. Se fosse versionado, cada branch paralela alteraria o mesmo arquivo gerado, quase todo merge daria conflito nele, e os diffs grandes esconderiam as mudanças reais. Os tickets em Markdown continuam sendo a única fonte; ninguém edita o HTML.

Consequências: um clone novo precisa do `git config` acima uma vez, e o `AGENTS.md` diz isso. Um agente que commitar com os hooks desligados (`--no-verify` ou uma ferramenta que ignore hooks) roda `python tools/roadmap/build_roadmap.py` antes de informar a conclusão. Cada commit leva cerca de um segundo a mais.
