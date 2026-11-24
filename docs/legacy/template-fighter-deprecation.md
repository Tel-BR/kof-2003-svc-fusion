# Archival Record: Deprecation of the Template Fighter and Kyo-Clone Scaffolding

This document records the formal retirement and archival of the **Template Fighter (`Lutador-molde`)** and **Kyo-Clone** development patterns, superseded by [ADR 0005: Curated Tier and Template-Free Native Fighter Architecture](../adr/0005-curated-tier-and-template-free-architecture.md).

For the complete, itemized catalog of all retired prototype tools, scripts, C hooks, and banned anti-patterns from the Guile/Hugo prototype phase, see [Archival Record: Guile and Hugo Prototype Phase and Banned Methods](guile-hugo-prototypes-archival.md).

## What Was Archived and Why

### 1. The "Kyo-Clone" Rehearsal (`tools/kof2003/import_slot/kyo-lone-match.txt`, etc.)
- **Purpose:** Early test to prove that 64-entry tables could be relocated to `$30` by cloning Kyo Kusanagi (`$1E`).
- **Limitation:** While it verified table relocation, it proved that duplicating character entries leaves lingering original fighter side effects (such as residual flame sprites and team index anomalies).
- **Status:** **Archived.** Not to be reused for character imports.

### 2. The "Template Fighter" Paradigm (`neutral_template.py`, `import-playbook.md`)
- **Purpose:** An attempt to wrap an imported fighter (Guile or Hugo) inside an existing KOF 2003 fighter's 68000 state structure (`TEMPLATE_ID = 0x00`, Ash Crimson) in order to achieve rapid automated imports (< 4 hours).
- **Result:** Empirical tests in the Rehearsal proved this created a compromised "uncanny valley" hybrid:
  - Audio dispatch stayed connected to Ash Crimson, resulting in Ash's pain cries and victory voice lines playing.
  - Subroutine `$025BDC` mixed up crouching normals and short hops due to template-specific engine flags (`+$D7`).
  - Nameplates and portraits were assembled artificially by splicing tiles from other names.
- **Status:** **Archived.** Explicitly banned by the owner for future character implementations.

### 3. Artisanal Manual Dictionaries (`guile_moveset.py`, `hugo_moveset.py`)
- **Purpose:** Hardcoded Python offset mappings for animation IDs.
- **Status:** **Archived.** Superseded by `tools/kof2003/import_slot/svc_extract.py`, which deterministically extracts 100% of raw 68000 binary animation trees, frames, and collision boxes directly from donor ROMs.

---

## The New Baseline: Clean Native Implementation Starting with Ryu (Table 16)

Under ADR 0005, development moves forward with **Ryu** as the pioneer of the **Curated Tier**:
- **Table Source:** SVC Chaos Table 16 (1,222 records, 397 poses, 485 animations, 0 unknown opcodes).
- **Clean Architecture:**
  1. Dedicated native C state machine in `src/fighters/ryu_state.c` (no template borrowing).
  2. Input evaluation directly supporting Ryu's motions (Hadouken `↓↘→ + P`, Shoryuken `→↓↘ + P`, Tatsumaki `↓↙← + K`, Shinku Hadouken `↓↘→↓↘→ + P`).
  3. Authentic VROM sound bank dedicated to Ryu.
  4. Authentic SROM character select portrait and typography.

---

_PT-BR:_

# Registro de Arquivamento: Descontinuação do Lutador-Molde e dos Andaimes do Kyo-Clone

Este documento registra o arquivamento formal dos padrões de desenvolvimento de **Lutador-molde** e do **Ensaio do Kyo-Clone**, substituídos pela [ADR 0005: Elenco Curado e Arquitetura de Lutadores Nativos Sem Molde](../adr/0005-curated-tier-and-template-free-architecture.md).

Para o catálogo completo e detalhado de todas as ferramentas de protótipo aposentadas, scripts, ganchos em C e métodos banidos da fase de protótipos de Guile e Hugo, veja [Registro de Arquivamento: Fase de Protótipos de Guile e Hugo e Métodos Banidos](guile-hugo-prototypes-archival.md).

## O Que Foi Arquivado e Por Quê

### 1. O Ensaio do Kyo-Clone (`tools/kof2003/import_slot/kyo-lone-match.txt`, etc.)
- **Finalidade:** Teste inicial para provar que tabelas de 64 entradas podiam ser realocadas para `$30` clonando Kyo Kusanagi (`$1E`).
- **Limitação:** Embora tenha provado a realocação das tabelas, provou que duplicar entradas de lutadores deixava efeitos colaterais residuais do original (como chamas persistentes na tela e anomalias de time).
- **Status:** **Arquivado.** Não deve ser reaproveitado para novos personagens.

### 2. O Paradigma do Lutador-Molde (`neutral_template.py`, `import-playbook.md`)
- **Finalidade:** Tentativa de envelopar um lutador importado (Guile ou Hugo) na estrutura de estados 68000 de um personagem original do KOF 2003 (`TEMPLATE_ID = 0x00`, Ash Crimson) para viabilizar importações rápidas (< 4 horas).
- **Resultado:** Os testes empíricos no Ensaio provaram que isso gerou um híbrido comprometido e estranho:
  - O despacho de áudio permaneceu atrelado ao Ash Crimson, tocando gemidos e frases de vitória do Ash.
  - A rotina `$025BDC` misturou normais agachados com pulos curtos por conta de flags internas do molde (`+$D7`).
  - Placas de nome e portraits foram feitos artificialmente recortando letras de outros lutadores.
- **Status:** **Arquivado.** Expressamente banido pelo dono para futuras implementações de lutadores.

### 3. Dicionários Manuais Artesanais (`guile_moveset.py`, `hugo_moveset.py`)
- **Finalidade:** Mapeamentos manuais de offsets em Python.
- **Status:** **Arquivado.** Substituído pelo `tools/kof2003/import_slot/svc_extract.py`, que extrai deterministicamente 100% das árvores de animação, quadros e caixas de colisão diretamente das ROMs do jogo doador.

---

## O Novo Ponto de Partida: Implementação Nativa Limpa Iniciando por Ryu (Tabela 16)

Sob a ADR 0005, o desenvolvimento avança com **Ryu** como o pioneiro do **Elenco Curado**:
- **Fonte da Tabela:** Tabela 16 do SVC Chaos (1.222 registros, 397 poses, 485 animações, 0 opcodes desconhecidos).
- **Arquitetura Limpa:**
  1. Máquina de estados dedicada em C nativo em `src/fighters/ryu_state.c` (sem moldes herdados).
  2. Leitura de inputs autêntica para os comandos de Ryu (Hadouken `↓↘→ + P`, Shoryuken `→↓↘ + P`, Tatsumaki `↓↙← + K`, Shinku Hadouken `↓↘→↓↘→ + P`).
  3. Banco de som autêntico na VROM dedicado ao Ryu.
  4. Portrait de seleção de personagem e tipografia autênticos na SROM.
