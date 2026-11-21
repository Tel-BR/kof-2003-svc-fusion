---
id: 32
title: "How many bytes of own sound all SVC Exclusive Characters need, and the routes to a larger sound space"
label: wayfinder:research
mode: AFK
status: closed
assignee: claude-research
blocked_by: [31]
research: research/32-all-exclusive-voices-total:docs/wayfinder/guile-adelheid-slot/research/32-all-exclusive-voices-total.md
---

## Question

[31](31-guile-remaining-voices-choice.md) leaves Guile's extra voices out for lack of space and states the owner's goal: bring every voice of every Exclusive Character later, through a more aggressive expansion of the sound space. How many bytes of character-specific sound (voices and Guile-only-style effects, deduplicated, in 256-byte pages) do all SVC Exclusive Characters need together, per fighter and in total, in the same classification as [30](30-guile-svc-remaining-sounds.md)? And which routes exist to give KOF 2003 that much room: what the address space of the chip, the V region and the M1 program allow, what a larger V region would need in the native port, and what each route costs? Read the SVC and KOF 2003 sound data statically or with MAME as the reading instrument; the output is sizes, counts and costs, not a decision to build.

_PT-BR: o [31](31-guile-remaining-voices-choice.md) deixa as vozes extras do Guile de fora por falta de espaço e registra o objetivo do dono: trazer todas as vozes de todos os exclusivos depois, por uma expansão mais agressiva do espaço de som. Quantos bytes de som próprio (vozes e efeitos só do personagem, sem repetição, em páginas de 256 bytes) todos os Personagens Exclusivos do SVC pedem juntos, por lutador e no total, na mesma classificação do [30](30-guile-svc-remaining-sounds.md)? E que rotas existem para dar esse espaço ao KOF 2003: o que o espaço de endereços do chip, a região V e o programa M1 permitem, o que uma região V maior exigiria no port nativo e quanto cada rota custa? Ler os dados de som do SVC e do KOF 2003 de forma estática ou com o MAME como instrumento de leitura; a saída são tamanhos, contagens e custos, não decisão de construir._

## Notes

- Scope: sizing and routes only. Building the expansion is out of scope for this map.
- Hard rule of `AGENTS.md`: only addresses, sizes, counts and hashes in the notes.

## Resolution

Static sizing and architectural evaluation completed on decrypted SVC and KOF 2003 dumps without game data in git. Full report in [research/32-all-exclusive-voices-total](research/32-all-exclusive-voices-total.md).

### 1. Own Sound Totals (VERIFIED STATIC for sizes; roles INFERRED)

- **26 selectable Exclusive Characters (stock MVS):**
  - **Deduplicated total across all 26:** 7,222,016 bytes = 28,211 pages across 934 distinct V ranges (6.89 MiB; 43.0% of a 16 MiB V region). This is **575.7 times** the 12,544-byte tail of ticket 31.
  - **Per fighter range:** 144,640 bytes (Akuma, 565 pages) to 491,008 bytes (Dan, 1,918 pages); mean 279,513 bytes (~1,092 pages). Guile needs 197,632 bytes (772 pages; 38 enabled rows), exactly reproducing research 30.
  - **Breakdown by kind (per-fighter sum):** Voices 6,101,760 bytes (84.0%); fighter-only effects 1,165,568 bytes (16.0%). Shared effects (54 ranges, 518,144 bytes) are excluded.
  - **By tier / certainty:**
    - Attack voices only (the unit of ticket 31): 50 ranges, 178,176 bytes, 696 pages (14.2x the tail). Mean per fighter is 6,853 bytes; the 12,544-byte tail fits at most four fighters' attack voices (Ryu 1,792, Mars People 2,560, Chun-Li 3,840, Guile 3,840 = 12,032 bytes).
    - Attack voices + tier 2: 74 ranges, 274,944 bytes, 1,074 pages (21.9x the tail).
    - Static-trigger set: 659 ranges, 4,997,632 bytes, 19,522 pages (398.4x the tail).
    - Everything (including rows with no static trigger): 934 ranges, 7,222,016 bytes, 28,211 pages (575.7x the tail).
  - **All 30 exclusives** (adding Athena, Red Arremer, Serious Mr. Karate, Shin Akuma): 8,453,120 bytes, 33,020 pages, 1,076 ranges (8.06 MiB; 50.4% of 16 MiB).
  - **Duplication in KOF:** 0 of 934 ranges match any page-aligned block of KOF V.

### 2. Technical Routes to a Larger Sound Space

- **Hardware & driver constraints:**
  - Chip (YM2610): 16-bit start/end page registers limit linear ADPCM address space to 65,536 pages (16 MiB). Direct addressing beyond 16 MiB is impossible without banking.
  - KOF V ROM: 6,441 pages (1,648,896 bytes) across 65 runs have no descriptor pointing to them (6,235 non-uniform pages; max contiguous run is 100,352 bytes).
  - M1 (Z80): Groups 1-7 have 111 free descriptor rows; total free indices across all groups is 256. 729 free bytes in fixed window (`$0000-$7FFF`), 6,250 free bytes in banked window (`$8000-$FFFF`).
  - 68000 request table: 1,093 zero positions out of 3,535 positions.
- **Routes evaluated (A to F):**
  - **Route A (Tail only, 16 KiB / 12,544 B after Guile):** Zero build cost. Holds attack voices of at most 4 fighters.
  - **Route B (Reclaim 6,441 unreferenced V pages, 1.65 MiB):** Data and descriptor edits only. Holds all 26 attack voices (696 pages, 10.8% of room) or ~8 whole fighters (22.8% of everything). Cannot hold everything (needs 28,211 pages).
  - **Route C (Append V files like graphics):** Gains 0 startable pages alone; chip registers cannot address beyond 16 MiB.
  - **Route D (Per-channel V banking in native ymfm):** Lifts V size limit in native recomp, but requires Z80 latch and driver changes.
  - **Route E (Window swap per match):** Adapter swaps active fighters' samples into reclaimed V pages and rewrites descriptors at match start. The two heaviest fighters need 2,406 pages (static-trigger) or 3,548 pages (everything), well within the 6,441 reclaimed pages.
  - **Route F (Separate native audio path):** Intercepts sound requests and mixes audio natively outside YM2610. Completely removes chip, V page, M1 descriptor, and Z80 limits. Largest build effort.

---

_PT-BR: Dimensionamento estático e avaliação arquitetural concluídos sobre os dumps decifrados do SVC e KOF 2003 sem dados de jogo no git. Relatório completo em [research/32-all-exclusive-voices-total](research/32-all-exclusive-voices-total.md)._

### _1. Totais de Som Próprio (ESTÁTICO VERIFICADO para tamanhos; papéis INFERIDOS)_

- _**26 Personagens Exclusivos selecionáveis (MVS padrão):**_
  - _**Total desduplicado entre todos os 26:** 7.222.016 bytes = 28.211 páginas em 934 faixas distintas de V (6,89 MiB; 43,0% de uma região V de 16 MiB). Isso é **575,7 vezes** a cauda de 12.544 bytes do ticket 31._
  - _**Variação por lutador:** de 144.640 bytes (Akuma, 565 páginas) a 491.008 bytes (Dan, 1.918 páginas); média de 279.513 bytes (~1.092 páginas). O Guile pede 197.632 bytes (772 páginas; 38 linhas ativas), reproduzindo exatamente a pesquisa 30._
  - _**Divisão por tipo (soma por lutador):** Vozes 6.101.760 bytes (84,0%); efeitos exclusivos 1.165.568 bytes (16,0%). Efeitos compartilhados (54 faixas, 518.144 bytes) foram excluídos._
  - _**Por nível de certeza:**_
    - _Apenas vozes de ataque (a unidade do ticket 31): 50 faixas, 178.176 bytes, 696 páginas (14,2x a cauda). Média por lutador é de 6.853 bytes; a cauda de 12.544 bytes comporta no máximo as vozes de ataque de 4 lutadores (Ryu 1.792, Mars People 2.560, Chun-Li 3.840, Guile 3.840 = 12.032 bytes)._
    - _Vozes de ataque + 2º nível: 74 faixas, 274.944 bytes, 1.074 páginas (21,9x a cauda)._
    - _Conjunto com gatilho estático: 659 faixas, 4.997.632 bytes, 19.522 páginas (398,4x a cauda)._
    - _Tudo (incluindo linhas sem gatilho estático): 934 faixas, 7.222.016 bytes, 28.211 páginas (575,7x a cauda)._
  - _**Todos os 30 exclusivos** (somando Athena, Red Arremer, Serious Mr. Karate, Shin Akuma): 8.453.120 bytes, 33.020 páginas, 1.076 faixas (8,06 MiB; 50,4% de 16 MiB)._
  - _**Duplicação no KOF:** 0 das 934 faixas coincide com blocos alinhados do V do KOF._

### _2. Rotas Técnicas para um Espaço de Som Maior_

- _**Restrições de hardware e driver:**_
  - _Chip (YM2610): Registradores de página de início/fim de 16 bits limitam o endereçamento linear de ADPCM a 65.536 páginas (16 MiB). Endereçar acima disso diretamente é impossível sem troca de banco._
  - _ROM V do KOF: 6.441 páginas (1.648.896 bytes) em 65 trechos não possuem nenhum descritor apontando para elas (6.235 páginas não uniformes; maior trecho contíguo tem 100.352 bytes)._
  - _M1 (Z80): Grupos 1 a 7 têm 111 linhas de descritores livres; total de índices livres entre todos os grupos é 256. 729 bytes livres na janela fixa (`$0000-$7FFF`), 6.250 bytes livres na janela de banco (`$8000-$FFFF`)._
  - _Tabela de pedidos do 68000: 1.093 posições zeradas de 3.535 posições totais._
- _**Rotas avaliadas (A até F):**_
  - _**Rota A (Apenas cauda, 16 KiB / 12.544 B pós-Guile):** Custo de build zero. Comporta vozes de ataque de no máximo 4 lutadores._
  - _**Rota B (Reaproveitar 6.441 páginas V não referenciadas, 1,65 MiB):** Apenas edição de dados e descritores. Comporta as vozes de ataque dos 26 lutadores (696 páginas, 10,8% do espaço) ou ~8 lutadores inteiros (22,8% de tudo). Não comporta tudo (exige 28.211 páginas)._
  - _**Rota C (Anexar arquivos V como nos gráficos):** Rendimento zero de páginas alcançáveis; registradores do chip não endereçam além de 16 MiB._
  - _**Rota D (Banco V por canal no ymfm nativo):** Remove limite de tamanho do V no recomp nativo, mas exige latch no Z80 e alterações no driver._
  - _**Rota E (Troca de janela por luta):** O adaptador copia as amostras dos lutadores ativos para as páginas reaproveitadas e reescreve os descritores no início da luta. Os dois lutadores mais pesados demandam 2.406 páginas (gatilho estático) ou 3.548 páginas (tudo), cabendo com folga nas 6.441 páginas reaproveitadas._
  - _**Rota F (Caminho de áudio nativo separado):** Intercepta os comandos de som e mixa o áudio nativamente fora do YM2610. Elimina integralmente limites de chip, páginas V, descritores na M1 e Z80. Maior esforço de implementação._
