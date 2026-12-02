---
title: "Play one Route F sample in the native player"
triage: ready-for-agent
status: closed
touches: [program-rom, import-tools]
---

# 01 Play one Route F sample in the native player

[Parent specification](../spec.md)

## What to build

Prepare a private candidate with one synthetic voice sample and play it in the native PC player from both a 68000 sound request and the direct C playback entry point. A headless replay should let an implementer hear or measure the voice alongside stock Base Game audio.

_PT-BR: Preparar um candidato privado com uma amostra de voz sintética e tocá-la no player nativo de PC tanto por um pedido de som do 68000 quanto pela entrada direta em C. Um replay sem janela deve permitir ouvir ou medir a voz junto com o áudio original do Jogo base._

## Blocked by

None. This ticket can start immediately.

_PT-BR: Sem dependências. Este ticket já pode começar._

## Acceptance criteria

- [x] The preparation CLI verifies that the input and output paths resolve within `private/`, checks the donor dumps, sample hashes and M1 descriptor page bounds, and writes the versioned little-endian pack in the candidate's ROM directory. The manifest carries only the metadata defined in the spec. Identical inputs produce byte-identical packs. A bad hash, descriptor mismatch or path outside `private/` yields a diagnostic and no candidate pack.
- [x] The player loads the pack using only the candidate's ROM directory. A stock run without a pack keeps Route F inert and preserves the stock key-on trace.
- [x] A full native replay checks the hook at `$016A70`: `$E000` is a no-op, `$E001`–`$EFFE` dispatch through the 4,094-ID namespace without writing to the Z80 queue, and `$EFFF` and other non-Route-F words fall through. The hook resolves P1, P2 and global ownership from the specified `A4` ranges. The same synthetic voice can play through the direct C entry point.
- [x] A replay with a known synthetic input verifies that ADPCM-A decodes from reset state, high nibble first, with an exact 1:3 hold against the player's YM2610 stream. The WAV verifies equal L/R contribution, descriptor attenuation with default or optional trim, and independent signed 16-bit saturation without wraparound. The replay preserves stock YM2610 key-ons.
- [x] Optional diagnostics log the frame, sample ID, owner and category for Route F `play` and `end` events and support private mixed WAV output. Use the preparation CLI and full native player replay as the two test entry points. Record T/E/R/I in the closing resolution and the stage-counts ledger.

_PT-BR_

- [x] A CLI de preparação verifica que os caminhos de entrada e de saída resolvem dentro de `private/`, confere os dumps do doador, os hashes das amostras e os limites de páginas dos descritores M1 e grava o pacote versionado em little-endian na pasta de ROMs do candidato. O manifesto guarda só os metadados previstos na spec. Entradas iguais geram pacotes idênticos byte a byte. Hash errado, descritor incompatível ou caminho fora de `private/` gera diagnóstico e impede a gravação do pacote.
- [x] O player carrega o pacote usando só a pasta de ROMs do candidato. Uma execução original sem pacote deixa a Rota F inerte e preserva o rastro de disparos do YM2610.
- [x] Um replay completo no player nativo verifica o gancho em `$016A70`. A palavra `$E000` é reservada e não toca áudio. De `$E001` a `$EFFE`, as palavras usam a faixa de 4.094 IDs sem escrever na fila do Z80. A palavra `$EFFF` e as demais fora da Rota F seguem pelo caminho original. O gancho identifica P1, P2 e global pelos intervalos de `A4` da spec. A mesma voz sintética também toca pela entrada direta em C.
- [x] Um replay com entrada sintética conhecida comprova a decodificação ADPCM-A a partir do estado inicial, começando pelo nibble alto, e a repetição exata de 1:3 no fluxo YM2610 do player. O WAV comprova contribuição igual à esquerda e à direita, atenuação do descritor com ganho padrão ou ajustado e saturação de 16 bits com sinal independente por canal, sem estouro numérico. O replay preserva os disparos originais do YM2610.
- [x] Os diagnósticos opcionais registram quadro, ID da amostra, dono e categoria para os eventos `play` e `end` da Rota F e permitem gravar WAV mixado em `private/`. Usar a CLI de preparação e o replay completo no player nativo como as duas entradas dos testes. Registrar T/E/R/I na resolução de fechamento e no registro de contagens da etapa.

## Resolution

The preparation CLI writes a deterministic v1 `route-f.pack` into the candidate's
`roms/` directory after checking both donor file hashes, each aligned sample hash
and the inclusive M1 page bounds. The native player loads the pack from that
directory. The `$016A70` hook consumes `$E000–$EFFE` with a guest RTS and shares
`kof_route_f_play` with native callers. The mixer decodes raw ADPCM-A in clock
with the YM2610 and clamps the two output channels independently.

The headless test ran the same stock match three ways: control, synthetic
requests without a pack, and requests with a pack. The two control WAVs match
byte for byte, and the Z80 port writes and YM2610 register traces match across all
three. The packed run asserts the boundary words, the A4 owner ranges, the exact
three-frame hold, descriptor gain and trim, and saturation with unequal stereo
background audio. A private pack with the spoken synthetic line “Route F”
played at frame **5305** from the 68000 hook and at frame **5410** from C.
All 17 stock ROM-directory files kept their control SHA-256 hashes.

Build the native player with Python 3.9 or newer. The preparation CLI
`tools/kof2003/import_slot/prepare_route_f.py --help` lists the private input
files and donor hash arguments. To reproduce the full native pytest case, build
with `KOF2003_ROUTE_F_REPLAY=ON` and `KOF2003_YM_TRACE=ON`, set
`KOF_ROUTE_F_CANDIDATE` to a private directory with `build/` and `stock/roms/`,
then run `python -m pytest tools/kof2003/match/tests/test_route_f_runtime.py`
with Python 3.10 or newer. During scripted proof, `KOF_ROUTE_F_REPLAY` points to
a private request file, `KOF_ROUTE_F_TRACE` to the event TSV, and `--wav` to
the private mixed WAV.

**T / E / R / I: 8 / ≥5 / 0 / 0.** Seven CLI cases and one full native
replay case. The edit lower bound covers gain storage, the runtime generation
dependency, the fixed replay calendar, the independent Z80 comparison and the
dispatch-source review. Ear approval belongs to the migration sequence.

### Resolução em português

A CLI de preparação grava o `route-f.pack` v1 de forma determinística em `roms/`
após conferir os hashes dos dois arquivos do doador, de cada amostra alinhada e
os limites inclusivos de páginas do descritor M1. O player carrega o pacote
dessa pasta. O gancho em `$016A70` consome `$E000–$EFFE` com um RTS do 68000 e
usa a mesma função `kof_route_f_play` das chamadas em C. O mixer decodifica
ADPCM-A no relógio do YM2610 e satura cada canal de saída de forma independente.

O teste sem janela rodou a mesma partida original três vezes: controle, pedidos
sintéticos sem pacote e pedidos com pacote. Os dois WAVs de controle são iguais
byte a byte. As escritas na porta do Z80 e os rastros de registradores do YM2610
são iguais nas três execuções. O replay com pacote verifica os limites da faixa,
os donos em A4, a repetição exata de três amostras, atenuação, ajuste de ganho e
saturação com áudio estéreo assimétrico. Um pacote privado com a fala sintética
“Route F” tocou no quadro **5305** pelo gancho do 68000 e no **5410** em C. Os
17 arquivos originais da pasta de ROMs preservaram os hashes SHA-256 do controle.

Use Python 3.9 ou superior para compilar o player. O comando
`tools/kof2003/import_slot/prepare_route_f.py --help` lista as entradas privadas
e os argumentos de hash. Para repetir o teste nativo, compile com
`KOF2003_ROUTE_F_REPLAY=ON` e `KOF2003_YM_TRACE=ON`, defina
`KOF_ROUTE_F_CANDIDATE` para uma pasta privada com `build/` e `stock/roms/`
e rode `python -m pytest tools/kof2003/match/tests/test_route_f_runtime.py`
com Python 3.10 ou superior. Na prova roteirizada, `KOF_ROUTE_F_REPLAY` aponta
para o arquivo privado de pedidos, `KOF_ROUTE_F_TRACE` para o TSV de eventos
e `--wav` para o WAV mixado privado.

**T / E / R / I: 8 / ≥5 / 0 / 0.** Sete casos da CLI e um replay nativo.
O mínimo de edições inclui o armazenamento de ganho, a dependência de geração
do runtime, o calendário fixo do replay, a comparação independente da porta do
Z80 e a revisão do arquivo que contém o despacho. O aceite de ouvido faz parte
da sequência de migração.
