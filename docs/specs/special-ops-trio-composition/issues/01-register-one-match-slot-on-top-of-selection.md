---
title: "Register one match slot on top of Selection"
triage: ready-for-agent
status: open
---

# 01 Register one match slot on top of Selection

[Parent specification](../spec.md)

## What to build

Prepare a match image for one synthetic Imported Character from an input that already has the Selection Import Stage configured. Reuse the verified selection setup, install the shared match structures and register the slot from its Fighter Declaration. The result must resolve the slot's own resources through the shared lookups.

_PT-BR: Preparar uma imagem de luta para um Personagem Importado sintético a partir de uma entrada que já tem a Etapa de Importação de Seleção configurada. Reaproveitar a seleção verificada, instalar as estruturas compartilhadas de luta e registrar o slot pela sua Declaração do Lutador. As consultas compartilhadas devem encontrar os recursos próprios do slot._

## Blocked by

None. This ticket can start immediately.

_PT-BR: Sem dependências. Este ticket já pode começar._

## Acceptance criteria

- [ ] The preparation command accepts an input with the expected Selection setup and registers a synthetic slot using independently declared state, action, command, frame, palette and sound routing data for this stage.
- [ ] The output keeps the Selection and Order Select entries, original fighter lookups and native announcer configuration intact. Imported lookups resolve the declared slot without Template Fighter data.
- [ ] The command verifies or installs each shared structure according to its existing ownership and fills only the requested slot's entries.
- [ ] An unexpected selection hook, missing required slot routing or invalid placement yields a diagnostic and leaves the input intact with no published output.
- [ ] A command-line test exercises the successful and rejected cases with synthetic inputs.

_PT-BR_

- [ ] O comando de preparação aceita uma entrada com a configuração esperada de Seleção e registra um slot sintético com os dados próprios de estados, ações, comandos, quadros, paletas e roteamento de som exigidos pela etapa.
- [ ] A saída preserva as entradas de Seleção e Escolha de Ordem, as consultas dos lutadores originais e a configuração nativa do narrador. As consultas do slot encontram os dados declarados sem recorrer a Lutador-molde.
- [ ] O comando verifica ou instala cada estrutura compartilhada conforme o responsável por ela e preenche apenas as entradas do slot solicitado.
- [ ] Um ponto de integração de seleção inesperado, a ausência de roteamento obrigatório do slot ou uma alocação inválida gera uma mensagem de diagnóstico, preserva a entrada e impede a publicação da saída.
- [ ] Um teste pela linha de comando cobre os casos aceitos e rejeitados com dados sintéticos.
