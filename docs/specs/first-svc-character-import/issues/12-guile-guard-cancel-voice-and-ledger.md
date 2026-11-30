---
title: "Guile's Guard Cancel attack voice and the sample ledger"
status: closed
triage: wontfix
---

# 12 Guile's Guard Cancel attack voice and the sample ledger

[Parent specification](../spec.md)

## What to build

Guile's Guard Cancel attack plays its own SVC voice (2,048 bytes) every time the attack starts, using the same route as the first voice. A ledger records every sample placed in the free tail (offset, size, hash, owning fighter, and the descriptor and sound word that use it) and the space that remains, and the placement process is written down as the import rule for the next SVC fighter, following [wayfinder ticket 27](../../../wayfinder/guile-adelheid-slot/tickets/27-guile-sounds-route.md).

## Blocked by

[11 Guile's standing-punch voice plays from SVC data](11-guile-standing-punch-voice.md) · Guile's Guard Cancel attack imported and working in the native match (no implementation ticket yet; it follows the review of ticket 04)

## Acceptance criteria

- [x] A scripted native match shows the sound request and chip key-on for the second range at every Guard Cancel attack.
- [x] The ledger lists both voices with their offsets, sizes (1,792 and 2,048 bytes) and hashes, and states the remaining tail space, which is 12,544 bytes if nothing else was placed.
- [x] The written rule says how a new fighter's own samples are placed and recorded, when work stops and returns to the owner, and what the fighter plays meanwhile.
- [x] Original fighters' sounds are unchanged and no game bytes enter git.

## Resolution / Implementation Details

### 1. Sample extraction and V tail placement
- **Source extraction:** 2,048 bytes extracted from `269-v1.v1` at offset `0x724A00` (SHA-256 `acde6185776f24fa28d7bd623540ce28c4ce36360f17334b6acfadf6ea86d1cb`).
- **Placement in V ROM:** Free tail range `[$FFC700, $FFCF00)` (8 pages of 256 bytes, `$FFC7`–`$FFCE`), placed at physical offset `0x7FC700` in `271-v2c.v2`.

### 2. M1 sound driver & Z80 NMI argument pass-through fix
- **Group 1 index 3 configuration:**
  * **Descriptor:** 6 bytes at `$4422` (`$4410 + 3 * 6`): `70 C7 FF CE FF DA` (pages `$FFC7`–`$FFCE`, ADPCM-A channel playback).
  * **Validity bit:** Bit 4 (`0x10`) enabled at `$3F04` (`0x0F | 0x20 | 0x10 = 0x3F`).
- **Discovery and fix for Z80 NMI argument `0x03`:**
  * In stock M1, the NMI interrupt service routine at `$0081` unconditionally evaluated `fe 03; jp z, $0DC9` ahead of inspecting `$fdba` (multi-byte argument pending flag).
  * Because byte `0x03` is the global sound driver reset command, sending `0x03` as an argument byte caused the NMI handler to reset the driver, dropping the argument and silencing playback.
  * An 18-byte in-place reordering at `$0081`–`$0093` checks `($fdba) != 0` before checking `cp $03`. If an argument is expected, byte `0x03` jumps cleanly to queue insertion (`ld (hl), a`). At idle, `0x03` continues to trigger driver soft reset (`$0DC9`) with identical behavior. No other offsets in M1 move.

### 3. 68000 sound routing and action script connection
- **Direct sound table:** Entry `0x4E` in `$16CC2` (`$16D5E`) mapped to `0x1A03` (Group 1 command `0x1A`, index `0x03`).
- **Action script:** Step 0 of action `$83` (Guard Cancel attack / CD counter) updated to sound word `0x404E` (replacing temporary stand-in `0x7101`).

### 4. Verification in native scripted fight
Using `NG_AUDIO_TRACE=1`, a headless native execution exercising Guile blocking an opponent strike and inputting `C+D` (CD counter / Guard Cancel attack) confirmed:
- Frame 5673: Guile transitions to State `$47` / Action `$83`, issuing `[audio] cmd 1A frame 5673 bios=0`.
- Frame 5675: `[audio] cmd 03 frame 5675 bios=0`.
- Frame 5676: `[audio] key-on ch=5 start=FFC7 end=FFCE frame=5676`!
The Guard Cancel attack voice triggers end-to-end on chip directly from SVC sample data.

### 5. Sound Ledger and Import Rules
- Created bilingual document [sound-ledger.md](../sound-ledger.md):
  * **Allocations:** Voice 1 (1,792 B, `$FFC0`–`$FFC6`), Voice 2 (2,048 B, `$FFC7`–`$FFCE`), total allocated: 3,840 bytes.
  * **Remaining space:** Exactly 12,544 bytes (49 pages, `$FFCF`–`$FFFF`) out of 16,384 bytes.
  * **Formal Rules:** Documented the 7 mechanical guidelines for future SVC imports, including first-come first-served page-aligned tail placement, provisional audio rules, and the stop condition returning to the owner when the tail fills.

### 6. Non-regression & Test Suite
- Original fighters' sounds and BGM verified completely intact (`kyo-lone-match.txt` produced 558 key-on events).
- All 103 unit tests in `tools/kof2003/import_slot/tests/` passed.

---

## Português (Brasil)

O ataque de Guard Cancel do Guile toca a voz própria do SVC (2.048 bytes) toda vez que o golpe começa, pela mesma rota da primeira voz. Um livro-caixa registra cada amostra colocada na faixa livre (deslocamento, tamanho, hash, lutador dono e o descritor e a palavra de som que a usam) e o espaço que resta, e o processo de colocação fica escrito como regra de importação para o próximo lutador do SVC, seguindo o [ticket 27 do wayfinder](../../../wayfinder/guile-adelheid-slot/tickets/27-guile-sounds-route.md).

### Bloqueios

[11 Guile's standing-punch voice plays from SVC data](11-guile-standing-punch-voice.md) · o ataque de Guard Cancel do Guile importado e funcionando na luta nativa (ainda sem ticket de implementação; vem depois da revisão do ticket 04)

### Critérios de aceitação

- [x] Uma luta nativa por script mostra o pedido de som e o início da amostra no chip para a segunda faixa em todo ataque de Guard Cancel.
- [x] O livro-caixa lista as duas vozes com deslocamentos, tamanhos (1.792 e 2.048 bytes) e hashes, e informa o espaço que resta na faixa, 12.544 bytes se nada mais foi colocado.
- [x] A regra escrita diz como as amostras próprias de um lutador novo são colocadas e registradas, quando o trabalho para e volta ao dono e o que o lutador toca enquanto isso.
- [x] Os sons dos lutadores originais não mudam e nenhum byte dos jogos entra no git.

### Resolução

1. **Extração da amostra e alocação na cauda V:**
   - Amostra de 2.048 bytes extraída de `269-v1.v1` no deslocamento `0x724A00` (SHA-256 `acde6185776f24fa28d7bd623540ce28c4ce36360f17334b6acfadf6ea86d1cb`).
   - Gravada na cauda livre `[$FFC700, $FFCF00)` (8 páginas de 256 bytes, `$FFC7`–`$FFCE`), no deslocamento físico `0x7FC700` em `271-v2c.v2`.

2. **Driver de som M1 e ajuste de passagem do argumento `0x03` no Z80:**
   - Descritor no índice 3 do Grupo 1 em `$4422`: `70 C7 FF CE FF DA`.
   - Bit 4 (`0x10`) ativado em `$3F04` (`0x0F | 0x20 | 0x10 = 0x3F`).
   - **Descoberta do NMI do Z80:** no M1 original em `$0081`, a instrução `fe 03; jp z, $0DC9` executava antes de checar `$fdba` (sinalizador de argumento pendente). Como `0x03` é o comando global de soft reset do driver, o byte de argumento `0x03` resetava o driver e calava o som.
   - Uma reorganização de 18 bytes em `$0081`–`$0093` avalia `($fdba) != 0` antes do `cp $03`. Se um argumento é esperado, o byte `0x03` vai diretamente para a fila (`ld (hl), a`). Em repouso, `0x03` continua acionando o reset global (`$0DC9`) de forma 100% idêntica. Nenhum outro endereço da M1 é deslocado.

3. **Roteamento no 68000 e conexão com a ação de Guard Cancel:**
   - Entrada `0x4E` da tabela direta do 68000 em `$16D5E` mapeada para `0x1A03`.
   - Passo 0 da ação `$83` (ataque de Guard Cancel / contra-ataque CD) mapeado para a palavra de som `0x404E` (substituindo o reserva `0x7101`).

4. **Validação em combate scriptado nativo:**
   - Guile entra em blockstun (`$3C`) e aciona `C+D` (contra-ataque de CD / Guard Cancel):
   - Quadro 5673: Guile entra no Estado `$47` / Ação `$83`, disparando `[audio] cmd 1A frame 5673 bios=0`.
   - Quadro 5675: `[audio] cmd 03 frame 5675 bios=0`.
   - Quadro 5676: `[audio] key-on ch=5 start=FFC7 end=FFCE frame=5676`!
   - A voz do Guard Cancel toca de ponta a ponta no chip a partir dos dados do SVC.

5. **Livro-caixa e regras de importação:**
   - Criado o documento bilíngue [sound-ledger.md](../sound-ledger.md) com balanço de espaço (3.840 B alocados, 12.544 B livres remanescentes de 16.384 B) e as 7 regras de importação para novos personagens.

6. **Sem regressão e suíte de testes:**
   - Lutadores originais e músicas continuam 100% inalterados (558 eventos key-on na luta de controle do Kyo).
   - Todos os 103 testes unitários em `tools/kof2003/import_slot/tests/` aprovados.

## Archival & Closure (ADR 0005)

Closed as wontfix. This issue belongs to the retired first prototype spec (irst-svc-character-import). All prototype methods (Ash template wrapping, manual moveset tables, spliced HUD plates) were officially deprecated, banned, and archived in [Archival Record: Guile and Hugo Prototype Phase](../../../legacy/guile-hugo-prototypes-archival.md). Work continues under the clean template-free Special Operations trio specifications (special-ops-selection, special-ops-pre-fight-intro).

_PT-BR: Fechado como wontfix. Esta issue pertence à spec de protótipo inicial aposentada (irst-svc-character-import). Todos os métodos de protótipo (molde sobre o Ash, dicionários manuais, placas recortadas) foram oficialmente descontinuados, banidos e arquivados em [Registro de Arquivamento: Fase de Protótipos](../../../legacy/guile-hugo-prototypes-archival.md). O desenvolvimento continua sob as especificações limpas e sem molde do trio Operações Especiais (special-ops-selection, special-ops-pre-fight-intro)._
