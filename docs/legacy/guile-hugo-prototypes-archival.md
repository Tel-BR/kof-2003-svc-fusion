# Archival Record: Guile and Hugo Prototype Phase, Legacy Tools and Banned Methods

_PT-BR: a versão em português fica logo depois da versão em inglês._

This document provides a formal, exhaustive record of the retirement and archival of all tools, scripts, C hooks, and methods developed during the initial prototype phase (Guile and Hugo on Slot `$30`).

> [!CAUTION]
> **STRICT ARCHIVE — DO NOT REUSE OR ADAPT FOR CURRENT OR FUTURE TASKS**
> All methods, heuristics, manual dictionaries, letter-splicing routines, template scaffolding, and naive presentation formulas documented here are **officially deprecated and banned**.
> They were empirical prototype experiments that produced defective results ("uncanny valley" hybrids, audio bleed, engine flag corruption, wrong graphics tiles, and memory collisions).
> Under **ADR 0005**, the project operates exclusively under the **Curated Tier** and **template-free native architecture**, implemented through deterministic binary extraction (`svc_extract.py`), dedicated native C state machines (`src/fighters/`), authentic Name Alphabets, verified palette allocations, and automated visual screenshot proofs.

---

## 1. Inventory of Archived Prototype Components

The following files and components belong strictly to the superseded Guile/Hugo prototype phase:

| Component / File | Prototype Purpose | Why It Failed / Why It Is Banned | Replacement Under ADR 0005 |
|---|---|---|---|
| `tools/kof2003/import_slot/neutral_template.py` | Wrapped Guile/Hugo inside Ash Crimson's (`TEMPLATE_ID = 0x00`) 68000 state structure. | Inherited Ash's audio dispatch (Ash pain cries/win quotes), Sans-Culotte timers, and engine flag `+$D7` which caused routine `$025BDC` to conflate crouching normals with short hops. | Clean, independent state tables populated with zero reliance on Template Fighter logic. |
| `tools/kof2003/import_slot/guile_moveset.py` | Artisanal manual Python dictionary mapping Guile's animation offsets and timing. | Fragile, labor-intensive, error-prone, and incomplete. Did not capture true binary box structures or sub-pixel displacements. | Deterministic automated binary extraction directly from donor ROMs via `svc_extract.py` and `kof_compiler.py`. |
| `tools/kof2003/import_slot/hugo_moveset.py` | Artisanal manual Python dictionary mapping Hugo's animation offsets and timing. | Same failure mode as `guile_moveset.py`. Banned manual dictionary paradigm. | Deterministic automated binary extraction directly from donor ROMs via `svc_extract.py`. |
| `tools/kof2003/import_slot/name_plate.py` (Letter-splicing mode) | Spliced letters from existing fighters' name plates (e.g. G from GATO, U from DUOLON, etc.). | Produced ugly, uneven lettering with inconsistent letter spacing and border artifacts. Banned by ADR 0005. | KOF 2003 **Name Alphabet** built once from the native font (ticket 02), with custom glyphs (hyphen) drawn to match. |
| `tools/kof2003/import_slot/presentation_assets.py` | Generated character-select portrait, order strip, and team-slot icon for Guile. | **Four fatal flaws:** (1) Used SVC cursor tiles (`$06CD96`–`$06CD9B`) instead of real character icons; (2) Used a low-res `80×96` px pre-fight dialogue crop; (3) Used naive palette formula `28 + 2·ID` which collided with original team icons (`102`–`138`) in `$060DEA`; (4) Collided with Group `$2C` animations. | SVC Table 40 post-match victory illustrations (`112×128` px), true `$2AFCA0` SVC grid icons, and free palette slots (`140`–`145`, `150`–`152`, `229`–`231`). |
| `tools/kof2003/import_slot/map_victory_screen.py` | Rerouted the winner ID lookup on the victory screen through the presentation map to Kyo (`$1E`). | Caused imported fighters to show Kyo's victory screen, art, and win quotes instead of their own authentic assets. | Authentic per-character victory screens with own typography, art, and quote tables. |
| `src/kof2003_hooks.c` (`is_guile()`, tag-sniffing) | Sniffed RAM tags (`0x4755494C` / `0x4855474F`) and letter counts (`ng_r8(0x053540u) == 5`) to toggle dispatch between Guile and Hugo in slot `$30`. | Violated slot encapsulation; fragile heuristic sniffing that broke when names changed or slots were reallocated. | Slot-driven dispatch: the slot ID strictly dictates identity. Dedicated per-character modules in `src/fighters/`. |
| `docs/specs/first-svc-character-import/` | Initial prototype specification and playbook documenting the Template Fighter method. | Documents the deprecated Ash-template wrapping workflow. Preserved purely as historical project history. | Superseded by ADR 0005, the Special Operations trio map, and stage-by-stage specifications (`docs/specs/`). |

---

## 2. Catalog of Banned Anti-Patterns (Regras Rígidas)

To prevent future agent sessions from accidentally resurrecting flawed methods, the following engineering anti-patterns are strictly prohibited:

1. **BAN ON TEMPLATE FIGHTERS (`Lutador-molde`):**
   Never copy or borrow an original KOF 2003 fighter's character-specific command lists, hit data, or private 68000 routines. Universal states (`$00`–`$6F`) run on shared engine routines; character-specific states run in clean native C state machines.
2. **BAN ON MANUAL MOVESET DICTIONARIES:**
   Never hand-code animation tables, durations, or frame indices in Python dictionaries (`guile_moveset.py` style). All animation data must come deterministically from `svc_extract.py`.
3. **BAN ON NAME LETTER SPLICING:**
   Never splice fighter names letter-by-letter from other characters' HUD plates (`[(0x1E, 0), (0x02, 1)]`). All names are spelled from declared Name Alphabets.
4. **BAN ON NAIVE PRESENTATION FORMULAS & DIALOGUE CROPS:**
   - Never use `ID + offset` lookups in Group `$2C` (use the four 64-entry lookup tables in relocated banked space).
   - Never use `28 + 2·ID` for Character Select palettes (it overwrites team-slot icon palettes for Shingo through K').
   - Never use pre-fight dialogue faces (`80×96` px) for selection portraits.
   - Never use SVC cursor tiles (`$06CD96`) for team icons (use tilemap `$2AFCA0`).
5. **BAN ON VICTORY REROUTING:**
   Never reroute an imported fighter's victory screen to Kyo or any original fighter.
6. **BAN ON MEMORY TAG / NAME-LENGTH SNIFFING IN C:**
   Never inspect memory strings, letter counts, or text tags in C dispatchers to infer who a fighter is. Slot ID is the sole authority.
7. **BAN ON FAKE MOCK TEST GREENS:**
   Never accept tests that only check Python dictionary return values or mock math. Every visual feature must be verified against actual ROM binaries and automated MAME/player Lua screenshots (Seam 1).

---

_PT-BR:_

# Registro de Arquivamento: Fase de Protótipos de Guile e Hugo, Ferramentas Legadas e Métodos Banidos

Este documento estabelece o registro formal e exaustivo da aposentadoria e arquivamento de todas as ferramentas, scripts, ganchos em C e metodologias desenvolvidas durante a fase inicial de protótipos (Guile e Hugo no Slot `$30`).

> [!CAUTION]
> **ARQUIVAMENTO ESTRITO — NÃO REUTILIZAR OU ADAPTAR PARA TAREFAS ATUAIS OU FUTURAS**
> Todos os métodos, heurísticas, dicionários manuais, rotinas de recorte de letras, andaimes de lutador-molde e fórmulas ingênuas de apresentação aqui documentados estão **oficialmente descontinuados e banidos**.
> Foram experimentos empíricos de prototipagem que geraram resultados defeituosos (lutadores híbridos bizarros, vazamento de áudio, corrupção de flags do motor, tiles visuais incorretos e colisões de memória).
> Sob a **ADR 0005**, o projeto opera exclusivamente sob o **Elenco Curado** e a **arquitetura nativa sem molde**, implementada através de extração binária determinística (`svc_extract.py`), máquinas de estado nativas em C dedicadas (`src/fighters/`), Alfabetos de Nomes autênticos, alocações de paleta verificadas e provas visuais automáticas em capturas de tela.

---

## 1. Inventário dos Componentes de Protótipo Arquivados

Os arquivos e componentes a seguir pertencem estritamente à fase superada de protótipos de Guile e Hugo:

| Componente / Arquivo | Finalidade no Protótipo | Por Que Falhou / Por Que Está Banido | Substituto Sob a ADR 0005 |
|---|---|---|---|
| `tools/kof2003/import_slot/neutral_template.py` | Envelopava Guile e Hugo na estrutura de estados 68000 de Ash Crimson (`TEMPLATE_ID = 0x00`). | Herdou o despacho de áudio do Ash (gemidos de dor e vitória do Ash), temporizadores do Sans-Culotte e a flag de motor `+$D7` que fazia a rotina `$025BDC` confundir normais agachados com pulos curtos. | Tabelas de estado limpas e independentes preenchidas sem dependência de código de Lutador-molde. |
| `tools/kof2003/import_slot/guile_moveset.py` | Dicionário Python manual mapeando offsets de animação e temporizações do Guile. | Frágil, trabalhoso, propenso a erros e incompleto. Não capturava caixas reais binárias nem deslocamentos sub-pixel. | Extração binária determinística automatizada diretamente das ROMs do doador via `svc_extract.py` e `kof_compiler.py`. |
| `tools/kof2003/import_slot/hugo_moveset.py` | Dicionário Python manual mapeando offsets de animação e temporizações do Hugo. | Mesma falha do `guile_moveset.py`. Paradigma de dicionário manual banido. | Extração binária determinística automatizada diretamente das ROMs do doador via `svc_extract.py`. |
| `tools/kof2003/import_slot/name_plate.py` (Modo de recorte de letras) | Recortava letras de placas de outros lutadores (ex.: G do GATO, U do DUOLON, etc.). | Gerava letras feias, desalinhadas, com espaçamento irregular e artefatos de borda. Banido pela ADR 0005. | **Alfabeto de Nomes** do KOF 2003 extraído da fonte original (ticket 02), com glifos novos (hífen) desenhados no mesmo estilo. |
| `tools/kof2003/import_slot/presentation_assets.py` | Gerava retrato de seleção, faixa de ordem e ícone de time para o Guile. | **Quatro erros fatais:** (1) Usou tiles do cursor do SVC (`$06CD96`–`$06CD9B`) em vez do ícone real; (2) Usou recorte de diálogo pré-luta pequeno (`80×96` px); (3) Usou a fórmula `28 + 2·ID` que colidia com os ícones de time originais (`102`–`138`) em `$060DEA`; (4) Colidiu com o Grupo `$2C`. | Ilustrações de vitória da Tabela 40 do SVC (`112×128` px), verdadeiros ícones da grade do SVC em `$2AFCA0` e slots livres comprovados (`140`–`145`, `150`–`152`, `229`–`231`). |
| `tools/kof2003/import_slot/map_victory_screen.py` | Redirecionava o vencedor na tela de vitória pelo mapa de apresentação para o Kyo (`$1E`). | Fazia lutadores importados exibirem a tela de vitória, arte e falas do Kyo em vez dos seus próprios dados. | Telas de vitória autênticas por personagem com tipografia, arte e tabelas de falas próprias. |
| `src/kof2003_hooks.c` (`is_guile()`, tag-sniffing) | Lia tags na RAM (`0x4755494C` / `0x4855474F`) e contagem de letras (`ng_r8(0x053540u) == 5`) para alternar despacho entre Guile e Hugo no slot `$30`. | Violava o encapsulamento de slots; heurística frágil que quebrava ao alterar nomes ou realocar slots. | Despacho exclusivo por ID de slot. Módulos dedicados em C por personagem em `src/fighters/`. |
| `docs/specs/first-svc-character-import/` | Especificação inicial de protótipo que documentava o método de Lutador-molde. | Documenta o fluxo descontinuado de molde sobre o Ash. Preservado estritamente como registro histórico. | Substituído pela ADR 0005, pelo mapa do trio Operações Especiais e pelas specs por etapa (`docs/specs/`). |

---

## 2. Catálogo de Métodos Banidos (Regras Rígidas)

Para impedir que agentes futuros ressuscitem métodos defeituosos, os seguintes padrões são expressamente proibidos:

1. **PROIBIÇÃO DE LUTADOR-MOLDE (`Template Fighter`):**
   Nunca copiar ou tomar emprestadas listas de comando, dados de acerto ou rotinas 68000 privadas de um lutador original do KOF 2003. Estados universais (`$00`–`$6F`) rodam no motor compartilhado; estados próprios rodam em máquinas nativas em C limpas.
2. **PROIBIÇÃO DE DICIONÁRIOS MANUAIS:**
   Nunca codificar tabelas de animação, durações ou índices de quadro em dicionários Python à mão (estilo `guile_moveset.py`). Todos os dados de animação devem vir deterministicamente do `svc_extract.py`.
3. **PROIBIÇÃO DE RECORTE DE LETRAS AVULSAS:**
   Nunca recortar nomes letra por letra de outras placas do HUD (`[(0x1E, 0), (0x02, 1)]`). Todos os nomes são compostos a partir de Alfabetos de Nomes declarados.
4. **PROIBIÇÃO DE FÓRMULAS INGÊNUAS DE APRESENTAÇÃO E RECORTES DE DIÁLOGO:**
   - Nunca usar consultas `ID + deslocamento` no Grupo `$2C` (usar as quatro tabelas de 64 words no espaço bancado livre).
   - Nunca usar `28 + 2·ID` para paletas de seleção (sobrescreve os ícones de time de Shingo até K').
   - Nunca usar rostos de diálogo pré-luta (`80×96` px) para retratos de seleção.
   - Nunca usar os tiles de cursor do SVC (`$06CD96`) para ícones de time (usar o tilemap `$2AFCA0`).
5. **PROIBIÇÃO DE DESVIO DE VITÓRIA:**
   Nunca desviar telas de vitória para o Kyo ou qualquer lutador original.
6. **PROIBIÇÃO DE SNIFFING DE TAG OU COMPRIMENTO DE NOME NO C:**
   Nunca inspecionar strings de memória, contagens de letras ou tags de texto no dispatcher em C para inferir a identidade do lutador. O ID do slot é a única autoridade.
7. **PROIBIÇÃO DE FALSOS VERDES EM MOCKS:**
   Nunca aceitar testes que apenas checam retornos de dicionários ou matemática de mocks. Todo elemento visual deve ser validado contra binários reais da ROM e capturas automáticas do MAME/player em PNG (Seam 1).
