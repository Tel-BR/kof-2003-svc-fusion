---
id: "13"
title: "Decide the basic combat gate for the release"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: claude
blocked_by: []
research:
---

# 13 Decide the basic combat gate for the release

## Question

The owner decided the first release waits for basic combat to close: `special-ops-basic-combat` tickets 02 (last-fighter KO and round end), 10 (defense and guarding KO), 11 (Fighter Declarations and the stage playbook), 12 (aerial commands and throws) and 13 (received grabs from every KOF throw, in progress with another agent). The [assessment](../../../release/first-release-assessment.md) also says the README must show the five "closed or listed as known limits". The two sentences leave a gap: **what exactly lets the release go if one of them drags?**

Run `python tools/roadmap/build_roadmap.py --agora` and read the five tickets' acceptance boxes first, so the owner decides on the real state. Then put to the owner, with causes and consequences in plain language:

- **What "closed" means:** every acceptance criterion ticked and the owner's approval, or something lighter for a ticket that is documentation only (ticket 11).
- **If a ticket drags:** wait without limit, or set a trigger (a date, or a size of what remains) after which it becomes a listed known limit. The cost of waiting is a release held by the largest ticket (13); the cost of a known limit is a trio that visibly lacks part of combat.
- **What the README says for a known limit:** the plain-language wording, so a stranger knows what the Prepared Build does not do yet.
- **Who may close a ticket:** the working agent, or only the owner after playing it.

This ticket decides the rule only. The five tickets stay in `docs/specs/special-ops-basic-combat/` and are not worked here.

### Português (Brasil)

O dono decidiu que o primeiro release espera o combate básico fechar: os tickets 02 (KO do último lutador e fim de round), 10 (defesa e KO ao defender), 11 (Declarações do lutador e roteiro da etapa), 12 (comandos aéreos e arremessos) e 13 (agarrões recebidos de todo arremesso do KOF, em andamento com outro agente) de `special-ops-basic-combat`. A [avaliação](../../../release/first-release-assessment.md) também diz que o README precisa mostrar os cinco "fechados ou listados como limites conhecidos". As duas frases deixam uma lacuna: **o que exatamente libera o release se um deles se arrastar?**

Rodar antes `python tools/roadmap/build_roadmap.py --agora` e ler as caixas de aceite dos cinco tickets, para o dono decidir sobre o estado real. Depois pôr ao dono, com causas e consequências em linguagem simples:

- **O que "fechado" significa:** todos os critérios de aceite marcados e a aprovação do dono, ou algo mais leve para um ticket só de documentação (o 11).
- **Se um ticket se arrastar:** esperar sem limite, ou fixar um gatilho (uma data, ou o tamanho do que falta) depois do qual ele vira limite conhecido listado. O custo de esperar é um release preso ao maior ticket (o 13); o custo do limite conhecido é um trio que visivelmente não tem parte do combate.
- **O que o README diz sobre um limite conhecido:** a redação em linguagem simples, para um desconhecido saber o que o Build preparado ainda não faz.
- **Quem pode fechar um ticket:** o agente que trabalha nele, ou só o dono depois de jogar.

Este ticket decide só a regra. Os cinco tickets continuam em `docs/specs/special-ops-basic-combat/` e não são trabalhados aqui.

## Resolution

Decided with the owner on 2026-12-09, after reading `build_roadmap.py --agora` and the five tickets. State at the time: 8 of the 13 `special-ops-basic-combat` tickets closed. Tickets 10, 02, 11 and 12 untouched (0 boxes ticked), in the chain 10 → 02 → 11 → 12. Ticket 13 in progress (`cand-grab10`, 36 of 36 replays, 1 of 14 boxes ticked, three owner bugs open). The four play tickets share the Rehearsal and the ROMs, so in practice they run one at a time. Precedent: the owner closed ticket 05 on 2026-12-06 without ticking its boxes and deferred one bug.

**The rule**

1. **Closed** means the owner closes it after playing, with nothing left over. Every unticked criterion is either done, moved to a ticket of its own, or listed as a [Known Limit](../../../../GLOSSARY.md), and the Resolution says which.
2. **Ticket 11** (documentation only) stays in the gate under a lighter rule. The working agent closes it when its five criteria are ticked and tells the owner, who reads it. Nothing has to be played.
3. **Who closes:** only the owner closes the four play tickets (02, 10, 12, 13), after playing them in Rehearsal. The agent closes 11.
4. **Mandatory:** 10 (defense and guarding KO), 02 (last-fighter KO and round end), and the release-blocker bug the owner added on 2026-12-09 to ticket 13. Goro Daimon's grab (half-circle back, forward + A/C) and his double half-circle back + A/C special send the imported victim up forever. Iori's grab (half-circle back, forward + A/C) leaves the imported victim above the ground. The fix must work for any imported fighter, not per thrower or per fighter. It is recorded as a criterion in [13 Received grabs from every KOF 2003 throw](../../../specs/special-ops-basic-combat/issues/13-received-grabs-from-every-kof-throw.md). Ticket 13's 2026-12-09 partial resolution already touched Iori's B grab floor contact (`$319`). Whether the two are related is left to the agent who fixes it.
5. **What may become a Known Limit:** ticket 12, and whatever is left of ticket 13 apart from the blocker in point 4. They turn into Known Limits when everything else on the way to the release is ready (Preparer, tests, `LICENSE` and notices, 10, 02, 11). They never hold the release on their own.
6. **Floor:** nothing that freezes the game or leaves a fighter stuck may become a Known Limit, wherever it comes from. Such a bug always holds the release.
7. **Order:** once ticket 13's current work is committed, 10 and 02 (and the blocker in point 4, which belongs to 13) go before the rest of 13. The rest of 13 means the other three owner bugs and the specials and supers not yet covered.
8. **README:** one item per Known Limit, in English and Portuguese: what the Prepared Build does not do, what happens instead, and a link to the open ticket. Example: "Guile, Chun-Li and Dhalsim do not do their aerial special attacks yet: the command comes out as a jump with an ordinary attack. Ticket 12."

**Recorded alongside:** the term **Known Limit** in `GLOSSARY.md`. No ADR, because the rule is easy to change. Bugs the owner marks "before the release", as in point 4, hold the release the same way as 10 and 02.

_PT-BR:_

_Decidido com o dono em 09/12/2026, sobre o estado real: 8 dos 13 tickets de combate básico fechados; 10, 02, 11 e 12 intocados (fila 10 → 02 → 11 → 12); 13 em andamento. Os tickets de jogo rodam um por vez porque disputam o Ensaio e as ROMs._

1. _**Fechado** = o dono fecha depois de jogar, sem sobras: cada critério não marcado foi feito, virou ticket próprio ou virou limite conhecido, e a resolução diz qual._
2. _**Ticket 11** fica no portão com regra leve: o agente fecha quando os cinco critérios estão marcados e avisa o dono, que só lê._
3. _**Quem fecha:** só o dono fecha os quatro de jogo, depois de jogar no Ensaio; o agente fecha o 11._
4. _**Obrigatórios:** o 10, o 02 e o bug que o dono marcou em 09/12/2026 como bloqueante no ticket 13 do combate. O agarrão do Goro Daimon (meia-lua para trás, frente + A/C) e o especial de duas meias-luas para trás + A/C mandam o importado para o céu sem nunca cair. O agarrão do Iori (meia-lua para trás, frente + A/C) deixa o importado acima do chão. A correção precisa valer para qualquer importado._
5. _**Podem virar limite conhecido:** o 12 e o que sobrar do 13 fora o bug do ponto 4. Viram limite quando todo o resto do caminho até o release estiver pronto, e nunca seguram o release sozinhos._
6. _**Piso:** nada que trave o jogo ou deixe um lutador preso vira limite conhecido._
7. _**Ordem:** depois do commit do trabalho atual do 13, vêm o 10 e o 02 (e o bug do ponto 4) antes das sobras do 13._
8. _**README:** um item por limite conhecido, nos dois idiomas: o que não faz, o que acontece no lugar e o link do ticket aberto._

_Registrado junto: o termo **Limite conhecido** no glossário. Sem ADR, porque a regra é fácil de mudar. Bugs que o dono marcar como "antes do release" seguram o release como o 10 e o 02._
