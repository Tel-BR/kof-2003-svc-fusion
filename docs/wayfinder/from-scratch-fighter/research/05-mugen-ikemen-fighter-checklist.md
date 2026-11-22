# Research — What a MUGEN / IKEMEN GO fighter needs, as a checklist for KOF 2003 Imported Characters

_Summary (EN): a fighter works or breaks on its contracts with the engine, not on its files. Every state the engine enters by itself must exist and end (intro, win/lose, get-hit family, guard, landing); every frame a shared handler can request must exist (get-hit and thrown sprites have no fallback); every move returns control; every throw releases its victim on any interruption; every child object dies. For KOF 2003 the imported fighter is almost all data (frames, boxes, parameters) plus Native C Dispatch Hooks for `$070`–`$0BF`, so the most valuable check is a static scan of the fighter's tables against everything the universal handlers can request. The final section maps each MUGEN/IKEMEN requirement to KOF 2003 as "aplica", "aplica com adaptação" or "não aplica". Sources are cited inline. Produced 2026-11-22 for [ticket 05](../tickets/05-prototype-simpler-fighter-in-rehearsal.md); the body is in Brazilian Portuguese._

_Resumo (PT-BR): o corpo abaixo, em português, traz a pesquisa completa e o checklist para o lutador importado no KOF 2003._

---

## Contratos do motor decidem o lutador importado

Um lutador de MUGEN ou IKEMEN GO funciona ou quebra menos pelos golpes próprios e mais pelos **contratos com o motor**. O motor coloca o personagem, por conta própria, em estados fixos: 5900 a cada round, 0 quando a intro acaba, 180/170/175 na vitória, derrota ou empate, 120–155 na guarda e 5000–5210 quando ele apanha. Esses estados e as telas do jogo pedem animações e sprites com números reservados: o bloco de "arremessado" 5000–5072, os retratos 9000,0 e 9000,1 e o grito de KO no som 11,0. A falha típica não é um crash. É um personagem que trava num estado vazio, que fica invisível quando é arremessado ou que deixa o oponente preso nos estados do arremessador. Também são comuns objetos filhos que nunca se destroem e intros que seguram o round. No "Imported Character" construído sobre o motor nativo do The King of Fighters 2003, os **formatos** do MUGEN não se aplicam (.def, .air, .cns, .cmd, .sff, .snd, ZSS), nem os mecanismos de compatibilidade (`mugenversion`, sysvars, `AssertSpecial`). O personagem roda nos handlers compartilhados $000–$06F e $0C0–$2C4, mais hooks em C para os especiais $070–$0BF. Já quase todos os **contratos de comportamento** valem, e vários ficam mais rígidos. Neste porte, o risco se concentra em quatro pontos: os hooks de especiais devolvem o controle, os arremessos sempre soltam o oponente, os BULLET S são limpos e cada quadro universal que os handlers pedem existe. Sistemas que no IKEMEN ficam no código do personagem ou em arquivos globais opcionais (tag, stun, guard crush, rolls, corrida) são nativos no KOF 2003, e aí o importado só fornece quadros e parâmetros. A última seção traz a tabela de verificação item por item.

## Sete arquivos, dois blocos de sprites e um único som reservado

No MUGEN, o personagem é um .def que aponta para os outros arquivos. Na prática, um personagem funcional precisa de `[Info]` com `name`, `mugenversion` e `localcoord` e de `[Files]` com `cmd`, `cns`, `st`, `stcommon`, `sprite`, `anim` e `sound`. É o que traz o personagem de referência Kung Fu Man (KFM) da Elecbyte ([KFM kfm.def](https://github.com/ikemen-engine/Ikemen_GO-Elecbyte-Screenpack/blob/master/chars/kfm/kfm.def)). Dois campos mudam o comportamento, não só o carregamento. Sem `localcoord`, o motor assume 320x240, e a escala do personagem passa a ser `320 / localcoord.x`: constantes, offsets e velocidades são lidos nesse espaço ([char.go](https://github.com/ikemen-engine/Ikemen-GO/blob/master/src/char.go)). Já `mugenversion` só é respeitado como "1.0" ou "1.1"; qualquer outro valor cai no comportamento do WinMUGEN, e definir `ikemenversion` força 1.1 ([common.go](https://github.com/ikemen-engine/Ikemen-GO/blob/master/src/common.go), [compiler.go](https://github.com/ikemen-engine/Ikemen-GO/blob/master/src/compiler.go)). Retirar o `stcommon` apaga todos os estados comuns (parado, andar, pulo, guarda, get-hit), a menos que o personagem defina todos eles. O IKEMEN trata cada entrada de `[Files]` como opcional ([IKEMEN wiki](https://github.com/ikemen-engine/Ikemen-GO/wiki/Character-features)). No MUGEN clássico, a comunidade relata crash quando falta um arquivo listado ([MFG, compilação de crashes](https://mugenguild.com/forum/PHPSESSID.k83d9gsefco5g4peg72li0nv4a/topics/mugen-crashes-compilation-172396.0.html)).

Dois conjuntos de sprites são reservados. O primeiro é o bloco de get-hit e "arremessado": **5000–5002, 5010–5012, 5020, 5030–5032, 5040–5042, 5060–5062 e 5070–5072**. A documentação da Elecbyte diz que ele "deve sempre ser incluído", mesmo quando as animações do próprio personagem não o usam, porque é a animação de arremesso **do oponente** que exibe esses quadros ([spr.html](https://www.elecbyte.com/mugendocs/spr.html)). A trinca x0/x1/x2 existe para que o arremessador prenda a vítima pelos pés, pela cintura ou pela cabeça; por isso cada pose tem três eixos ([spr.html](https://www.elecbyte.com/mugendocs/spr.html)). O segundo conjunto são os retratos. **9000,0** é o pequeno, 25x25 no KFM, usado na grade de seleção e na barra de vida. **9000,1** é o grande, 120x140, usado em seleção, versus e vitória. O IKEMEN pré-carrega os dois para cada personagem ([system.go](https://github.com/ikemen-engine/Ikemen-GO/blob/master/src/system.go), [KFM kfm.sff](https://github.com/ikemen-engine/Ikemen_GO-Elecbyte-Screenpack/blob/master/chars/kfm/kfm.sff)). Sem 9000,0, a célula da seleção fica em branco ([MugenGuild](https://mugenguild.com/forum/PHPSESSID.t6tobfpa9kakjmtr46i9icgijf/topics/how-do-i-addresize-character-icon-select-screen--166149.0.html)). Os sprites 0,0 e 9000,0 também servem de âncora de paleta em personagens SFFv1 ([char.go](https://github.com/ikemen-engine/Ikemen-GO/blob/master/src/char.go)). Uma ressalva: as notas não confirmam que um sprite ausente simplesmente não é desenhado, sem fallback. Isso é inferência a partir do desenho do motor. O sintoma que se espera, personagem invisível ao ser arremessado, é coerente com a documentação.

As animações seguem uma numeração reservada. **0–195** cobre movimento, guarda e eventos de partida, e **5000–5520** cobre as reações a golpes ([air.html](https://www.elecbyte.com/mugendocs/air.html)). O `common.const` do IKEMEN marca como opcionais só 44–46, 170, 175, 180, 190, 195, 5035, as variantes "up/diagup", 5140/5150, 5500 e 5510/5520 ([common.const](https://github.com/ikemen-engine/Ikemen-GO/blob/master/data/common.const)). As demais são chamadas direto pelos estados comuns. Quando uma falta, o IKEMEN registra "attempted to change to invalid action" e **mantém a animação anterior**. O personagem não reage visualmente aos golpes e desliza congelado numa pose ([char.go](https://github.com/ikemen-engine/Ikemen-GO/blob/master/src/char.go)). Somando as notas, o conjunto mínimo que nunca deixa os estados comuns quebrados visualmente é:

- **Movimento:** 0, 5, 6, 10–12, 20, 21.
- **Pulo:** 40–43 e 47.
- **Corrida e recuo:** 100 e 105.
- **Guarda:** 120–122, 130–132, 140–142 e 150–152.
- **Derrota por tempo:** 170.
- **Get-hit:** 5000, 5005, 5010, 5015, 5020, 5025, 5030, 5040 e 5050.
- **Queda e levantar:** 5070, 5080, 5090, 5100, 5110, 5120, 5160, 5170, 5200 e 5210.
- **Atordoamento:** 5300.

Médio e forte (x001/x002) caem no leve quando faltam ([air.html](https://www.elecbyte.com/mugendocs/air.html)). As viradas 5 e 6 precisam de duração finita. Duas regras de continuidade completam o quadro: o primeiro quadro de cada animação de recuperação deve repetir o último da animação de impacto, e nenhuma caixa de ataque (Clsn1) deve estar no primeiro elemento do golpe. Se estiver, o golpe sai instantâneo e não pode ser bloqueado ([cns.html](https://www.elecbyte.com/mugendocs/cns.html)).

No som, o motor fixa só uma coisa: **grupo 11, amostra 0 = grito de KO**, tocado automaticamente quando a vida zera, com eco opcional por `KO.echo` ([char.go](https://github.com/ikemen-engine/Ikemen-GO/blob/master/src/char.go)). Os sons de impacto, guarda e queda são do sistema, não do personagem. São referenciados com o prefixo F (F5,x, F6,0 e F7,x no `common.snd` do IKEMEN), e os estados comuns tocam F7 conforme a velocidade da queda ([common1.cns.zss](https://github.com/ikemen-engine/Ikemen-GO/blob/master/data/common1.cns.zss), [fight.def](https://github.com/ikemen-engine/Ikemen_GO-Elecbyte-Screenpack/blob/master/data/fight.def)). No .cmd, o KFM marca sete comandos como "Required (do not remove)": `holdfwd`, `holdback`, `holdup`, `holddown`, `recovery`, `FF` e `BB` ([KFM kfm.cmd](https://github.com/ikemen-engine/Ikemen_GO-Elecbyte-Screenpack/blob/master/chars/kfm/kfm.cmd)). Andar, pular e agachar são embutidos e leem o buffer bruto, então começam mesmo sem os comandos `hold*`. O que quebra sem eles é o comportamento **dentro** dos estados comuns: a corrida que nunca para, a recuperação de queda que não responde ([char.go](https://github.com/ikemen-engine/Ikemen-GO/blob/master/src/char.go)). Por fim, o bloco de constantes do KFM é o modelo de fato; a própria Elecbyte diz que não há documentação completa e manda consultar o kfm.cns ([cns.html](https://www.elecbyte.com/mugendocs/cns.html)). Ele define:

- **`[Data]`:** life 1000, `airjuggle` 15, `liedown.time` 60, `sparkno`.
- **`[Size]`:** `ground.front/back`, `height`, `head.pos`, `mid.pos`.
- **`[Velocity]`:** andar, correr e pular.
- **`[Movement]`:** `yaccel` 0.44, atrito e toda a família `air.gethit.*` e `down.bounce.*`.

Os estados comuns leem essas constantes direto ([KFM kfm.cns](https://github.com/ikemen-engine/Ikemen_GO-Elecbyte-Screenpack/blob/master/chars/kfm/kfm.cns), [common1.cns.zss](https://github.com/ikemen-engine/Ikemen-GO/blob/master/data/common1.cns.zss)).

## O motor entra sozinho em mais de quinze estados

Essa é a lista que importa mais. No IKEMEN, comentada no código como paridade com o MUGEN, o motor força estas entradas ([system.go](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/src/system.go), [char.go](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/src/char.go)):

| Momento | Estado forçado pelo motor | O que o personagem deve garantir |
|---|---|---|
| Início de cada round | **5900** (zera vars abaixo de `IntPersistIndex`, aplica paleta) | Se sobrescrever, manter o `RemapPal` e o salto para 190 ou 0 |
| Round 1 | 5900 → **190** → **191** (intro) | A intro termina em `ChangeState 0` |
| Fim da contagem da intro | **0** com ctrl=1 (`SelfState 0` se não estiver em 0) | Nada deve depender de estar fora de 0 nesse instante |
| Hora das poses finais | **180** (venceu), **170** (perdeu), **175** (empate) | 180 precisa existir; o KFM o define, não o common1 |
| Golpe defendido | **150/152/154** | Animações de guarda e guard-hit |
| Golpe recebido | **5000/5010/5020**, **5070** (rasteira), **5080** (no chão) | Família de get-hit completa |
| Segurar trás perto de um ataque | **120** | Animações 120–142 |
| Qualquer estado com physics A tocando o chão | **52** (exceto 105) | O estado de pouso nunca pode ter physics A |
| Fim do tempo deitado | 5110 → **5120** | Animação de levantar |
| Quem prendia a vítima é atingido ou destruído | **5050** para a vítima | Arremessos sem estados próprios órfãos |

Duas lacunas pegam muita gente. **Não existe estado comum 180–183**: o KFM define 180 como "decisor" que salta para 181, e 181–183 são convenção de poses alternativas. **Também não existe estado comum 5300**. Esse número é só a animação de atordoamento; o estado de dizzy do IKEMEN é 6565300 ([KFM kfm.cns](https://github.com/ikemen-engine/Ikemen_GO-Elecbyte-Screenpack/blob/master/chars/kfm/kfm.cns), [common.const](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/data/common.const)). Quando o personagem salta para um estado que não existe, o IKEMEN registra o erro e executa um **estado vazio** com type, movetype e physics U. Não há crash, mas o personagem fica preso até o motor forçar outro estado. Um pingue-pongue de ChangeState é cortado em **2500 trocas por frame** ([char.go](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/src/char.go), [bytecode.go](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/src/bytecode.go)). No MUGEN clássico, um laço infinito de ChangeState e physics A no estado 52 aparecem como travamentos ([MFG, compilação de crashes](https://mugenguild.com/forum/PHPSESSID.k83d9gsefco5g4peg72li0nv4a/topics/mugen-crashes-compilation-172396.0.html)). Overrides de estados comuns têm regras de segurança: manter movetype H em todo get-hit, sempre devolver ctrl=1 em 0, 11 ou 52, deixar 5150 sem saída e nunca reaproveitar sysvar(0–2), que o common1 usa ([common1.cns.zss](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/data/common1.cns.zss), [trigger.html](https://www.elecbyte.com/mugendocs/trigger.html)).

### Intro, vitória e derrota seguem um roteiro com cinco fases

O round passa por cinco fases: 0 (fade-in), 1 (intro), 2 (luta), 3 (round decidido) e 4 (poses finais) ([trigger.html](https://www.elecbyte.com/mugendocs/trigger.html)). Por padrão, a intro só toca no round 1, porque o 5900 manda para 190 apenas quando `RoundNo = 1` ([common1.cns.zss](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/data/common1.cns.zss)). O 191 do KFM é a receita:

1. Congela a animação enquanto `RoundState = 0`.
2. Afirma `AssertSpecial flag=Intro` a cada tick enquanto quer segurar o "Round 1, Fight".
3. Termina com `ChangeState 0` ao fim da animação.
4. Os props são Explods com `removetime` finito.

([KFM kfm.cns](https://github.com/ikemen-engine/Ikemen_GO-Elecbyte-Screenpack/blob/master/chars/kfm/kfm.cns)). As flags do AssertSpecial se apagam a cada tick, então `intro` e `roundnotover` precisam ser reafirmadas em todo tick ([sctrls.html](https://www.elecbyte.com/mugendocs/sctrls.html)). O IKEMEN segura a contagem da intro enquanto alguém afirma `Intro`. Quando ela chega a zero, dá ctrl e manda para 0 quem não estiver lá. Um botão pula a intro com efeito de persiana ([system.go](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/src/system.go)). O guia de rednavi registra regras de fim de round do MUGEN ([MFG, guia de rednavi](https://mugenguild.com/forum/topics/fullgame-coding-guide-undocumented-and-noncommonly-known-problems-102062.0.html)):

- O round só termina com os personagens em 0 e ctrl=1.
- Uma pose de vitória com ctrl=0 e sem `roundnotover` encerra o round sem contar a vitória.
- Ficar em 0 com ctrl=0 por um tempo faz o motor forçar a pose comum.

Intros de rival usam `P2Name`, que compara com o nome interno do .def e não com o nome de exibição ([trigger.html](https://www.elecbyte.com/mugendocs/trigger.html)).

### Variáveis e estados negativos: lógica que roda fora do estado atual

A cada tick, o MUGEN roda -3 → -2 → -1 → o estado atual. O IKEMEN acrescenta -4 antes e +1 depois ([cns.html](https://www.elecbyte.com/mugendocs/cns.html), [IKEMEN wiki, Misc info](https://github.com/ikemen-engine/Ikemen-GO/wiki/Miscellaneous-info)). O -1 é o roteador de comando para estado. O -2 roda sempre, inclusive quando o personagem está nos estados de outro (arremessado). O -3 **não roda** enquanto o personagem usa os estados de outro jogador. O -4 do IKEMEN atravessa pausas e SuperPause. As variáveis são var(0–59) e fvar(0–39). O padrão de `IntPersistIndex = 60` e `FloatPersistIndex = 40` zera todas entre rounds, e o 5900 zera tudo no primeiro round do personagem ([KFM kfm.cns](https://github.com/ikemen-engine/Ikemen_GO-Elecbyte-Screenpack/blob/master/chars/kfm/kfm.cns), [system.go](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/src/system.go)). Um alerta conhecido: num personagem arremessado por um custom state, `VarSet` e `ParentVarSet` escrevem nas variáveis **da vítima** ([sctrls.html](https://www.elecbyte.com/mugendocs/sctrls.html)).

## Ataques, guarda e get-hit seguem um molde fixo

O ataque canônico é o 200 do KFM, um soco fraco em pé ([KFM kfm.cns](https://github.com/ikemen-engine/Ikemen_GO-Elecbyte-Screenpack/blob/master/chars/kfm/kfm.cns)):

- **StateDef:** type S, **movetype A**, physics S, **juggle** declarado no primeiro estado do golpe, **ctrl 0**, `poweradd`, `sprpriority 2`.
- **Um HitDef por quadro ativo**, disparado por `AnimElem`.
- **Saída:** `ChangeState 0` (ou 11 agachado) com ctrl=1 ao fim da animação.

O HitDef carrega o essencial ([sctrls.html](https://www.elecbyte.com/mugendocs/sctrls.html)):

- **`attr`:** S/C/A, depois N/S/H (normal, especial, hyper), depois A/T/P (ataque, arremesso, projétil).
- **`guardflag`:** vazio significa **imbloqueável**. Golpes agachados levam L; o KFM usa MA nos de pé.
- **`hitflag`:** padrão MAF. D acerta quem está no chão, e `-` só acerta quem não está em get-hit.
- **Dano e tempos:** `damage` para acerto e guarda, `pausetime` (hitstop do atacante e da vítima), `ground.hittime` e `ground.slidetime`.
- **`priority`:** 1–7 com tipo Hit, Miss ou Dodge.
- **`animtype`:** light, medium, hard, back, up ou diagup. É ele que soma 0, 1 ou 2 à animação de get-hit da vítima ([common1.cns.zss](https://github.com/ikemen-engine/Ikemen-GO/blob/master/data/common1.cns.zss)).

Dois desvios de um quadro contaminam qualquer frame data medida. Na migração para o MUGEN 1.0, a Elecbyte manda somar 1 a todo `pausetime` ([upgrading.html](https://elecbyte.com/mugendocs/upgrading.html)). O IKEMEN, por sua vez, impõe **+1 de hittime** a personagens sem `ikemenversion`, porque checa a guarda depois de processar o estado ([IKEMEN wiki, Misc info](https://github.com/ikemen-engine/Ikemen-GO/wiki/Miscellaneous-info)).

Especiais e supers são ChangeStates no -1, liberados por quatro condições: o comando, **ctrl ou janela de cancelamento**, o statetype e a barra. O KFM cancela supers com `hitdefattr = SC, NA, SA, HA` + `movecontact` + `stateno != [3000,3050)`. Essa última exclusão impede que o golpe cancele em si mesmo e vire um infinito. O 3000 aplica `SuperPause` com `poweradd = -1000` e janelas de `NotHitBy` de duração finita ([KFM kfm.cmd](https://github.com/ikemen-engine/Ikemen_GO-Elecbyte-Screenpack/blob/master/chars/kfm/kfm.cmd), [KFM kfm.cns](https://github.com/ikemen-engine/Ikemen_GO-Elecbyte-Screenpack/blob/master/chars/kfm/kfm.cns)). O `attr` precisa estar certo em todo golpe, porque gatilhos de cancelamento, regras de guarda e filtros `HitBy` dependem dele.

A guarda é inteira do motor. O 120 entra sozinho quando o jogador segura trás dentro da distância de guarda, escolhe a animação 120, 121 ou 122 e segue para 130–132. Todos os estados de guarda saem para 140 quando o botão é solto ou o jogador sai do alcance. Os 150, 152 e 154 são o "tremor" do impacto defendido; os 151, 153 e 155, o empurrão. O controle volta em `GetHitVar(ctrltime)` ([common1.cns.zss](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/data/common1.cns.zss)). A família de get-hit forma uma cadeia ([common1.cns.zss](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/data/common1.cns.zss)):

- 5000, 5010 e 5020 (tremor) seguem para 5001 ou 5011, ou para 5030 se o golpe tem `yvel` ou `fall`.
- 5030 vai para 5040 (recupera no ar) ou para 5050 (caindo).
- De 5050, o comando `recovery` leva a 5200 ou 5210; sem ele, a queda vai para 5100, 5101 (quique) e 5110 (deitado).
- De 5110, o personagem levanta em 5120 ou, se morreu, fica em **5150**, que não tem saída.

O 5070 (rasteira) e o 5100 somam o contador de quedas e aplicam `fall.defence_up` ([IKEMEN wiki, State controllers (changed)](https://github.com/ikemen-engine/Ikemen-GO/wiki/State-controllers-(changed))).

## Arremessos e objetos filhos falham por falta de limpeza

O arremesso é o ponto mais frágil de qualquer personagem, porque o atacante passa a controlar a vítima. O padrão do KFM usa três estados ([KFM kfm.cns](https://github.com/ikemen-engine/Ikemen_GO-Elecbyte-Screenpack/blob/master/chars/kfm/kfm.cns)).

**1. Tentativa (800).** Um HitDef com `attr = S, NT`, `hitflag = M-`, que impede encaixar o arremesso em combo, e `priority = 1, Miss`. O comentário avisa que com outro tipo de prioridade "strange behavior can result". O HitDef também traz `p1stateno 810`, `p2stateno 820`, `guard.dist = 0` e `fall = 1`.

**2. Atacante (810).** Movetype A e `TargetBind` **a cada tick até soltar**, com posição por elemento de animação. Depois vêm `TargetLifeAdd` e `TargetState 821`. O comentário explica o porquê: quando o atacante é atingido, todos os alvos presos vão para um estado de queda, e "se o oponente não estiver preso, pode ficar travado no estado de arremessado".

**3. Vítima (820 e 821), nos arquivos do atacante.** Type A e movetype H. A animação vem do arquivo do atacante via `ChangeAnim2`. Há uma rede de segurança, `SelfState 5050` quando `!gethitvar(isbound)`, e a saída final é por `SelfState` para 5100, 5200 ou 5210.

A documentação reforça os contratos ([sctrls.html](https://www.elecbyte.com/mugendocs/sctrls.html)):

- O `p1stateno` precisa ser movetype A, e o `p2stateno` movetype H, por pelo menos um tick.
- A vítima usa os dados do atacante "até ser atingida de novo ou devolvida via SelfState".
- `TargetBind` é preferível a `snap`.

O motor do IKEMEN solta os alvos presos em 5050 quando o atacante é atingido, quando um helper que prendia é destruído e no KO ([char.go](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/src/char.go)). A comunidade relata o sintoma clássico: depois do arremesso, a vítima "anda mas não ataca". A causa é um estado-alvo indefinido ou um custom state encerrado com ChangeState em vez de SelfState. Também há relato de vítima presa quando um projétil atinge o atacante no instante do arremesso ([MFG, p2stateno](https://mugenguild.com/forum/topics/p2stateno-question-149094.0.html)). Agarrões de comando do tipo Hugo usam o mesmo molde, com `attr = S, ST` ou `S, HT`, várias batidas em cadeia de `TargetBind` + `TargetLifeAdd` e a vítima mantida em movetype H. O MUGEN não tem quebra de arremesso nativa. Ela é montada com dois estados de saída ou com `ReversalDef` ([MFG, throw tech](https://mugenguild.com/forum/topics/how-do-you-code-throw-tech-198889.0.html)).

Projéteis, helpers e explods são três ferramentas diferentes ([sctrls.html](https://www.elecbyte.com/mugendocs/sctrls.html)):

- **`Projectile`** é um HitDef com movimento e tempo de vida, pertencente ao personagem raiz. `projremovetime` padrão -1 significa que ele nunca expira por tempo.
- **Helper** é um subpersonagem completo e **precisa** chamar `DestroySelf` em algum momento.
- **Explod** é só visual. `removetime = -1` o mantém para sempre, e `removeongethit` vem desligado por padrão.

Os tetos padrão do IKEMEN por jogador são 56 helpers, 512 explods (hitsparks contam) e 256 projéteis ([defaultConfig.ini](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/src/resources/defaultConfig.ini)). Helpers sem caminho de `DestroySelf` se acumulam até o teto, e daí em diante os novos falham em silêncio. No IKEMEN, um projétil cujo helper dono foi destruído "perde a capacidade de interagir" ([IKEMEN wiki, State controllers (changed)](https://github.com/ikemen-engine/Ikemen-GO/wiki/State-controllers-(changed))). Por padrão, explods congelam na SuperPause, porque `supermovetime` é 0 ([sctrls.html](https://www.elecbyte.com/mugendocs/sctrls.html)).

## Tag, sistemas estilo KOF e apresentação vivem fora do núcleo

O tag do IKEMEN é um arquivo global, `data/tag.zss`, que "funciona para todos os personagens sem patch". Ele usa cinco estados reservados: **6565600** (entrando), **6565610** (saindo), **6565611** (esperando fora), **6565620** (entrando pulando) e **6565621** (pouso). O personagem não precisa de estados de tag próprios. Precisa das animações que o tag.zss toma emprestadas, 0, 42, 47 e 100, e de velocidades de corrida coerentes ([IKEMEN wiki, Misc info](https://github.com/ikemen-engine/Ikemen-GO/wiki/Miscellaneous-info), [tag.zss](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/data/tag.zss)). A flag `Standby` deixa o reserva fora de quase tudo: ele não apanha, não acerta, não empurra, a câmera e os gatilhos `P2` e `Enemy` o ignoram, e ele não entra em pose de vitória ou derrota. Mas **não o esconde**. Quem esconde é o tag.zss, afirmando `invisible` e travando a posição fora da tela no 6565611 ([State controllers (new)](https://github.com/ikemen-engine/Ikemen-GO/wiki/State-controllers-(new)), [char.go](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/src/char.go)). Daí sai uma classe inteira de bugs. Basta o código global do personagem mudar de estado enquanto ele está na reserva para o sprite reaparecer como "fantasma" intocável. Um personagem que nunca chega ao 6565611 bloqueia todas as trocas seguintes, o que bate com os relatos de laço de entra e sai ([MFG, Active tag](https://mugenguild.com/forum/topics/active-tag-system-197000.0.html)). Helpers herdam o standby, mas não ficam invisíveis ([State controllers (changed)](https://github.com/ikemen-engine/Ikemen-GO/wiki/State-controllers-(changed))). Em equipe, a referência ao oponente deve ser `P2`, `Enemy` ou `TeamLeader`, nunca `Player(2)` fixo. O `P2` ignora quem está em 5150 e só troca de alvo quando outro inimigo fica pelo menos 30 px mais perto ([Triggers (new)](https://github.com/ikemen-engine/Ikemen-GO/wiki/Triggers-(new))).

O IKEMEN não tem roll, guard cancel, CD nem MAX embutidos; tudo isso é código do personagem ou de complemento ([common1.cns.zss](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/data/common1.cns.zss)). Um Kyo "PotS style" típico implementa por conta própria corrida, backdash, super pulo, hop, rolls, safe fall, parry e Zero Counter ([jmorphman, Kyo](https://network.mugenguild.com/jmorphman/characters/kyo-kusanagi)). Para o hop, a comunidade divide o estado 40 entre toque e segurar, com o toque usando cerca de 0,67 da velocidade vertical ([MFG, different kof mechanics](https://mugenguild.com/forum/PHPSESSID.2j9fqlaljnovbc13iijm5136ns/topics/different-kof-mechanics-196444.msg2536113.html;topicseen)). O que vem embutido são o **stun** (`dizzy.zss`, estado 6565300, animação 5300), o **guard crush** (`guardbreak.zss`, 6565400/6565401, que reaproveita as animações 5002/5022 e 5007/5027) e a **vida vermelha**. Os três são controlados por `dizzypoints`, `guardpoints` e `redlife` no `[Data]` e no HitDef, e podem ser desligados por personagem com `Default.Enable.Dizzy`, `.GuardBreak` e `.Tag` ([dizzy.zss](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/data/dizzy.zss), [guardbreak.zss](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/data/guardbreak.zss), [common.const](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/data/common.const)). Por padrão, supers não causam stun: `Super.LifeToDizzyPointsMul` é 0.

Na apresentação, três nomes encadeiam: `name` é o ID interno, `displayname` cai em `name` e `lifebarname` cai em `displayname` ([char.go](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/src/char.go)). As falas de vitória vão em `[Quotes]` **no arquivo de constantes**, como `victory0` a `victory99`. O controlador `VictoryQuote` escolhe uma; sem ele, o motor sorteia uma não vazia e, na falta, usa o texto padrão do screenpack ([char.go](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/src/char.go), [motif.go](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/src/motif.go)). A tela de vitória mostra **o último a acertar** do lado vencedor, e só na falta dele o líder ([motif.go](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/src/motif.go)). Numa equipe de três, portanto, a fala pode ser de quem não abriu o round. Trocar o líder com `TagIn leader=` move rosto, nome e barras para o slot P1/P2 ([Triggers (new)](https://github.com/ikemen-engine/Ikemen-GO/wiki/Triggers-(new))). Uma troca sem `leader=` deixa a placa de nome no personagem antigo.

## IA mínima e QA: nove regras e treze testes

No MUGEN 1.0+ e no IKEMEN, a IA se detecta com `AILevel`, que vale 0 para humano e de 1 a 8 para a CPU ([trigger.html](https://www.elecbyte.com/mugendocs/trigger.html)). O IKEMEN acrescenta `AiLevelF`, a mesma leitura sem arredondar ([IKEMEN wiki, Triggers (new)](https://github-wiki-see.page/m/ikemen-engine/Ikemen-GO/wiki/Triggers-(new))). Personagens da era WinMUGEN ainda usam o truque de "comandos humanamente impossíveis" com var(59). Ele consome slots de comando, e excesso de comandos é causa conhecida de crash ([MFG, tutorial de IA](https://mugenguild.com/forum/PHPSESSID.titk22pq12g5bsb4ttr6351b25/topics/ai-coding-tutorial-108420.0.html)). Somando o tutorial e os guias, uma IA mínima aceitável segue nove regras:

1. Todo bloco de IA exige `AILevel > 0`, e todo comando humano exige `AILevel = 0`.
2. Só ataca com `roundstate = 2`.
3. Respeita as mesmas restrições de ctrl, statetype e barra dos comandos humanos.
4. Escolhe golpes por distância.
5. Tem blocos de antiaéreo e de punição.
6. Cancela com `movehit`, não `movecontact`, para não se comprometer depois de um golpe bloqueado.
7. Não ataca adversário caído ou levantando, a não ser de propósito.
8. Escala o acaso por `AILevel`.
9. Nunca fica parada para sempre.

O `random` é avaliado a cada tick. Valores acima de 50–100 encurtam muito o tempo de reação, e por volta de 20–50 a IA parece humana ([MFG, tone down the AI](https://mugenguild.com/forum/PHPSESSID.2dbehdlpj51hfg4sa0d248qjd4/topics/any-way-tone-a-i-198148.0.html)).

As notas não encontraram nenhuma rubrica oficial de revisão na Mugen Database, na MFG ou na MugenArchive. A lista de teste sai da documentação da Elecbyte e dos fóruns, e por isso é uma síntese, não um padrão da comunidade:

1. O personagem carrega sem erro.
2. Versão e escala estão declaradas.
3. Todas as paletas estão certas, inclusive com PalFX.
4. A intro toca em todos os modos e pode ser pulada.
5. Vitória, derrota, time-over e empate encerram o round.
6. Qualquer oponente consegue arremessá-lo, e ele arremessa personagens de terceiros.
7. Helpers e explods somem quando ele apanha, no fim do round e no KO.
8. A IA age em todos os níveis e não dispara golpes de humano.
9. Supers não deixam efeitos congelados.
10. O volume está correto.
11. Não há infinitos não intencionais.
12. A direção fica certa depois de cross-ups e arremessos.
13. No tag, reserva, KO e fim de round funcionam.

([upgrading.html](https://elecbyte.com/mugendocs/upgrading.html), [spr.html](https://elecbyte.com/mugendocs/spr.html), [MFG, guia de rednavi](https://mugenguild.com/forum/topics/fullgame-coding-guide-undocumented-and-noncommonly-known-problems-102062.0.html)). O Ctrl+D mostra estado e animação de cada jogador e é a ferramenta básica para depurar arremessos ([MFG](https://mugenguild.com/forum/topics/how-do-you-identify-state-or-anim-group-associated-thrownthrowing-chars-188156.0.html)).

| Bug frequente | Causa | Correção |
|---|---|---|
| Personagem invisível ao ser arremessado | Faltam os sprites 5000–5072 | Incluir o bloco inteiro, com os eixos x0/x1/x2 ([spr.html](https://www.elecbyte.com/mugendocs/spr.html)) |
| Oponente preso ou "anda mas não ataca" | Faltou `SelfState`, a vítima ficou sem bind ou o estado-alvo é indefinido | `TargetBind` a cada tick, rede `SelfState 5050`, sair sempre por `SelfState` ([MFG](https://mugenguild.com/forum/topics/p2stateno-question-149094.0.html)) |
| Travamento no pouso | Physics A no estado 52 | Pouso com physics S ([MFG, crashes](https://mugenguild.com/forum/PHPSESSID.k83d9gsefco5g4peg72li0nv4a/topics/mugen-crashes-compilation-172396.0.html)) |
| Laço de estados | A → B → A no mesmo tick | Condições de saída mutuamente exclusivas ([MFG, crashes](https://mugenguild.com/forum/PHPSESSID.k83d9gsefco5g4peg72li0nv4a/topics/mugen-crashes-compilation-172396.0.html)) |
| Personagem preso, sem animação | ChangeState ou ChangeAnim para número inexistente | Verificar todos os destinos ([char.go](https://github.com/ikemen-engine/Ikemen-GO/blob/develop/src/char.go)) |
| Efeitos que não somem ou congelam | `removetime -1`, sem `removeongethit`, `supermovetime 0` | Duração finita e remoção ao apanhar ([sctrls.html](https://www.elecbyte.com/mugendocs/sctrls.html)) |
| Helpers acumulando | Nenhum caminho de `DestroySelf` | Destruir por tempo, por acerto, ao apanhar e no fim do round ([sctrls.html](https://www.elecbyte.com/mugendocs/sctrls.html)) |
| Round que não termina ou vitória não contada | Pose de vitória sem `roundnotover` a cada tick, ou ctrl errado | Seguir o roteiro 180 → 181 ([MFG, rednavi](https://mugenguild.com/forum/topics/fullgame-coding-guide-undocumented-and-noncommonly-known-problems-102062.0.html)) |
| Cancelamento infinito | Janela de cancelamento sem excluir o próprio golpe | `stateno != [faixa do golpe]` ([KFM kfm.cmd](https://github.com/ikemen-engine/Ikemen_GO-Elecbyte-Screenpack/blob/master/chars/kfm/kfm.cmd)) |
| Paleta errada | 5900 sobrescrito sem `RemapPal` | Manter o `RemapPal` do common1 ([upgrading.html](https://elecbyte.com/mugendocs/upgrading.html)) |
| Crash silencioso no MUGEN | `power = 0` ou `life ≤ 0` em `[Data]`, controlador sem `trigger1` | Valores válidos e `trigger1` sempre ([MFG, crashes](https://mugenguild.com/forum/PHPSESSID.k83d9gsefco5g4peg72li0nv4a/topics/mugen-crashes-compilation-172396.0.html)) |

Para portar a partir de sprites do Neo Geo, a recomendação é capturar cada sprite pelo visualizador de objetos de debug do próprio jogo, preservando o eixo, e não por recorte de tela. Capturas dos emuladores antigos perdem o eixo e deixam sprites de fora ([MFG, ripping](https://mugenguild.com/forum/topics/how-rip-snk-capcom-sprites-winkawaks-and-nebula-emulator-177192.0.html)). O SVC Chaos de Neo Geo tem um Debug Object Viewer, ativado pela DIP 1-1. Ele exibe o sprite com a paleta do Jogador 1, então as cores só saem certas se o P1 for o mesmo personagem ([TCRF](https://tcrf.net/SvC_Chaos:_SNK_vs._Capcom_(Neo_Geo))). As notas não confirmaram nenhum script Lua de hitbox mantido especificamente para SVC Chaos ou KOF 2003.

## Checklist para o lutador importado no KOF 2003

A premissa vem do projeto. O lutador importado roda no motor nativo do KOF 2003. Os estados universais $000–$06F (parado, andar, agachar, pulos, hops, corrida, backstep, guarda, rolls, tags, normais) e $0C0–$2C4 (intro, vitória e derrota, get-hit, knockdown e demais estados de ciclo de vida e reação) são handlers compartilhados. Os especiais são os estados $070–$0BF, escritos como hooks nativos em C, e os projéteis são objetos filhos "BULLET S". A consequência central é que o **motor do KOF 2003 é dono da máquina de estados inteira**, coisa que no MUGEN só vale para o common1. O importado não reescreve guarda, get-hit, intro genérica nem tag. Ele fornece **quadros, caixas e parâmetros** para que esses handlers funcionem, e o código próprio fica só nos hooks $070–$0BF e nos BULLET S. Nesse cenário, os contratos do MUGEN viram duas perguntas: os handlers compartilhados encontram tudo o que pedem? Os hooks sempre devolvem o controle ao motor? Nas tabelas, "aplica" quer dizer que o contrato vale como está, "aplica com adaptação" que vale com outro mecanismo ou numeração e "não aplica" que é específico do formato ou do motor MUGEN/IKEMEN. Onde o comportamento exato do KOF 2003 não está nos fatos do projeto, a linha diz "a confirmar".

### Arquivos, recursos e constantes

| Requisito MUGEN/IKEMEN | Equivalente no KOF 2003 | Status | Observação para o importado |
|---|---|---|---|
| Formatos .def, .cmd, .cns, .st, .air, .sff, .snd, ZSS | Tabelas e dados nativos do personagem importado | não aplica | A sintaxe não existe; o conteúdo precisa ser convertido |
| `mugenversion` / `ikemenversion` | Nenhum | não aplica | Registrar a origem dos dados de referência: frame data medida no IKEMEN traz +1 de hittime, e o 1.0 trouxe +1 de pausetime |
| `localcoord` e escala | Espaço de coordenadas nativo do KOF 2003 | aplica com adaptação | Converter todos os offsets, caixas e velocidades para a escala nativa antes de gravar |
| Sprites 5000–5072 (get-hit e arremessado, eixos pés/cintura/cabeça) | Quadros universais de get-hit e arremessado pedidos pelos handlers $0C0–$2C4 e pelos arremessos de qualquer adversário | aplica com adaptação | Contrato idêntico: os quadros **têm de existir**, senão o importado some ou mostra o quadro errado quando um adversário o arremessa. A numeração segue a do motor |
| Retratos 9000,0 / 9000,1 | Retratos do KOF 2003 (seleção, barra, telas) | aplica com adaptação | Gerar todos os formatos de retrato que o motor usa; um retrato ausente deixa o espaço vazio |
| Ações reservadas 0–195 e 5000–5520 | Animações que os handlers $000–$06F e $0C0–$2C4 tocam para este personagem | aplica com adaptação | Cobrir **toda** animação que algum handler universal possa pedir; não contar com fallback |
| Viradas 5 e 6 com duração finita | Animação de virar em pé e agachado | aplica | Uma animação de duração infinita trava o handler |
| Continuidade impacto → recuperação | Quadros de get-hit e recuperação | aplica | O primeiro quadro da recuperação repete o último do impacto |
| Clsn1/Clsn2 por quadro, sem Clsn1 no primeiro elemento | Retângulos de ataque e de corpo por quadro | aplica com adaptação | Tirar as caixas do jogo de origem, não estimar a olho |
| Grito de KO 11,0 | Voz de KO no driver de som do KOF 2003 | aplica com adaptação | Único som do personagem que o motor exige; os demais são chamados pelos próprios golpes |
| Sons comuns F5/F6/F7 (impacto, guarda, queda) | Banco de sons comum do motor | aplica com adaptação | Não duplicar por personagem; usar o banco do motor |
| Comandos `holdfwd`/`holdback`/`holdup`/`holddown`/`recovery`/`FF`/`BB` | Parser de entrada nativo e estados universais de corrida e backstep | não aplica | O motor cuida do movimento básico |
| `[Size]`: `ground.front/back`, `height`, `head.pos`, `mid.pos` | Caixa de empurrão, altura para pular por cima, pontos de agarre e de efeito | aplica com adaptação | Valores errados afetam o canto, o pulo por cima e onde o adversário segura no arremesso |
| `[Velocity]` / `[Movement]` (andar, correr, pulos, gravidade, atrito, `air.gethit.*`) | Parâmetros que os handlers universais usem por personagem | aplica com adaptação | A confirmar quais valores o KOF 2003 lê por personagem e quais são globais |
| `[Data]`: life, attack, defence, `airjuggle`, `liedown.time`, `sparkno` | Vida, defesa, limite de juggle, tempo deitado, faíscas | aplica com adaptação | A confirmar o que é global no KOF 2003; não inventar exceções por personagem |
| Paletas, `pal.defaults`, `[Palette Keymap]`, `RemapPal` no 5900 | Paletas por botão do KOF 2003 | aplica com adaptação | Capturar as paletas com o personagem certo como P1 (o visualizador de debug do SVC usa a paleta do P1) |
| `movelist`, storyboards `[Arcade]`, `[Map]`, `[Shaders]` | Nenhum | não aplica | Recursos de front-end do MUGEN/IKEMEN |

### Máquina de estados e fluxo do round

| Requisito MUGEN/IKEMEN | Equivalente no KOF 2003 | Status | Observação para o importado |
|---|---|---|---|
| 5900, inicialização a cada round | Inicialização do personagem pelo motor a cada round | aplica com adaptação | Zerar no início do round toda RAM de trabalho dos hooks e o estado dos BULLET S |
| 190/191, intro só no round 1, terminando em 0 | Intro na faixa $0C0–$2C4 | aplica | A intro **tem de terminar** e devolver o personagem ao neutro; props com duração finita |
| Intro de rival via `P2Name` (nome interno) | Tabela de intros especiais do KOF 2003 | aplica com adaptação | Comparar pelo ID do personagem, não pelo nome exibido |
| 180 (decisor) → 181–183 (poses), 170, 175 | Vitória, derrota e time-over em $0C0–$2C4 | aplica | Toda pose precisa existir e terminar, ou segurar o fim do round só enquanto deve; invencível durante a pose |
| Saída para 0 com ctrl=1 forçada no início da luta | Neutro universal com controle | aplica | Nada no importado pode depender de estar fora do neutro nesse instante |
| Estado inexistente vira estado vazio (IKEMEN) | Sem resgate equivalente confirmado | aplica | Validar estaticamente que todo salto de hook aponta para um estado existente |
| Limite de 2500 ChangeStates por frame | Sem equivalente confirmado | aplica com adaptação | Garantir que nenhum hook troque de estado em laço no mesmo frame |
| Physics A pousa sozinho em 52; nunca physics A no 52 | Pouso universal | aplica com adaptação | Especiais aéreos terminam no pouso universal; o pouso nunca pode reentrar no estado aéreo |
| Estados negativos -1/-2/-3, IKEMEN -4/+1 | Hook por frame do personagem | aplica com adaptação | O equivalente de -3 não deve rodar enquanto o personagem está sendo arremessado; o de -4 não pode deixar timers correrem durante a super flash |
| `var`/`fvar`, `IntPersistIndex`, sysvar reservada | Slots fixos de RAM por personagem | aplica com adaptação | Listar cada variável; não tocar na RAM de trabalho dos handlers universais (o análogo da sysvar) |
| -1 como roteador de comando → especial | Tabela de entradas dos especiais e supers $070–$0BF | aplica com adaptação | Gates de ctrl ou janela de cancelamento, postura e barra, com exclusão do próprio golpe |

### Ataques, guarda, get-hit, arremessos e objetos filhos

| Requisito MUGEN/IKEMEN | Equivalente no KOF 2003 | Status | Observação para o importado |
|---|---|---|---|
| Estado de ataque: movetype A, ctrl 0, juggle, saída por `ChangeState 0` + ctrl 1 | Hooks C $070–$0BF e normais em $000–$06F | aplica | **Todo caminho** do hook termina e devolve o controle ao handler neutro, inclusive por whiff, por golpe bloqueado e por interrupção |
| HitDef: `attr` S/C/A·N/S/H·A/T/P, `damage`, `guardflag`, `hitflag`, `priority`, `animtype` | Dados de golpe nativos (alto, baixo, aéreo, tipo de reação) | aplica com adaptação | `guardflag` vazio no MUGEN quer dizer imbloqueável; mapear com cuidado |
| `pausetime`, `ground.hittime`, `slidetime`, `guard.ctrltime` | Tabelas de hitstop, hitstun e blockstun | aplica com adaptação | Medir no jogo de origem; descontar os +1 do MUGEN 1.0 e do IKEMEN |
| `SuperPause`, `poweradd`, `power >= 1000` | Estoque da barra, MAX e super flash do KOF 2003 | aplica com adaptação | Gastar barra só com a checagem prévia de barra disponível |
| Super de líder | Leader super do KOF 2003 | aplica com adaptação | Liberar só quando o importado for o líder da equipe |
| `NotHitBy`/`HitBy` com duração | Janelas de invencibilidade do hook | aplica | Toda janela precisa ter fim; nada de invencibilidade permanente |
| Guarda 120–155, entrada automática por distância | Handlers de guarda em $000–$06F | aplica com adaptação | O importado fornece as animações de guarda e guard-hit e o `guardflag` correto em cada golpe |
| Get-hit 5000–5210, 5150 sem saída | Handlers de get-hit e knockdown em $0C0–$2C4 | aplica com adaptação | Fornecer todos os quadros; o KO deitado não pode sair |
| Recuperação de queda 5200/5210 | Recuperação nativa do KOF 2003, se o motor tiver | aplica com adaptação | A confirmar no motor; se existir, fornecer os quadros |
| Arremesso: HitDef `NT/ST/HT`, `hitflag M-`, `priority Miss/Dodge` | Lógica nativa de arremesso e agarrão de comando no hook | aplica com adaptação | Não pegar oponente em get-hit; não entrar em guarda por proximidade |
| `TargetBind` a cada tick, `ChangeAnim2` (anim do atacante, sprites da vítima) | Tabela de "marionete": offsets e quadros universais de arremessado do oponente | aplica com adaptação | Os offsets usam os pontos pés/cintura/cabeça do adversário |
| Vítima sempre devolvida por `SelfState`; rede `5050 se !isbound` | O arremesso **sempre solta** o oponente num estado universal de queda | aplica | Cobrir atacante atingido durante o arremesso, KO no meio do arremesso, fim do round no meio e projétil chegando no instante da pegada |
| Quebra de arremesso por dois estados de saída / `ReversalDef` | Regra nativa de escape de arremesso, se houver | aplica com adaptação | A confirmar no motor |
| `Projectile` | BULLET S | aplica com adaptação | Vida útil finita, remoção ao acertar, ao colidir com outro projétil, no KO e no fim do round |
| Helper com `DestroySelf` obrigatório | Objetos filhos (BULLET S ou efeito) | aplica com adaptação | **Todo filho precisa morrer**; definir o que acontece quando o dono apanha |
| Explod `removetime`, `removeongethit`, `supermovetime` | Objetos de efeito visual | aplica com adaptação | Duração finita; decidir se congela ou anda na super flash |
| Tetos de 56 helpers, 512 explods e 256 projéteis | Slots de objeto do KOF 2003 | aplica com adaptação | O teto de objetos do motor precisa ser medido e respeitado; um projétil criado a cada tick é bug |
| Faíscas por `sparkno` | Faíscas comuns do motor | aplica com adaptação | Usar as do motor |

### Equipe, sistemas KOF, apresentação, IA e QA

| Requisito MUGEN/IKEMEN | Equivalente no KOF 2003 | Status | Observação para o importado |
|---|---|---|---|
| tag.zss (6565600–6565621), `TagIn`/`TagOut`, `Standby` | Multi-Shift 3x3, com estados de tag nos universais $000–$06F | aplica com adaptação | Fornecer as animações de entrada e saída; o hook por frame não pode mudar o estado do importado enquanto ele está na reserva; os filhos do reserva precisam ser limpos ou escondidos |
| Modos Turns e Simul | Nenhum | não aplica | O KOF 2003 do projeto é 3x3 com tag |
| `P2`/`Enemy`/`TeamLeader` em vez de `Player(2)` | Ponteiro para o adversário ativo | aplica com adaptação | Nunca ler um slot fixo, que pode ser um reserva fora da tela |
| Run 100, backstep 105 (do personagem no MUGEN) | Universais de corrida e backstep | aplica com adaptação | O importado só fornece quadros e velocidades |
| Hop e 4 tipos de pulo (código do personagem no MUGEN) | Quatro tipos de pulo nativos | aplica com adaptação | Quadros e parâmetros para cada tipo |
| Rolls e evasivas (código do personagem no MUGEN) | Rolls evasivos universais | aplica com adaptação | Quadros e caixas; as janelas de invencibilidade são as do motor |
| Guard Cancel roll e blowback CD | GC roll e GC CD nativos | aplica com adaptação | Quadros e dados de golpe do CD |
| Dizzy (estado 6565300, anim 5300, `dizzypoints`) | Stun do KOF 2003 | aplica com adaptação | Fornecer a animação de atordoado e os valores de stun por golpe; lembrar que supers não causam stun por padrão no IKEMEN |
| Guard break (6565400/6565401, `guardpoints`) | Guard crush do KOF 2003 | aplica com adaptação | Quadros de guard crush (o IKEMEN reaproveita 5002/5022) e dano de guarda por golpe |
| Vida vermelha (`redlife`, recuperação na reserva) | A confirmar se o KOF 2003 do projeto usa | não aplica (a confirmar) | Não está entre os sistemas listados pelo projeto |
| Barra de 5 estoques / MAX (código do personagem no MUGEN) | Barra e MAX nativos | aplica com adaptação | Custo de cada super no padrão do motor |
| `name`/`displayname`/`lifebarname` | Placa de nome na camada fix | aplica com adaptação | Gerar os tiles da placa; em tag, conferir que a placa segue o personagem ativo |
| `[Quotes]` `victory0–99`, `VictoryQuote` | Falas de vitória do KOF 2003 | aplica com adaptação | Incluir falas gerais e por rival, se o motor tiver |
| Tela de vitória mostra o último a acertar | Regra de vitória do KOF 2003 | aplica com adaptação | A confirmar qual personagem e qual fala o motor exibe numa vitória 3x3 |
| IA: `AILevel`, blocos no -1, gates de round, ctrl e distância | Rotina de CPU do KOF 2003 para o importado | aplica com adaptação | Aplicar as nove regras da IA mínima à tabela de decisão da CPU; o CPU nunca dispara um hook sem os gates do humano |
| Truque var(59) de comandos impossíveis | Nenhum | não aplica | Peculiaridade do WinMUGEN |
| Crashes de formato (`trigger1` ausente, `power=0`, controlador de outra versão) | Nenhum | não aplica | O equivalente é a validação estática das tabelas e dos hooks C |
| Ctrl+D (depuração de estado e animação) | Overlay de depuração do porte | aplica com adaptação | Mostrar o estado, o quadro e o dono dos dados dos dois jogadores durante arremessos |
| QA de 13 testes | Mesmos testes no KOF 2003 | aplica com adaptação | Acrescentar troca de líder, troca no meio de um projétil ativo, KO durante o Multi-Shift e os rolls e GC contra os golpes do importado |

## Conclusão

A mudança de perspectiva é que, no KOF 2003, o lutador importado é quase todo **dado**, e o código fica restrito aos hooks $070–$0BF e aos BULLET S. No MUGEN, um personagem pode corrigir sozinho um estado comum mal desenhado, sobrescrevendo-o. No porte, um quadro universal ausente, uma caixa mal convertida ou um ponto de agarre errado aparecem nos handlers compartilhados, e portanto nas interações com **todos** os outros lutadores, inclusive os originais do KOF 2003. Por isso, a validação mais rentável é automática: varrer as tabelas do importado contra a lista de animações e quadros que cada handler universal pode pedir. É o equivalente estático da mensagem "invalid action" do IKEMEN.

O segundo ponto é que os bugs que o IKEMEN amortece com estado vazio, limite de laços e soltura automática de alvos em 5050 não têm resgate conhecido no KOF 2003. Os três contratos que mais merecem teste de estresse são: todo caminho de hook devolve o controle, todo arremesso solta a vítima em qualquer interrupção (golpe no atacante, KO, fim de round, Multi-Shift) e todo BULLET S morre. As notas deixam em aberto o comportamento exato do KOF 2003 diante de recuperação de queda, escape de arremesso, vida vermelha, regra da tela de vitória e tetos de objetos. As linhas marcadas "a confirmar" devem ser fechadas lendo o próprio motor antes de congelar o formato de dados do importado.
