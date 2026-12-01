# Sound Ledger — V Tail Sample Allocation & Rules

> **Superseded by [ADR 0008](../../../adr/0008-native-audio-route-for-imported-fighters.md) (2026-12-01, [ticket 09](../../../wayfinder/special-ops-trio/tickets/09-trio-sound-route.md)).** Route B and V-tail sample placement are retired for all Imported Characters in favour of **Route F (Native Audio Route in C)**. Guile's two legacy tail entries (`$FFC000`–`$FFCF00`) are archived as historical records of the superseded first import and are not installed in the clean trio builds. The three Route B intro voices recorded below remain temporary until migrated to Route F under [ticket 15](../../../wayfinder/special-ops-trio/tickets/15-native-audio-route-f.md), after which KOF 2003's V ROM and M1 return to 100% stock.
>
> _**Superado pela [ADR 0008](../../../adr/0008-native-audio-route-for-imported-fighters.md) (01/12/2026, [ticket 09](../../../wayfinder/special-ops-trio/tickets/09-trio-sound-route.md)).** A Rota B e a alocação na cauda da V ficam aposentadas para todos os Personagens Importados em favor da **Rota F (Caminho de Áudio Nativo em C)**. As duas entradas antigas do Guile na cauda (`$FFC000`–`$FFCF00`) ficam arquivadas como registro histórico do primeiro protótipo superado e não estão instaladas nos builds limpos do trio. As três vozes de intro na Rota B abaixo permanecem temporárias até migrarem para a Rota F no [ticket 15](../../../wayfinder/special-ops-trio/tickets/15-native-audio-route-f.md), quando a V ROM e a M1 do KOF 2003 voltam a ficar 100% originais._

_Allocation ledger and import rules for exclusive character samples placed in the free V tail `[$FFC000, $1000000)`._

## 1. Free Tail Allocation Ledger

The free tail at the upper end of KOF 2003's sample memory (`271-v2c.v2`, logical V range `[$FFC000, $1000000)`) contains 16,384 bytes (64 pages of 256 bytes).
Original KOF 2003 ADPCM-A descriptors end at page `$EFFF`, and ADPCM-B descriptors end at page `$FFBF`.
All samples in the tail are allocated on a first-come, first-served basis, whole and page-aligned.

| Item | Fighter | Role / Action | Source Offset (SVC V1) | Tail Range (Logical V) | V2 Physical Offset | Pages | Size (B) | SHA-256 Hash | M1 Descriptor (Group 1) | 68k Table Entry ($16CC2) | Sound Word (Step 0) |
|---|---|---|---|---|---|---|---:|---|---|---|---|
| Voice 1 | Guile ($30) | Standing A far & close ($70, $71) | `0x722900` | `[$FFC000, $FFC700)` | `0x7FC000` | `$FFC0`–`$FFC6` (7) | 1,792 | `b514db91a0452cb6350dbdff0890fe51db24ab5bf780724ced0847bdfc15b250` | Index 2 ($441C): `70 C0 FF C6 FF DA` (bit 5 at $3F04) | 0x4D ($16D5C): `0x1A02` | `0x404D` |
| Voice 2 | Guile ($30) | Guard Cancel attack ($83) | `0x724A00` | `[$FFC700, $FFCF00)` | `0x7FC700` | `$FFC7`–`$FFCE` (8) | 2,048 | `acde6185776f24fa28d7bd623540ce28c4ce36360f17334b6acfadf6ea86d1cb` | Index 3 ($4422): `70 C7 FF CE FF DA` (bit 4 at $3F04) | 0x4E ($16D5E): `0x1A03` | `0x404E` |

### Space Accounting

| Partition | Logical Address Range | Pages | Size | Status |
|---|---|---|---:|---|
| Total Free V Tail Capacity | `[$FFC000, $1000000)` | `$FFC0`–`$FFFF` (64 pages) | 16,384 bytes | Approved baseline (Wayfinder 27) |
| Total Allocated Samples | `[$FFC000, $FFCF00)` | `$FFC0`–`$FFCE` (15 pages) | 3,840 bytes | Allocated (Tickets 11 & 12) |
| **Remaining Free Space** | `[$FFCF00, $1000000)` | `$FFCF`–`$FFFF` (49 pages) | **12,544 bytes** | **Available for future imports** |


### Route B allocations (special-ops-trio, research 05)

| Item | Fighter | Role | Source (SVC V1) | Logical V range | V chip & offset | Pages | SHA-256 | M1 row (Group 1) | 68k entry | Sound word |
|---|---|---|---|---|---|---|---|---|---|---|
| Intro voice | Guile ($30) | Round start, anim 348 frame 1 | `0x52C900` | `[$CDAA00, $CDC700)` (Run 61) | V2 `0x4DAA00` | `$CDAA`–`$CDC6` (29) | `0f4ac786ea212f9d737aebb91c49e34ab798192634ab8249bd15dcb9f09c8b8f` | Row 2 (`$441C`, bit 5 at `$3F04`) | `0x4F` (`$16D60`): `0x1A02` | `0x404F` |
| Intro voice | Chun-Li ($32) | Round start, anim 352 step 5 | `0x51BB00` | `[$CAAB00, $CACA00)` (Run 59) | V2 `0x4AAB00` | `$CAAB`–`$CAC9` (31) | `12d0222de765753ca9bf893c7b30b075483ee4c5e95eb724b9ea63c5499311ac` | Row `$2E` (`$4524`, bit 1 at `$3F09`) | `0x50` (`$16D62`): `0x1A2E` | `0x4050` |
| Intro voice (Part 1) | Dhalsim ($31) | Round start, anim 348 step 1 | `0x110700` | `[$C06000, $C06F00)` (Run 57) | V2 `0x406000` | `$C060`–`$C06E` (15) | `4923fb3fb6df4b4b6d4c57926520146f265d6803bc42190f6d6c90e6159978ab` | Row `$2F` (`$452A`, bit 0 at `$3F09`) | `0x51` (`$16D64`): `0x1A2F` | `0x4051` |
| Intro voice (Part 2) | Dhalsim ($31) | Round start, anim 348 step 6 | `0x111600` | `[$4EDA00, $4F1200)` (Run 12) | V1 `0x4EDA00` | `$4EDA`–`$4F11` (56) | `c28fe2fe706139fb73ac262e35ecea9949a2369a55da7ea2bc107905f0f1423f` | Row `$30` (`$4530`, bit 7 at `$3F0A`) | `0x52` (`$16D66`): `0x1A30` | `0x4052` |

Installed by `tools/kof2003/import_slot/intro_voice.py` ([pre-fight ticket 04](../special-ops-pre-fight-intro/issues/04-guile-intro-animation-and-voice.md), [ticket 06](../special-ops-pre-fight-intro/issues/06-chunli-intro-animation-and-voice.md), [ticket 10](../special-ops-pre-fight-intro/issues/10-dhalsim-intro-voice-placement.md)); runtime proof with the YM2610 key-on trace (`tools/kof2003/match/ym_trace.py`). Dhalsim's full 71-page SVC +8 sample (`0x110700`–`0x114DFF`, 18,176 B, SHA-256 `34fcbb00c914f6dc84b86d107e7f5efe5c50a314714e6dae31aca107ddfdcff8`) is split at the natural pause after page 14 (`acc=0, idx=0`) into 15 pages in Run 57 and 56 pages in Run 12 (total trio Route B allocation: 29 + 31 + 15 + 56 = 131 pages). The tail voices above belong to the superseded first import and are not installed in the trio candidates.

**Argument bytes.** The row index is sent to the driver as the byte after the group command. The Z80 NMI takes `$00` (ignored), `$03` (driver reset) and, unless the driver is already waiting for an argument, `$01` as commands of its own, so rows 0, 1 and 3 of a group cannot be used for imported sounds without changing the driver. Row 1 silenced Guile's voice and replaced the round-start music and announcer calls (ticket 04).

---

## 2. Formal Import Rules for Future Characters

Following owner decisions recorded in [Wayfinder Ticket 27](../../../wayfinder/guile-adelheid-slot/tickets/27-guile-sounds-route.md) and verified in Tickets 09, 11, and 12, the import of character audio follows a seven-part mechanical rule:

1. **Scope of Own Sounds:**
   - Import from SVC Chaos is strictly limited to sounds exclusive to the Imported Character, principally their voices (attack vocalizations, etc.) and character-specific moves that have no KOF 2003 counterpart.
   - Hurt, knockout, taunt, and victory voices wait for dedicated tickets. Break-fall ground recovery remains silent (as in SVC).
2. **Shared Combat Effects:**
   - Each shared combat action copies the sound code that KOF 2003 already plays in the action of equivalent role (walk, run, jump takeoff, landing, roll, guard, standard swings, light/heavy impact).
   - Manual choices by the owner are required only where SVC has a sound with no KOF counterpart.
3. **Voice Trigger Mechanism:**
   - The voice triggers every time the attack starts, driven directly by the sound word encoded in step 0 of the action step script.
   - SVC Chaos's conditional timing rules and randomized vocalization branches are not copied.
4. **Placement in Free V Tail:**
   - Samples are placed into the free tail `[$FFC000, $1000000)` of the V region (16,384 bytes).
   - Allocation is first-come, first-served.
   - Whole samples only, strictly page-aligned (256-byte increments).
   - There is no fixed per-fighter quota.
   - Every placed sample must be recorded in this ledger with exact offset, size, hash, owning fighter, M1 descriptor, and 68000 sound word.
5. **Safety Verification & Stop Condition:**
   - Safety checks must precede and accompany placement: verify that original readers do not touch the allocated range, that M1 validity bits and descriptors are valid, that 68000 queue parameters are respected, and that a scripted match demonstrates playback without regressions.
   - **Stop Condition:** If any safety check fails, or if the free tail fills up, WORK STOPS AND RETURNS TO THE OWNER with the options and their costs. A separate native audio path is never built automatically without explicit owner instruction.
6. **Provisional Audio (Stand-in Meanwhile):**
   - Until an exclusive sample is installed, verified, and playing, the action uses the KOF 2003 stand-in sound of the equivalent action (rule 2) or remains silent.
7. **Game Data Boundary:**
   - Game dumps, decrypted binaries, extracted audio files, and patched binaries reside under `private/` and are processed by local tools.
   - Git tracks only tools, tests, addresses, offsets, sizes, counts, and cryptographic hashes.

---

# Português (Brasil)

# Livro-Caixa de Sons — Alocação de Amostras na Cauda V e Regras

_Livro-caixa de alocação e regras de importação para amostras exclusivas de personagens importados na cauda livre de V `[$FFC000, $1000000)`._

## 1. Registro de Alocação da Cauda Livre

A cauda livre no topo da memória de amostras do KOF 2003 (`271-v2c.v2`, faixa lógica V `[$FFC000, $1000000)`) contém 16.384 bytes (64 páginas de 256 bytes).
Os descritores originais ADPCM-A do KOF 2003 terminam na página `$EFFF`, e os de ADPCM-B na página `$FFBF`.
Todas as amostras na cauda são alocadas por ordem de chegada, completas e alinhadas em páginas.

| Item | Lutador | Papel / Ação | Deslocamento Origem (SVC V1) | Faixa na Cauda (V Lógico) | Deslocamento Físico em V2 | Páginas | Tamanho (B) | Hash SHA-256 | Descritor M1 (Grupo 1) | Entrada Tabela 68k ($16CC2) | Sound Word (Passo 0) |
|---|---|---|---|---|---|---|---:|---|---|---|---|
| Voz 1 | Guile ($30) | Soco fraco em pé longe e perto ($70, $71) | `0x722900` | `[$FFC000, $FFC700)` | `0x7FC000` | `$FFC0`–`$FFC6` (7) | 1.792 | `b514db91a0452cb6350dbdff0890fe51db24ab5bf780724ced0847bdfc15b250` | Índice 2 ($441C): `70 C0 FF C6 FF DA` (bit 5 em $3F04) | 0x4D ($16D5C): `0x1A02` | `0x404D` |
| Voz 2 | Guile ($30) | Ataque de Guard Cancel ($83) | `0x724A00` | `[$FFC700, $FFCF00)` | `0x7FC700` | `$FFC7`–`$FFCE` (8) | 2.048 | `acde6185776f24fa28d7bd623540ce28c4ce36360f17334b6acfadf6ea86d1cb` | Índice 3 ($4422): `70 C7 FF CE FF DA` (bit 4 em $3F04) | 0x4E ($16D5E): `0x1A03` | `0x404E` |

### Balanço de Espaço

| Partição | Faixa de Endereço Lógico | Páginas | Tamanho | Estado |
|---|---|---|---:|---|
| Capacidade Total da Cauda Livre V | `[$FFC000, $1000000)` | `$FFC0`–`$FFFF` (64 páginas) | 16.384 bytes | Linha de base aprovada (Wayfinder 27) |
| Total Alocado em Amostras | `[$FFC000, $FFCF00)` | `$FFC0`–`$FFCE` (15 páginas) | 3.840 bytes | Alocado (Tickets 11 e 12) |
| **Espaço Livre Remanescente** | `[$FFCF00, $1000000)` | `$FFCF`–`$FFFF` (49 páginas) | **12.544 bytes** | **Disponível para futuras importações** |


### Alocações na Rota B (special-ops-trio, pesquisa 05)

| Item | Lutador | Papel | Origem (SVC V1) | Faixa V lógica | Chip V e deslocamento | Páginas | SHA-256 | Linha M1 (Grupo 1) | Entrada 68k | Sound word |
|---|---|---|---|---|---|---|---|---|---|---|
| Voz de intro | Guile ($30) | Início de round, anim 348 quadro 1 | `0x52C900` | `[$CDAA00, $CDC700)` (Run 61) | V2 `0x4DAA00` | `$CDAA`–`$CDC6` (29) | `0f4ac786ea212f9d737aebb91c49e34ab798192634ab8249bd15dcb9f09c8b8f` | Linha 2 (`$441C`, bit 5 em `$3F04`) | `0x4F` (`$16D60`): `0x1A02` | `0x404F` |
| Voz de intro | Chun-Li ($32) | Início de round, anim 352 passo 5 | `0x51BB00` | `[$CAAB00, $CACA00)` (Run 59) | V2 `0x4AAB00` | `$CAAB`–`$CAC9` (31) | `12d0222de765753ca9bf893c7b30b075483ee4c5e95eb724b9ea63c5499311ac` | Linha `$2E` (`$4524`, bit 1 em `$3F09`) | `0x50` (`$16D62`): `0x1A2E` | `0x4050` |
| Voz de intro (Parte 1) | Dhalsim ($31) | Início de round, anim 348 passo 1 | `0x110700` | `[$C06000, $C06F00)` (Run 57) | V2 `0x406000` | `$C060`–`$C06E` (15) | `4923fb3fb6df4b4b6d4c57926520146f265d6803bc42190f6d6c90e6159978ab` | Linha `$2F` (`$452A`, bit 0 em `$3F09`) | `0x51` (`$16D64`): `0x1A2F` | `0x4051` |
| Voz de intro (Parte 2) | Dhalsim ($31) | Início de round, anim 348 passo 6 | `0x111600` | `[$4EDA00, $4F1200)` (Run 12) | V1 `0x4EDA00` | `$4EDA`–`$4F11` (56) | `c28fe2fe706139fb73ac262e35ecea9949a2369a55da7ea2bc107905f0f1423f` | Linha `$30` (`$4530`, bit 7 em `$3F0A`) | `0x52` (`$16D66`): `0x1A30` | `0x4052` |

Instaladas pelo `intro_voice.py` (tickets 04, 06 e 10 da pré-luta), com prova em execução pelo registro de amostras do YM2610. A amostra completa +8 do Dhalsim (`0x110700`–`0x114DFF`, 18.176 B, 71 páginas, SHA-256 `34fcbb00c914f6dc84b86d107e7f5efe5c50a314714e6dae31aca107ddfdcff8`) é dividida na pausa natural após a página 14 (`acc=0, idx=0`) em 15 páginas no Run 57 e 56 páginas no Run 12 (alocação total do trio na Rota B: 29 + 31 + 15 + 56 = 131 páginas). As vozes da cauda acima pertencem ao primeiro import, superado, e não estão instaladas nos candidatos do trio.

**Bytes de argumento.** O número da linha vai ao driver no byte seguinte ao comando do grupo. A NMI do Z80 trata `$00` (ignorado), `$03` (reset do driver) e, quando o driver ainda não espera um argumento, `$01` como comandos próprios. Por isso as linhas 0, 1 e 3 de um grupo não servem para sons importados sem mudar o driver. A linha 1 calou a voz do Guile e trocou a música e as falas do narrador no início do round (ticket 04).

---

## 2. Regras Formais de Importação para Novos Lutadores

Seguindo as decisões do dono registradas no [Ticket 27 do Wayfinder](../../../wayfinder/guile-adelheid-slot/tickets/27-guile-sounds-route.md) e validadas nos Tickets 09, 11 e 12, a importação de áudio para cada novo lutador obedece a sete diretrizes mecânicas:

1. **Escopo dos sons próprios:**
   - A importação do SVC Chaos é estritamente restrita a sons próprios do lutador (falas de ataque, golpes característicos sem par no KOF).
   - Vozes de dor, nocaute, provocação e vitória esperam tickets posteriores. Recuperação de queda permanece muda (como no SVC).
2. **Efeitos compartilhados de combate:**
   - Cada ação de combate compartilhada copia o código de som que o KOF 2003 já toca na ação de mesmo papel (andar, correr, subida/pouso de pulo, esquiva, guarda, golpes normais, impactos).
   - Escolhas manuais pelo dono ocorrem apenas onde o SVC tiver som sem par correspondente no KOF.
3. **Gatilho da voz:**
   - A voz toca toda vez que o ataque inicia, acionada pela palavra de som no passo 0 do script da ação.
   - Regras condicionais ou aleatórias do SVC Chaos não são copiadas.
4. **Alocação na cauda livre de V:**
   - Amostras entram na cauda livre `[$FFC000, $1000000)` da região V (16.384 bytes).
   - Alocação por ordem de chegada (first-come, first-served).
   - Apenas amostras inteiras e estritamente alinhadas em páginas de 256 bytes.
   - Sem cota fixa por lutador.
   - Toda amostra alocada é obrigatoriamente lançada neste livro-caixa com deslocamento, tamanho, hash, lutador dono, descritor M1 e código no 68000.
5. **Segurança e Condição de Parada:**
   - Antes e durante a alocação, comprovar que nenhum leitor original alcança a faixa, que os descritores e bits de validade na M1 são válidos, que os sentinelas da fila do 68000 são respeitados e que a execução scriptada reproduz o áudio sem regressões.
   - **Condição de Parada:** Se qualquer verificação de segurança falhar ou a cauda encher, O TRABALHO PARA E RETORNA AO DONO com as opções e seus custos. Uma rota nativa separada de áudio nunca é construída automaticamente sem instrução expressa.
6. **Áudio provisório (reserva enquanto isso):**
   - Até que a voz própria seja instalada e validada, a ação usa o som reserva do KOF 2003 (regra 2) ou permanece silenciosa.
7. **Privacidade dos dados dos jogos:**
   - Dumps, ROMs decifradas, arquivos de áudio e binários corrigidos residem sob `private/` e são manipulados por ferramentas locais.
   - O git armazena unicamente ferramentas, testes, endereços, deslocamentos, tamanhos, contagens e hashes criptográficos.
