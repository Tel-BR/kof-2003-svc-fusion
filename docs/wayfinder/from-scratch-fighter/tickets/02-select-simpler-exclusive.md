---
id: 02
title: "Select a simpler SVC Exclusive Character as benchmark"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: antigravity
blocked_by: []
---

# 02 Select a simpler SVC Exclusive Character as benchmark

## Question

Which SVC Exclusive Character should serve alongside Guile as the "simpler benchmark" for measuring baseline porting cost without projectile or charge complications?

### Candidates:
1. **Balrog / Boxer** (strike-focused, no projectile entities, standard hitboxes).
2. **Hugo** (large brawler/grappler, no projectiles, distinct body proportions).
3. **Dan** (standard shoto motions, short/stub projectile).
4. **Kasumi** (counter/strike based, clean movement, no projectile).

_PT-BR: Qual Personagem Exclusivo do SVC deve acompanhar o Guile como régua mais simples para medir o custo básico de porte sem projéteis ou cargas complexas?_

## Resolution

**Hugo selected by the owner as the benchmark alongside Guile.**

### Rationale and Technical Scope:
- **Zero Projectiles:** Hugo possesses no projectile entities (unlike Dan or standard shotos), completely isolating animation playback, frame boxes, and physical strike/throw logic from projectile pool management.
- **Physical & Grappler Mechanics in Native C:** Tests command grabs (e.g., Moonsault Press, Shootdown Backbreaker, Meat Squasher) and heavy strikes (Giant Palm Bomber, Monster Lariat) implemented cleanly via Native C Dispatch Hooks (`src/exec.c`), establishing how victim attachment/throw states interface with the KOF 2003 engine without 68k assembly friction.
- **Envelope & Collision Stress Test:** Hugo's massive sprite dimensions and distinct pushbox/hurtbox geometry test sprite placement and Added Space allocation on large character profiles, ensuring that the neutral template accommodates diverse body types.
- **Complementary to Guile:** While Guile measures charge partition, charge timers, and traveling projectile entities (Sonic Boom), Hugo measures command motions (half-circles, 360s), large-body collision envelopes, and close-range command throws.

---

### Resolução (PT-BR)

**Hugo selecionado pelo dono como personagem de referência ao lado de Guile.**

### Justificativa e Escopo Técnico:
- **Zero Projéteis:** Hugo não possui nenhuma entidade de projétil (ao contrário de Dan ou shotos convencionais), isolando completamente a reprodução de animações, caixas de colisão e golpes físicos/agarrões do gerenciamento de pools de projéteis.
- **Mecânicas de Agarrão e Físicas em C Nativo:** Testa agarrões de comando (Moonsault Press, Shootdown Backbreaker, Meat Squasher) e golpes pesados de impacto (Giant Palm Bomber, Monster Lariat) implementados de forma limpa através de Ganchos Nativos de Despacho em C (`src/exec.c`), validando a amarração de estados de vítima/arremesso no motor do KOF 2003 sem atrito de assembly 68000.
- **Teste de Estresse de Geometria e Caixas:** O tamanho massivo dos sprites do Hugo e sua geometria diferenciada de pushbox/hurtbox testam o posicionamento de sprites e a alocação no Espaço Acrescentado (Added Space) para perfis corpóreos grandes, garantindo que o molde neutro suporte diferentes portes físicos.
- **Complementar ao Guile:** Enquanto o Guile mede tempos de carga e entidades de projétil móvel (Sonic Boom), o Hugo mede comandos de giro/meia-lua, caixas de colisão de grande porte e agarrões de comando a curta distância.
