---
id: "02"
title: "KOF 2003 universal state & step script compiler"
label: wayfinder:research
mode: AFK
status: open
assignee: ""
blocked_by: ["01"]
---

# 02 KOF 2003 universal state & step script compiler

## Question

How can the raw extracted animation, timing, and collision data from SVC Chaos (produced by Ticket 01) be systematically compiled into native KOF 2003 Step Scripts and relocated ROM data tables, providing full, authentic coverage for KOF 2003's universal engine handlers (~120 states for idle, crouch, runs, jumps, short-hops, guards, hit reactions, and knockdowns) without inheriting Template Fighter quirks or colliding with KOF-specific sub-routines (such as `$025BDC` short-hop flag handling)?

### Purpose:
Resolve the architectural impedance mismatch between SVC Chaos and KOF 2003. When a fighter is imported, KOF's common fight engine expects valid Step Scripts and frame descriptors for every standard state. Missing or misaligned scripts cause animation swaps (e.g. crouch attacks executing during short hops), sprite sinking, or engine crashes.

_PT-BR:_

## Pergunta

Como os dados brutos de animação, temporização e colisão extraídos do SVC Chaos (gerados pelo Ticket 01) podem ser sistematicamente compilados em Step Scripts nativos e tabelas de ROM relocadas compatíveis com o KOF 2003, fornecendo cobertura autêntica e completa para os manipuladores universais do motor do KOF 2003 (~120 estados para parado, agachado, corridas, pulos, pulos curtos, defesas, reações a golpes e quedas) sem herdar anomalias de Lutadores-molde ou colidir com sub-rotinas específicas do KOF (como o tratamento de flag de short-hop em `$025BDC`)?

### Objetivo:
Resolver a incompatibilidade arquitetural entre o SVC Chaos e o KOF 2003. Quando um lutador é importado, o motor comum de luta do KOF espera Step Scripts e descritores de quadros válidos para cada estado padrão. Scripts ausentes ou desalinhados causam trocas de animação (ex.: golpes agachados saindo em pulos curtos), afundamento do sprite no chão ou travamentos do motor.

## Key Technical Problems to Solve

1. **The Ground Reference Problem:**
   - KOF 2003 and SVC calculate ground-level Y-offsets differently (`y = -95` vs ground base). The compiler must normalize root displacement vectors automatically.
2. **The Short-Hop & Crouching Normal Separation:**
   - KOF 2003 subroutine `$025BDC` checks bit 3 of `+$D7` (short hop) to determine whether to execute jumping or crouching variants. The compiler must ensure that crouching actions and hop actions are bound to distinct, unambiguous script indices.
3. **Universal State Machine Coverage (~120 states):**
   - In KOF 2003, states `$00` through `$6F` govern universal mechanics (standing, turning, walking, crouching, guarding, light/heavy hit stuns, air hits, sweeps, wall bounces, tech rolls). The compiler must map corresponding SVC animation chains to each universal slot, guaranteeing zero unhandled fallback states.
4. **Collision Box Translation:**
   - Convert SVC 4-box formats (head hurt, body hurt, feet hurt, attack hit) into KOF 2003 collision tables with correct active frame timings.

## Expected Deliverables

1. Formal specification of the Universal Action & State Mapping Matrix (SVC Anim ID -> KOF 2003 State ID / Action ID).
2. Automated Step Script generator module (`tools/kof2003/import_slot/kof_compiler.py`).
3. Automated test validating that all 120 universal states for an imported fighter produce valid, crash-free Step Scripts.
