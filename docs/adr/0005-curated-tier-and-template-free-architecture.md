# Curated Tier Roster and Template-Free Native Fighter Architecture

Adopt a Curated Tier of high-impact fighters (4–8 characters: Guile, Hugo, followed by icons such as Ken, Chun-Li, Sagat, Boxer) rather than attempting a 26-fighter full roster, and require all imported fighters to be constructed cleanly without Template Fighters (`Lutador-molde`). Static data (animations, frame layers, collision boxes, durations) continues to be extracted deterministically from donor ROMs via `tools/kof2003/import_slot/svc_extract.py`, while character-specific combat logic, command parsing, charge states, and action dispatch execute via dedicated native C state machines in `src/fighters/` instead of borrowing original KOF 2003 character slots. [Ticket 04](../../wayfinder/definitive-pipeline/tickets/04-definitive-feasibility-gate.md)

Empirical testing during the automated pipeline verification revealed that wrapping an imported character inside an existing fighter's template (Ash Crimson, Slot `$00`) produces an unacceptable hybrid: the fighter inherits the template's audio dispatch tables (playing Ash's victory calls and pain grunts), UI nameplates (stitched artificially from borrowed tiles), and conflicting internal engine flags (such as subroutine `$025BDC` conflating crouching attacks with short-hops). While automating templates allowed rapid prototyping (< 60s builds), the resulting gameplay feel was compromised. Constructing each fighter "the right way" — with dedicated C state machines, authentic full VROM voice banks, and genuine SROM art assets — requires an estimated 30–50 hours per fighter, making an automated 26-fighter import unfeasible (< 4h criterion), but delivering arcade-perfect quality for a curated tier.

Each curated fighter receives:
1. A clean, independent state table and C dispatcher with zero reliance on Template Fighter logic.
2. Direct integration of binary animation and box tables extracted deterministically from SVC Chaos ROM.
3. Complete VROM sound profiles (grunts, special shouts, win quotes) routed to character-specific sound codes.
4. Native SROM character select portraits and typography.

> **Note (2026-11-23, [special-ops-trio ticket 02](../wayfinder/special-ops-trio/tickets/02-trio-name-lettering.md)):** an imported fighter's name, in the selection label and the HUD plate, is spelt from a **name alphabet** built once from KOF 2003's own font (one glyph per letter, plus any glyph drawn to match). That counts as genuine typography. What this ADR rejects is a plate patched name by name from pieces of other fighters' plates.

> **Note (2026-12-08, [first-release assessment](../release/first-release-assessment.md)):** `src/fighters/` does not exist in the repository. Imported fighters are currently built by the tools in `tools/kof2003/import_slot/` (see [ADR 0004](0004-hybrid-rom-data-and-native-c-hooks.md)); `src/` holds only the archived prototype hooks, the RAM definitions and the Route F files. Read the dedicated-module wording above as the intended direction, not the current layout.

Feature work advances directly from this architectural baseline into formal specifications (`docs/specs/`) and implementation tickets.

## Elenco Curado e Arquitetura de Lutadores Nativos Sem Molde

Adotar um Elenco Curado de lutadores de alto impacto (4 a 8 personagens: Guile, Hugo, seguidos por ícones como Ken, Chun-Li, Sagat e Boxer) em vez de perseguir um elenco completo de 26 lutadores, e exigir que todos os personagens importados sejam construídos de forma limpa, sem Lutadores-molde. Os dados estáticos (animações, camadas de quadros, caixas de colisão, durações) continuam sendo extraídos deterministicamente das ROMs do jogo doador via `tools/kof2003/import_slot/svc_extract.py`, enquanto a lógica de combate própria, a leitura de comandos, os estados de carga e o despacho de ações executam através de máquinas de estado nativas em C dedicadas em `src/fighters/`, em vez de pegar emprestados slots originais do KOF 2003. [Ticket 04](../../wayfinder/definitive-pipeline/tickets/04-definitive-feasibility-gate.md)

Os testes empíricos durante a verificação do pipeline automatizado revelaram que envelopar um personagem importado no molde de um lutador existente (Ash Crimson, Slot `$00`) produz um híbrido inaceitável: o lutador herda as tabelas de despacho de áudio do molde (tocando falas de vitória e gemidos de dor do Ash), placas de identificação recortadas artificialmente e conflitos de flags internas do motor (como a rotina `$025BDC` misturando normais agachados com pulos curtos). Embora a automação de moldes permitisse protótipos rápidos (builds em < 60s), a sensação de jogabilidade ficava comprometida. Construir cada lutador "do jeito certo" — com máquinas de estado dedicadas em C, bancos de voz completos e autênticos na VROM e arte legítima na SROM — exige cerca de 30 a 50 horas por lutador, tornando inviável a importação automatizada de 26 lutadores (critério de < 4h), mas entregando qualidade perfeita de arcade para um elenco curado.

Cada lutador curado recebe:
1. Uma tabela de estados limpa e independente com despachante em C próprio, sem qualquer dependência de lógica de Lutador-molde.
2. Integração direta das tabelas binárias de animação e caixas extraídas deterministicamente da ROM do SVC Chaos.
3. Perfis sonoros completos na VROM (gemidos, gritos de especiais, falas de vitória) direcionados para códigos de som próprios do personagem.
4. Portraits de seleção de personagem e tipografia nativos na SROM.

> **Nota (23/11/2026, [ticket 02 do special-ops-trio](../wayfinder/special-ops-trio/tickets/02-trio-name-lettering.md)):** o nome de um lutador importado, na seleção e na placa do placar, é escrito com um **alfabeto de nomes** montado uma vez a partir da fonte do próprio KOF 2003 (um glifo por letra, mais algum glifo desenhado no mesmo estilo). Isso conta como tipografia genuína. O que esta ADR rejeita é a placa remendada nome a nome com pedaços das placas de outros lutadores.

> **Nota (08/12/2026, [avaliação do primeiro release](../release/first-release-assessment.md)):** `src/fighters/` não existe no repositório. Os lutadores importados hoje são construídos pelas ferramentas de `tools/kof2003/import_slot/` (veja a [ADR 0004](0004-hybrid-rom-data-and-native-c-hooks.md)); `src/` guarda só os hooks do protótipo arquivado, as definições de RAM e os arquivos da Rota F. Leia a redação sobre módulos dedicados acima como a direção pretendida, não como a organização atual.

O desenvolvimento avança diretamente a partir desta diretriz arquitetural para as especificações formais (`docs/specs/`) e tickets de implementação.
