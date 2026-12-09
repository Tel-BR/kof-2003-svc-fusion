---
id: "13"
title: "Decide the basic combat gate for the release"
label: wayfinder:grilling
mode: HITL
status: open
assignee:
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
