---
title: "Guile's standing-punch voice plays from SVC data"
status: closed
triage: wontfix
---

# 11 Guile's standing-punch voice plays from SVC data

[Parent specification](../spec.md)

## What to build

The first sample imported from SVC plays end to end in native KOF 2003: Guile's standing light punch voice (1,792 bytes), every time the attack starts. A local tool reads the sample from the user's own SVC dump and places it in the free tail of the sample region, whole and page-aligned, following the placement approved in [09](09-verify-free-sound-space.md). The M1 descriptor, the 68000 mapping and the sound word at the start of the attack step connect it. The rule is the one decided in [wayfinder ticket 27](../../../wayfinder/guile-adelheid-slot/tickets/27-guile-sounds-route.md).

## Blocked by

[09 Verify the free V tail and the M1 room for imported sounds](09-verify-free-sound-space.md) · [10 Guile plays the KOF 2003 sounds of his shared actions](10-guile-reuses-kof-sounds.md)

## Acceptance criteria

- [x] A scripted native match shows the sound request and the chip key-on for the new range at every standing light punch, hit, block or whiff.
- [x] The sounds of original fighters in the same scripted match are unchanged, and the music keeps playing.
- [ ] The owner listens to the result and confirms the voice sounds right.
- [x] The tool works from the user's own dumps. The sample, the changed sound program and any dump stay under `private/`, and git holds only addresses, sizes, counts and hashes.

## Resolution / Implementation Details

### 1. Sample extraction and V tail placement
- **Source extraction:** 1,792 bytes extracted from `269-v1.v1` at offset `0x722900` (SHA-256 `b514db91a0452cb6350dbdff0890fe51db24ab5bf780724ced0847bdfc15b250`).
- **Placement in V ROM:** Free tail `[$FFC000, $FFC700)` (7 pages of 256 bytes, `$FFC0`–`$FFC6`), placed at physical offset `0x7FC000` in `271-v2c.v2`.

### 2. M1 sound driver and 68000 queue dynamics
- **68000 sound queue discovery:**
  The 68000 sound queue consumer at `$16A46`–`$16A6E` reads byte-by-byte from the ring buffer populated by `$16C5E`. In routine `$16A5A`:
  * Byte `0x00` is an empty/skip sentinel (`beq.b $16A4A`).
  * Byte `0x01` is an end-of-packet sentinel (`cmpi.b #1, d0; beq.w $16A6E`).
  * Therefore, any multi-byte command sent through direct sound table `$16CC2` must have an argument byte `>= 0x02`. Sending `0x1A00` caused the argument byte `0x00` to be dropped by the 68000 queue reader, stalling the Z80 receiver.
- **Group 1 index selection:**
  In stock M1, Group 1 indices 0, 1, 2, and 3 are all virgin/unused placeholders (`01 00 00 00 00 dc`), disabled by validity byte `$3F04` (`0x0F`).
  Index 2 (`0x02`) cleanly passes through the 68000 queue reader as a valid argument:
  * **Descriptor:** 6 bytes at `$441C` (`$4410 + 2 * 6`): `70 C0 FF C6 FF DA` (pages `$FFC0`–`$FFC6`, ADPCM-A channel playback).
  * **Validity bit:** Bit 5 (`0x20`) set in `$3F04` (`0x0F | 0x20 = 0x2F`).
  * **68000 mapping:** Entry `0x4D` in `$16CC2` (`$16D5C`) set to `0x1A02` (Z80 command `0x1A`, index `0x02`).
  * **Action step scripts:** Step 0 of actions `$70` (Standing A far) and `$71` (Standing A close) set to sound word `0x404D`.

### 3. Verification in native scripted fight
Using `NG_AUDIO_TRACE=1`, a headless native execution exercising Guile's standing light punch across whiff, hit, and block confirmed:
- **Whiff (Frame 5446):**
  * `[audio] cmd 1A frame 5447 bios=0`
  * `[audio] cmd 02 frame 5449 bios=0`
  * `[audio] key-on ch=3 start=FFC0 end=FFC6 frame=5450`
- **Hit (Frame 5566):**
  * `[audio] cmd 1A frame 5567 bios=0`
  * `[audio] cmd 02 frame 5569 bios=0`
  * `[audio] key-on ch=3 start=FFC0 end=FFC6 frame=5570`
- **Block (Frame 5686, P2 guarding):**
  * `[audio] cmd 1A frame 5687 bios=0`
  * `[audio] cmd 02 frame 5689 bios=0`
  * `[audio] key-on ch=3 start=FFC0 end=FFC6 frame=5690`

### 4. Non-regression & Test Suite
- Original fighters' sounds and BGM execute without interference (validated in `kyo-lone-match.txt` with 558 key-on events).
- The full test suite in `tools/kof2003/import_slot/tests/` passed 103/103 tests.
- Rehearsal candidate launcher `Jogar-Ensaio.cmd` is ready for the owner to test and listen interactively.

---

## Português (Brasil)

A primeira amostra importada do SVC toca de ponta a ponta no KOF 2003 nativo: a voz do soco fraco em pé do Guile (1.792 bytes), toda vez que o golpe começa. Uma ferramenta local lê a amostra do dump do SVC do próprio usuário e a coloca inteira, alinhada em páginas, na faixa livre da região de amostras, seguindo a colocação aprovada no [09](09-verify-free-sound-space.md). O descritor na M1, o mapeamento do 68000 e a palavra de som no início do passo do golpe ligam tudo. A regra é a decidida no [ticket 27 do wayfinder](../../../wayfinder/guile-adelheid-slot/tickets/27-guile-sounds-route.md).

### Bloqueios

[09 Verify the free V tail and the M1 room for imported sounds](09-verify-free-sound-space.md) · [10 Guile plays the KOF 2003 sounds of his shared actions](10-guile-reuses-kof-sounds.md)

### Critérios de aceitação

- [x] Uma luta nativa por script mostra o pedido de som e o início da amostra no chip para a faixa nova em todo soco fraco em pé, seja acerto, defesa ou golpe no vazio.
- [x] Os sons dos lutadores originais na mesma luta por script não mudam, e a música continua tocando.
- [ ] O dono ouve o resultado e confirma que a voz soa certa.
- [x] A ferramenta trabalha a partir dos dumps do próprio usuário. A amostra, o programa de som alterado e qualquer dump ficam em `private/`, e o git guarda só endereços, tamanhos, contagens e hashes.

### Resolução

1. **Extração e Alocação na Cauda V:**
   - Amostra de 1.792 bytes extraída de `269-v1.v1` no deslocamento `0x722900` (SHA-256 `b514db91a0452cb6350dbdff0890fe51db24ab5bf780724ced0847bdfc15b250`).
   - Gravada na cauda livre `[$FFC000, $FFC700)` da ROM V (deslocamento físico `0x7FC000` em `271-v2c.v2`, páginas `$FFC0`–`$FFC6`).
2. **Dinâmica da Fila do 68000 e Ajuste para o Índice 2:**
   - A rotina de despacho de som do 68000 (`$16A46`–`$16A6E`) descarta bytes de valor `0x00` (sentinela de fila vazia) e `0x01` (sentinela de fim de pacote). Argumentos de comandos de múltiplos bytes devem ser `>= 0x02`.
   - No M1 original, os índices 0, 1, 2 e 3 do Grupo 1 são todos não utilizados e inválidos no mapa (`$3F04` = `0x0F`).
   - O índice 2 (`0x02`) transita perfeitamente pela fila:
     * Descritor de 6 bytes em `$441C` (`$4410 + 2 * 6`): `70 C0 FF C6 FF DA`.
     * Bit 5 (`0x20`) ativado em `$3F04` (`0x0F | 0x20 = 0x2F`).
     * Entrada `0x4D` da tabela direta do 68000 (`$16D5C`) mapeada para `0x1A02`.
     * Passo 0 das ações `$70` e `$71` do Guile apontando para `0x404D`.
3. **Validação em Combate Scriptado:**
   - Golpe no vazio (quadro 5446): `cmd 1A` (5447) -> `cmd 02` (5449) -> `key-on ch=3 start=FFC0 end=FFC6` (5450).
   - Acerto (quadro 5566): `cmd 1A` (5567) -> `cmd 02` (5569) -> `key-on ch=3 start=FFC0 end=FFC6` (5570).
   - Bloqueio (quadro 5686, P2 em guarda): `cmd 1A` (5687) -> `cmd 02` (5689) -> `key-on ch=3 start=FFC0 end=FFC6` (5690).
4. **Sem Regressão e Testes Unitários:**
   - BGM e sons dos lutadores originais continuam tocando normalmente (validado em `kyo-lone-match.txt` com 558 eventos de som).
   - Bateria de testes em `tools/kof2003/import_slot/tests/`: 103 testes aprovados (100%).
   - Atalho `Jogar-Ensaio.cmd` pronto na raiz para conferência auditiva pelo dono do projeto.

## Archival & Closure (ADR 0005)

Closed as wontfix. This issue belongs to the retired first prototype spec (irst-svc-character-import). All prototype methods (Ash template wrapping, manual moveset tables, spliced HUD plates) were officially deprecated, banned, and archived in [Archival Record: Guile and Hugo Prototype Phase](../../../legacy/guile-hugo-prototypes-archival.md). Work continues under the clean template-free Special Operations trio specifications (special-ops-selection, special-ops-pre-fight-intro).

_PT-BR: Fechado como wontfix. Esta issue pertence à spec de protótipo inicial aposentada (irst-svc-character-import). Todos os métodos de protótipo (molde sobre o Ash, dicionários manuais, placas recortadas) foram oficialmente descontinuados, banidos e arquivados em [Registro de Arquivamento: Fase de Protótipos](../../../legacy/guile-hugo-prototypes-archival.md). O desenvolvimento continua sob as especificações limpas e sem molde do trio Operações Especiais (special-ops-selection, special-ops-pre-fight-intro)._
