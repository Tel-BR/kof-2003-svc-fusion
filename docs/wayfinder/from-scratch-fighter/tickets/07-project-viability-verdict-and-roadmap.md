---
id: 07
title: "Project viability verdict and 26-fighter roadmap decision"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: ""
blocked_by: ["05", "06"]
---

# 07 Project viability verdict and 26-fighter roadmap decision

## Question

Based on the actual, measured effort of producing the two working prototypes (simple striker vs projectile/charge), is it genuinely viable for the project to port all 26 SVC Exclusive Characters into KOF 2003, or should the scope and target roster be adjusted?

### Decision outcomes:
1. **Full Roster Viable:** The pipeline automation (MAME capture + clean engine boundary/C hooks) brings per-character port time down to an acceptable threshold (e.g. 1–2 days per character), making all 26 characters viable.
2. **Curated Roster (Phased Target):** Scale down the initial target to a curated tier of 4 to 8 high-demand characters (e.g. Guile, Ken, Chun-Li, Sagat, Boxer, Hugo, Zero, Demitri), with the rest deferred.
3. **Engine Pivot / Scope Realignment:** If the maintenance burden remains disproportionately high, formalize the exact boundary where automated extraction ends and hand-crafted logic begins.

_PT-BR: Com base no esforço real medido na produção dos dois protótipos funcionais (lutador simples vs lutador de projétil/carga), é verdadeiramente viável portar todos os 26 Exclusivos do SVC para o KOF 2003, ou o escopo e o elenco final devem ser ajustados?_

## Resolution

Resolved and closed per ADR 0005. The project viability verdict was delivered: an automated 26-fighter bulk import using template scaffolding is unfeasible (< 4h criterion) and produces flawed hybrids. The project formally adopted Decision Outcome 2: Curated Tier (4–8 fighters) with clean, template-free native C state machines and authentic ROM data extraction.

_PT-BR: Resolvido e fechado conforme a ADR 0005. O veredito de viabilidade do projeto foi emitido: a importação automatizada em massa de 26 lutadores usando andaimes de molde é inviável (critério < 4h) e produz híbridos defeituosos. O projeto adotou formalmente o Resultado de Decisão 2: Elenco Curado (4 a 8 lutadores) com máquinas de estado nativas em C limpas sem molde e extração determinística de ROM._

