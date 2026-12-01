---
title: "Play one Route F sample in the native player"
triage: ready-for-agent
status: open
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

- [ ] The preparation CLI verifies that the input and output paths resolve within `private/`, checks the donor dumps, sample hashes and M1 descriptor page bounds, and writes the versioned little-endian pack in the candidate's ROM directory. The manifest carries only the metadata defined in the spec. Identical inputs produce byte-identical packs. A bad hash, descriptor mismatch or path outside `private/` yields a diagnostic and no candidate pack.
- [ ] The player loads the pack using only the candidate's ROM directory. A stock run without a pack keeps Route F inert and preserves the stock key-on trace.
- [ ] A full native replay checks the hook at `$016A70`: `$E000` is a no-op, `$E001`–`$EFFE` dispatch through the 4,094-ID namespace without writing to the Z80 queue, and `$EFFF` and other non-Route-F words fall through. The hook resolves P1, P2 and global ownership from the specified `A4` ranges. The same synthetic voice can play through the direct C entry point.
- [ ] A replay with a known synthetic input verifies that ADPCM-A decodes from reset state, high nibble first, with an exact 1:3 hold against the player's YM2610 stream. The WAV verifies equal L/R contribution, descriptor attenuation with default or optional trim, and independent signed 16-bit saturation without wraparound. The replay preserves stock YM2610 key-ons.
- [ ] Optional diagnostics log the frame, sample ID, owner and category for Route F `play` and `end` events and support private mixed WAV output. Use the preparation CLI and full native player replay as the two test entry points. Record T/E/R/I in the closing resolution and the stage-counts ledger.

_PT-BR_

- [ ] A CLI de preparação verifica que os caminhos de entrada e de saída resolvem dentro de `private/`, confere os dumps do doador, os hashes das amostras e os limites de páginas dos descritores M1 e grava o pacote versionado em little-endian na pasta de ROMs do candidato. O manifesto guarda só os metadados previstos na spec. Entradas iguais geram pacotes idênticos byte a byte. Hash errado, descritor incompatível ou caminho fora de `private/` gera diagnóstico e impede a gravação do pacote.
- [ ] O player carrega o pacote usando só a pasta de ROMs do candidato. Uma execução original sem pacote deixa a Rota F inerte e preserva o rastro de disparos do YM2610.
- [ ] Um replay completo no player nativo verifica o gancho em `$016A70`. A palavra `$E000` é reservada e não toca áudio. De `$E001` a `$EFFE`, as palavras usam a faixa de 4.094 IDs sem escrever na fila do Z80. A palavra `$EFFF` e as demais fora da Rota F seguem pelo caminho original. O gancho identifica P1, P2 e global pelos intervalos de `A4` da spec. A mesma voz sintética também toca pela entrada direta em C.
- [ ] Um replay com entrada sintética conhecida comprova a decodificação ADPCM-A a partir do estado inicial, começando pelo nibble alto, e a repetição exata de 1:3 no fluxo YM2610 do player. O WAV comprova contribuição igual à esquerda e à direita, atenuação do descritor com ganho padrão ou ajustado e saturação de 16 bits com sinal independente por canal, sem estouro numérico. O replay preserva os disparos originais do YM2610.
- [ ] Os diagnósticos opcionais registram quadro, ID da amostra, dono e categoria para os eventos `play` e `end` da Rota F e permitem gravar WAV mixado em `private/`. Usar a CLI de preparação e o replay completo no player nativo como as duas entradas dos testes. Registrar T/E/R/I na resolução de fechamento e no registro de contagens da etapa.
