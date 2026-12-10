# Handoff to the Basic Combat Import Stage

_PT-BR: passagem de bastão da spec de diagnóstico do trio para a futura etapa de Combate Básico. A versão em português vem depois da inglesa._

[Parent specification](spec.md) · [Ticket 04](issues/04-integrated-rehearsal-proof-and-combat-handoff.md)

Basic Combat (movement, defense, hit reactions, basic buttons, hitboxes/hurtboxes/pushboxes and their Route F sounds) opens only after [Standing Idle ticket 04](../special-ops-idle-stance/issues/04-declarations-playbook-skill-and-counts.md) closes. This page is the input its `/wayfinder` → `/to-spec` should start from. It records facts and constraints; the order of Basic Combat tickets is the owner's decision, except the KO priority below, which the owner already set.

## 1. Owner priority: KO lie-down and KO exit first

On 2026-12-02 the owner played `cand-safety-guards` (byte-identical to `cand-hardened`) and found that when a fighter's HP reaches zero (`DOWN` / KO), `FALLBACK_HANDLER` returns the KO'd fighter to Standing Idle (`$000`) instead of completing the KO lie-down and leaving the match / calling the next teammate (`$03F`). The round stalls on `DOWN`. By owner direction, KO animations and the KO exit / next-teammate lifecycle are brought forward to the start of Basic Combat.

What is known: the KO state the engine forces is one of the unimplemented slots that now point to `FALLBACK_HANDLER`, and `FALLBACK_HANDLER` recovers every forced entry the same way (cleanup → `COMMIT_STATE(0)`). What is not yet established: which KO/lie-down states and which engine routine performs the `$03F` exit. Measure both against KOF 2003's stock fighters and SVC before designing the fix; do not special-case KO inside the guard.

## 2. Systemic error patterns found across the trio

Each pattern repeated on Guile, Dhalsim and Chun-Li, so it belongs to the shared pipeline. Every future Imported Character inherits it unless the pipeline prevents it.

| # | Pattern | Seen as | Where it was fixed | Rule for Basic Combat |
|---|---|---|---|---|
| P1 | **Placeholder animation index.** A universal matrix row points at a plausible but wrong SVC animation. | Crouch played the crouching guard (`$20–$22` instead of `$15/$17/$16`); standing turn used guard start `$1A`. | Ticket 02: `MappingStatus` on every row of `kof_compiler.py`; `round_tables` refuses `UNVERIFIED` rows. | Promote a row to `VERIFIED` only with the SVC program address that requests it (`SVC_ENGINE_ANIMATION_SITES`). Guard rows `$029–$02E` are still `UNVERIFIED`; the guard family is recorded in `SVC_ENGINE_GUARD_SITES` (start/hold/end, second set when the opponent's `+$EE` > 1). |
| P2 | **Catch-all handler trap.** A looping handler fills unimplemented slots without honouring the engine's state contract. | Hits, rolls, normals and Quick Shift froze the fighter: `H_IDLE` never resets `+$20` nor clears lock/hitstop flags. | Ticket 03: `FALLBACK_HANDLER` replaces `H_IDLE` in every unimplemented slot. | A measured handler must leave its state the way authentic KOF 2003 handlers do (commit the next state, clear its own flags). Never fill a slot with a looping handler. |
| P3 | **Inherited Template Fighter data.** Per-ID engine tables default to Ash Crimson (slot `$00`) for new slots. | Quick Shift spent a stock through Ash's command lists (`$79872`/`$798F2`, `SPEND_STOCKS` before `COMMIT_STATE`); Ash's specials and supers were reachable. | Ticket 03: `COMMAND_GUARD` blocks the inherited lists for registered imports. | Before a stage turns on a reader of any per-fighter-ID table, prove the imported slots do not fall back to Ash's entry (ADR 0005). `stage_guard.py` names native dispatch from `match_install.COMMAND_LISTS` as the replacement for this guard. |
| P4 | **Half-wired state.** A handler is installed while its measured data is missing. | Walk animated in place (`Δx = 0`): `H_WALK_FWD/BACK` ran with `CMD_NONE` in step 0. Walk speed lives in step 0 as a `CMD_VELOCITY_SET` command, not in `rows.bin` (which carries attack/hit properties `+$E0..+$E6`). | Ticket 03: `UNIMPLEMENTED_LOCOMOTION_STATES = {$001, $002}`; `round_tables` refuses them. | A state is installed only when its animation is `VERIFIED` **and** its physics are measured against SVC. Remove a state from `UNIMPLEMENTED_LOCOMOTION_STATES` in the same change that adds its measured velocity. |
| P5 | **Scanner side effects before commit.** `INPUT_SCAN` (`$024280`) mutates direction/jump/posture scratch flags before it commits. | Refusing a state could leave stale scratch flags. | Ticket 03: `PRE_COMMIT_GUARD` restores `+$D4`, `+$D7`, `+$DE` bit 2 and `+$DF` when it refuses. | Any new hook on the input path restores what the scanner already changed, or runs before it changes it. |
| P6 | **Hit lifecycle flags outlive `COMMIT_STATE(0)`.** | The hit path sets hitstop/hitstun flags (`+$D8` bit 3, `+$15D`, `+$DB` bit 0); `COMMIT_STATE(0)` does not clear `+$D8` bit 3. | Ticket 03: `FALLBACK_HANDLER` clears `+$D8` bit 3, `+$0E` bit 1, `+$CE`, `+$15D` and `+$15A` itself and calls the engine's hit-exit helper `$04055E`, which clears `+$DB` bit 0, `+$0C` bit 0 and the command buffer flags. | Measured hit reactions exit through `$04055E` and clear hitstop as stock handlers do; test it with the `hit` scenario. |
| P7 | **Over-recovery of lifecycle states.** The guard recovers a state whose engine contract is to end the fighter's participation. | KO/DOWN returned to `$000` (section 1). | Not fixed (out of scope here, owner priority for Basic Combat). | The guard is a safety net for states that may return to neutral. A state that must leave the match (KO, lie-down, `$03F`) needs its measured implementation, not a recovery. |

## 3. Contract: pre-stage guard vs. measured implementation

**Measured layer (owned by Import Stages):** verified rows of the universal matrix in `kof_compiler.py` (`VERIFIED` with an SVC address, or `OWNER_APPROVED`), states installed by `round_fighter.round_tables`, step-script physics measured against SVC, `rows.bin` hit data, collision boxes, Fighter Declarations and Route F sounds.

**Guard layer (temporary, removable):** only [`stage_guard.py`](../../../tools/kof2003/import_slot/stage_guard.py), in fixed ROM `$0BA140`–`$0BA29F`:

- `FALLBACK_HANDLER` (`$0BA140`): default handler of every unimplemented state slot;
- `COMMAND_GUARD` (`$0BA1A0`, hook at `$029462`): blocks Ash's inherited command lists for registered imports;
- `PRE_COMMIT_GUARD` (`$0BA1E0`, hook at `$024340`): refuses player-initiated states (`< $0D0`) whose slot still points to `FALLBACK_HANDLER`; forced reactions (`>= $0D0`) enter it;
- `UNIMPLEMENTED_LOCOMOTION_STATES = {$001, $002}`: walk with verified animation but unmeasured speed.

**Rules:**

1. Replacing a state's entry in `state.bin` with a measured handler takes that state out of both `FALLBACK_HANDLER` and `PRE_COMMIT_GUARD` in one place. No other file changes to retire a guard for that state.
2. No guard writes physics: no velocity, box or `rows.bin` value is ever created in the guard layer or in a Fighter Declaration to make a state "work".
3. `COMMAND_GUARD` is one hook; `stage_guard.py` names native command dispatch reading `match_install.COMMAND_LISTS` as what replaces it.
4. The guard layer never special-cases a fighter or a state ID. If a state needs different behaviour, it needs its measured implementation (pattern P7).
5. `match_install.py` installs the guard whenever a fighter's `state.bin` still references `FALLBACK_HANDLER`, so the guard stays in the image while any Imported Character has an unimplemented state.

## 4. How each Basic Combat ticket proves itself

- Start from `cand-hardened` (below). Build twice and compare all 20 ROM hashes; keep `271-v1c.v1`, `271-v2c.v2`, `271-m1c.m1` and the `$016CC2` sound table stock.
- The fault harness `match.trio_fault_replay` is the regression floor. Today its scenarios assert *guard* outcomes (`forward`/`back`: no walk in place; `roll`/`normal-*`/`hit`: back in Standing Idle; `quick-shift`: zero stock spent, the normal team switch happens; `up`: `OBS`, an observation rather than a pass or fail, with control retained). `crouch` already asserts a measured outcome (neutral crouch poses taken from SVC). A ticket that installs a measured state changes that scenario's expectation to the measured behaviour in the same change, red first, and leaves every other scenario green.
- Keep `idle_native_replay` 6/6, `idle_proof` 16/16, `intro_proof --order-frame 4280` 3/3 (inspect the three PNGs), `test_route_f_trio_runtime.py` 3/3 against a fresh `--unvoiced` control, and `python -m pytest tools/kof2003 tools/roadmap` green.
- From Basic Combat ticket 02 on, also keep `match.last_fighter_replay` green: 42 native cases of the last fighter's KO, the imported win pose, the time-over loss and the draw, for each trio fighter on both sides.

## 5. Verified hardened baseline

`private/work/trio-runtime-faults/cand-hardened/` (ticket 04, 2026-12-02), built from commit `12bb35f` with `prepare_trio_route_f.py` from the approved Selection; second build `cand-hardened-repeat`, unvoiced control `cand-hardened/control`.

- 20/20 ROM files identical across both builds and identical to the owner-approved `cand-safety-guards`; generated C identical too. `271-pd.bin` SHA-256 `7c2b94922a03a4a50c1c28545d90afa013360f45acbb97a4884c9ac985ee6cf0`; `route-f.bin` SHA-256 `9076871beac3547a4274ead1db884e119908ec5eddd86dc765ab37f8d3f5ef6d`; `$016CC2` table SHA-256 `5c2278f9386921b640aa4e49363e5ff31b82dca5d957217d4a72bacc642913f9` (stock).
- Native player: built with the probe and YM trace options, same configuration as `cand-safety-guards`. Both stay inert unless their environment variables are set; the launcher sets none.
- `Jogar-Ensaio.cmd` opens it.

---

## Português (Brasil)

O Combate Básico (movimentação, defesa, apanhar, botões básicos, caixas hitbox/hurtbox/pushbox e seus sons na Rota F) só abre depois que o [ticket 04 da Postura Parada](../special-ops-idle-stance/issues/04-declarations-playbook-skill-and-counts.md) fechar. Esta página é o ponto de partida do `/wayfinder` → `/to-spec` dessa etapa. Ela registra fatos e restrições; a ordem dos tickets do Combate Básico é decisão do dono, exceto a prioridade do KO abaixo, que ele já definiu.

### 1. Prioridade do dono: queda de KO e saída por nocaute primeiro

Em 02/12/2026 o dono jogou o `cand-safety-guards` (idêntico byte a byte ao `cand-hardened`) e viu que, quando a vida zera (`DOWN` / KO), `FALLBACK_HANDLER` devolve o lutador nocauteado à Postura Parada (`$000`) em vez de concluir a queda de KO e sair da partida / chamar o próximo parceiro (`$03F`). A rodada trava em `DOWN`. Por decisão do dono, as animações de KO e o ciclo de saída / próximo parceiro vêm no começo do Combate Básico.

Já se sabe que o estado de KO forçado pelo motor é um dos slots não implantados que hoje apontam para `FALLBACK_HANDLER`, e que essa guarda recupera toda entrada forçada do mesmo jeito (limpeza → `COMMIT_STATE(0)`). Ainda falta medir quais estados de KO/queda existem e qual rotina do motor faz a saída `$03F`, nos lutadores originais do KOF 2003 e no SVC, antes de desenhar a correção. Não criar exceção para o KO dentro da guarda.

### 2. Padrões de erro sistêmicos do trio

Cada padrão se repetiu em Guile, Dhalsim e Chun-Li, então é do pipeline compartilhado; todo novo Personagem Importado o herda se o pipeline não impedir.

- **P1 — Índice de animação provisório:** linha da matriz apontando para uma animação plausível mas errada (agachar exibia a defesa agachada; a virada em pé usava o início da defesa). Corrigido no ticket 02 com `MappingStatus` e recusa de linhas `UNVERIFIED`. Regra: só promover a `VERIFIED` com o endereço do SVC que pede a animação. As linhas de defesa `$029–$02E` seguem não verificadas.
- **P2 — Armadilha do handler genérico:** um handler em laço preenchendo slots não implantados sem cumprir o contrato do motor (`H_IDLE` não reseta `+$20` nem limpa as flags). Corrigido no ticket 03 com `FALLBACK_HANDLER`. Regra: um handler medido sai do estado como os handlers originais do KOF 2003.
- **P3 — Dados herdados do Lutador-molde:** tabelas por ID que caem no Ash (slot `$00`) para slots novos; o Quick Shift gastava barra pelas listas do Ash. Corrigido no ticket 03 com `COMMAND_GUARD`. Regra: antes de ligar o leitor de qualquer tabela por lutador, provar que os importados não caem na entrada do Ash (ADR 0005).
- **P4 — Estado meio-ligado:** handler instalado sem os dados medidos; a velocidade de andar fica no passo 0 (comando `CMD_VELOCITY_SET`), não no `rows.bin`. Corrigido no ticket 03 com `UNIMPLEMENTED_LOCOMOTION_STATES`. Regra: só instalar um estado com animação `VERIFIED` **e** física medida; tirar o estado da lista na mesma mudança que traz a velocidade medida.
- **P5 — Efeitos colaterais do `INPUT_SCAN` antes do commit:** recusar um estado exige restaurar `+$D4`, `+$D7`, `+$DE` bit 2 e `+$DF`. Regra: todo gancho novo no caminho de entrada restaura o que o scanner já alterou.
- **P6 — Flags do ciclo de golpe sobrevivem ao `COMMIT_STATE(0)`:** ele não limpa `+$D8` bit 3; o `FALLBACK_HANDLER` limpa hitstop e travas e chama o auxiliar `$04055E`, que limpa `+$DB` bit 0. Regra: reações medidas saem por `$04055E` como as originais; conferir com o cenário `hit`.
- **P7 — Recuperação excessiva de estados de ciclo de vida:** a guarda recupera um estado cujo contrato é tirar o lutador da luta (KO/DOWN → `$000`). Não corrigido aqui; é a prioridade do dono no Combate Básico. Regra: estado que precisa sair da partida exige implementação medida, não recuperação.

### 3. Contrato: guarda provisória × implementação medida

**Camada medida (das Etapas de Importação):** linhas verificadas da matriz do `kof_compiler.py` (`VERIFIED` com endereço do SVC, ou `OWNER_APPROVED`), estados instalados pelo `round_fighter.round_tables`, física de step script medida no SVC, dados de golpe do `rows.bin`, caixas, Declarações do Lutador e sons da Rota F.

**Camada de guarda (provisória e removível):** só o [`stage_guard.py`](../../../tools/kof2003/import_slot/stage_guard.py), em ROM fixa `$0BA140`–`$0BA29F`: `FALLBACK_HANDLER` (`$0BA140`), `COMMAND_GUARD` (`$0BA1A0`, gancho em `$029462`), `PRE_COMMIT_GUARD` (`$0BA1E0`, gancho em `$024340`, recusa estados do jogador `< $0D0`; reações forçadas `>= $0D0` entram na guarda) e `UNIMPLEMENTED_LOCOMOTION_STATES`.

**Regras:** (1) trocar a entrada de um estado no `state.bin` por um handler medido tira esse estado das duas guardas num único ponto; (2) nenhuma guarda escreve física, caixa ou valor de `rows.bin`, nem na Declaração do Lutador; (3) o `COMMAND_GUARD` é um único gancho, e o `stage_guard.py` indica o despacho nativo por `match_install.COMMAND_LISTS` como seu substituto; (4) a guarda nunca abre exceção por lutador ou por estado; (5) o `match_install.py` instala a guarda sempre que algum `state.bin` ainda aponta para `FALLBACK_HANDLER`.

### 4. Como cada ticket do Combate Básico se prova

Partir do `cand-hardened`, montar duas vezes e comparar os 20 hashes, mantendo som original e a tabela `$016CC2`. O harness `match.trio_fault_replay` é o piso de regressão: hoje ele verifica os resultados da guarda (frente/trás sem andar no lugar; esquiva, normais e apanhar de volta à Postura Parada; Quick Shift sem gastar barra e com a troca normal; cima como `OBS`, uma observação e não um aprovado/reprovado, com controle mantido), e o `crouch` já verifica o resultado medido; o ticket que instala um estado medido troca a expectativa daquele cenário pelo comportamento medido na mesma mudança (vermelho primeiro) e mantém os demais verdes. Manter `idle_native_replay` 6/6, `idle_proof` 16/16, `intro_proof` 3/3 (inspecionando os PNGs), `test_route_f_trio_runtime.py` 3/3 contra um controle `--unvoiced` novo e a suíte `pytest` verde. A partir do ticket 02 do Combate Básico, manter também verde o `match.last_fighter_replay`: 42 casos nativos de KO do último lutador, pose de vitória do importado, derrota no tempo e empate, para cada lutador do trio nos dois lados.

### 5. Base blindada verificada

`private/work/trio-runtime-faults/cand-hardened/` (ticket 04, 02/12/2026), montado do commit `12bb35f` com `prepare_trio_route_f.py` a partir da Seleção aprovada; segunda montagem `cand-hardened-repeat` e controle sem voz `cand-hardened/control`. Os 20 arquivos são idênticos entre as duas montagens e ao `cand-safety-guards` aprovado pelo dono, assim como o C gerado (hashes completos na seção 5 em inglês). O player tem as opções de sonda e YM trace, inertes sem as variáveis de ambiente. O `Jogar-Ensaio.cmd` abre esse candidato.
