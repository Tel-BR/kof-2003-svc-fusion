---
title: "Guile's specials, with Sonic Boom first and the shared specials patterns"
triage: ready-for-agent
status: open
assignee: claude
touches: [rehearsal, program-rom, graphics-rom, sound-rom, import-tools]
---

# 01 Guile's specials, with Sonic Boom first and the shared specials patterns

[Parent specification](../spec.md) · Deliveries 1 and 2 of 4

## What to build

When the player enters one of Guile's special commands, Guile performs the SVC move: the Sonic Boom leaves his hand at SVC's spawn point and travels at SVC's speed, the Somersault Kick rises with SVC's boxes, and every other special in his SVC inventory, aerial ones included, works on both sides. Today pressing a special command in `cand-win` does nothing, because `COMMAND_GUARD` keeps Guile away from Ash's inherited command lists and nothing replaces it.

This ticket covers the spec's deliveries 1 and 2 in one ticket (owner, 2026-12-10, because Guile is already well mapped). It works in two steps:

1. **Sonic Boom end to end, as an internal checkpoint.** Build every generic mechanism of the stage on this one move: Guile's own command records in the per-ID command table (charge by Ash's rule), the first Native Dispatch Hooks for a fighter (one shared module for special states and projectiles, one Guile module, entered into the native player the way Route F is), the hooked-address registry the `--verify` oracle skips, the KOF 2003 projectile object created through the stock helpers, damage by SVC's fraction of maximum life, stock chip and gauge, Route F sound, anchor measurement, the declaration-driven specials runner and the clip tool. Hand the owner the Sonic Boom side-by-side clip and wait for approval before step 2.
2. **The rest of Guile.** Add his remaining specials, aerial ones included, as Fighter Declaration rows on top of those patterns. Hand over all clips at once as one clip sheet, then the Rehearsal.

Start from `cand-win` and the [Basic Combat playbook](../../../playbooks/basic-combat.md). Guile's existing research is a lead, not a source: [guile-adelheid ticket 28](../../../wayfinder/guile-adelheid-slot/tickets/28-guile-svc-reader-inventory.md) (what SVC reads by Guile's ID) and the [Guile SVC research](../../first-svc-character-import/research-guile-svc.md). Reconfirm every value in the one MAME 0.289 capture this ticket makes. The legacy Guile material (archived prototype hooks, the template-era moveset module, the compiler's old Guile special table that maps the Sonic Boom to Ash child objects) is not a source at all.

_PT-BR: Quando o jogador faz um comando de especial do Guile, ele executa o golpe do SVC: o Sonic Boom sai da mão no ponto do SVC e anda na velocidade do SVC, o Somersault Kick sobe com as caixas do SVC, e todos os outros especiais do inventário do SVC, inclusive aéreos, funcionam nos dois lados. Hoje, no `cand-win`, apertar um comando de especial não faz nada, porque o `COMMAND_GUARD` afasta o Guile das listas herdadas do Ash e nada as substituiu. Este ticket junta as entregas 1 e 2 da spec (dono, 10/12/2026, porque o Guile já está bem mapeado) em dois passos: (1) **Sonic Boom de ponta a ponta, como marco interno**: criar todos os mecanismos genéricos da etapa nesse golpe (registros de comando próprios na tabela por ID com a carga do Ash, primeiros Ganchos Nativos de Despacho com um módulo compartilhado e um do Guile entrando no player como a Rota F, registro de endereços que o `--verify` ignora, objeto de projétil do KOF 2003 pelos helpers originais, dano pela fração da vida do SVC, raspão e barra originais, som pela Rota F, medição de âncoras, executor de especiais gerado da declaração e ferramenta de clipe), entregar o clipe lado a lado do Sonic Boom e esperar a aprovação do dono antes do passo 2; (2) **o resto do Guile**: os demais especiais, inclusive aéreos, como linhas da Declaração do lutador, com todos os clipes numa folha só e depois o Ensaio. Partir do `cand-win` e do roteiro do Combate Básico. A pesquisa existente do Guile (ticket 28 do mapa guile-adelheid e a pesquisa do Guile no SVC) é pista, não fonte: reconfirmar cada valor na única captura do MAME 0.289 deste ticket. O material legado do Guile não é fonte de jeito nenhum._

## Blocked by

None (can start immediately).

## Acceptance criteria

- [ ] **Baseline first.** The full battery runs once on `cand-win` before any Sonic Boom work (every native battery, every Route F runtime test, `idle_proof`, `intro_proof`, the rest of `trio_fault_replay`, full suite). Failures are fixed or recorded in this ticket. That run is the stage's baseline.
- [ ] **One measurement pass.** A single MAME 0.289 capture of Guile, both sides, records his whole special inventory (command, strengths, state sequence, animations with their requesting SVC addresses, boxes, spawned objects, spawn point, speed, trajectory, sound cues, ADR 0003 cancel permissions) into one private record, with `VERIFIED RUNTIME` / `VERIFIED STATIC` / `HYPOTHESIS` labels. Supers, the Exceed and the charge-super input are noted only if the same capture shows them. Each difference from ticket 28 or the Guile research is explained.
- [ ] **Red first:** the new specials runner (beside `guard_replay` and `last_fighter_replay`, sharing their session and input-script tools) has one scenario per special, strength and side, generated from the Fighter Declaration rows, plus stock clash controls with Kyo. They fail on `cand-win`.
- [ ] Commands: KOF 2003's reader accepts each special with stock input windows, special-over-normal priority and Ash's charge rule (kept or lost as for a stock charge fighter). `COMMAND_GUARD` still blocks Ash's directories; Quick Shift and template supers stay unreachable. Any parameter taken from a stock fighter is named and read from the supplied program at build time (ADR 0005).
- [ ] Each special is a state in Guile's own state table with `VERIFIED` matrix rows and the requesting SVC address recorded; it leaves the guard in the same change that installs it. Logic the tables cannot express runs in the Native Dispatch Hooks (ADR 0004), identified by slot ID only, and `--verify` skips exactly the registered addresses.
- [ ] Sonic Boom: both strengths, both sides. Spawn point and sprite anchors match SVC frame by frame (stored with their SVC source address); speed and trajectory match SVC; clash with a stock projectile, one projectile at a time, and the outcome when Guile is hit follow stock KOF 2003.
- [ ] Damage keeps SVC's fraction of maximum life with KOF 2003 modifiers; chip, gauge and other attack properties match most stock fighters for a comparable special. Hits lead into the installed reactions and knockdowns. Cancels follow ADR 0003 only; no special-to-special cancel, no Super Cancel.
- [ ] Each special's own voice and effects play through Route F, proven one cue at a time against a silent twin and an `--unvoiced` control. Projectile hit, block and clash sounds are the stock shared effects. Stock sound ROMs and the `$016CC2` table stay stock.
- [ ] Every special leaves Guile controllable when it ends, is blocked or is interrupted, on both sides and with the CPU, and aerial specials land correctly.
- [ ] **Sonic Boom checkpoint:** the owner approves the Sonic Boom side-by-side clip (lossless WebP, boxes drawn, aligned by telemetry, frame JSON beside it) before the remaining specials are built.
- [ ] The remaining specials add declaration rows; any new mechanism is called out here with the reason.
- [ ] **Hand-off tier** green: this ticket's scenarios and matrix tests, one smoke scenario per earlier behavior per fighter on both sides, one Route F cue, two builds with 20 identical ROM hashes.
- [ ] Owner proof: one clip sheet with every remaining special (one file per move, one run of the clip tool), then the owner plays Guile in Rehearsal. The shortcut is repointed as `parallel-work.md` step 5 allows.
- [ ] `docs/agents/parallel-work.md` describes the new hook modules under `program-rom`, in the same commit that adds them.
- [ ] Stage counts (T/E/R/I) recorded in the Resolution, split between the checkpoint and the rest of Guile.
- [ ] No game data or derived assets are committed outside `private/`; no code from the failed Guile prototypes is reused.

_PT-BR:_

- _[ ] **Linha de base primeiro.** A bateria completa roda uma vez no `cand-win` antes de qualquer trabalho no Sonic Boom; falhas são corrigidas ou registradas aqui._
- _[ ] **Uma passada de medição.** Uma captura do Guile no MAME 0.289, nos dois lados, registra todo o inventário de especiais num registro privado, com os rótulos de verificação. Supers, Exceed e comando dos supers de carga só se a mesma captura mostrar. Cada diferença em relação ao ticket 28 ou à pesquisa do Guile é explicada._
- _[ ] **Vermelho primeiro:** o executor de especiais tem um cenário por especial, força e lado, gerado das linhas da declaração, mais os controles de choque com o Kyo; falham no `cand-win`._
- _[ ] Comandos pelo leitor do KOF 2003 (janelas, prioridade, carga do Ash); `COMMAND_GUARD` continua bloqueando as listas do Ash; parâmetros de originais lidos do programa na montagem (ADR 0005)._
- _[ ] Cada especial é um estado da tabela própria do Guile, com linhas `VERIFIED` e endereço do SVC; sai da guarda na mesma mudança. Lógica fora das tabelas nos Ganchos Nativos, identidade só pelo ID da vaga; `--verify` ignora só os endereços registrados._
- _[ ] Sonic Boom nas duas forças e nos dois lados: ponto de criação e âncoras iguais ao SVC quadro a quadro; velocidade e trajetória do SVC; choque, um por vez e anulação pelas regras do KOF 2003._
- _[ ] Dano pela fração da vida do SVC; raspão, barra e propriedades como os originais; reações e quedas já instaladas; cancelamentos só pela ADR 0003._
- _[ ] Sons próprios pela Rota F, um por vez; sons de choque/acerto/defesa originais; som original intocado._
- _[ ] O Guile volta ao controle ao fim, na defesa ou na interrupção, nos dois lados e com a CPU; especiais aéreos aterrissam direito._
- _[ ] **Marco do Sonic Boom:** o dono aprova o clipe lado a lado antes dos outros especiais._
- _[ ] Os demais especiais entram como linhas da declaração; mecanismo novo é justificado aqui._
- _[ ] Nível *entrega* verde: cenários do ticket, fumaça de cada comportamento anterior por lutador nos dois lados, um som da Rota F, duas montagens com 20 hashes iguais._
- _[ ] Prova do dono: folha de clipes única e depois o Ensaio com o Guile; atalho reapontado conforme o passo 5._
- _[ ] `parallel-work.md` descreve os módulos de gancho em `program-rom`, no mesmo commit._
- _[ ] Contagens T/E/R/I na resolução, separando o marco e o resto do Guile._
- _[ ] Nada dos jogos versionado fora de `private/`; nenhum código das tentativas fracassadas do Guile reaproveitado._
