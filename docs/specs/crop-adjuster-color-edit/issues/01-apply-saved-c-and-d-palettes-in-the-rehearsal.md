---
title: "Apply saved C and D palettes in the Rehearsal"
triage: ready-for-agent
status: open
assignee: claude
touches: [rehearsal, program-rom, import-tools]
---

# 01 Apply saved C and D palettes in the Rehearsal

[Parent specification](../spec.md) · First delivery

## What to build

Open the Rehearsal with the usual shortcut and select Guile or Dhalsim with C or D. In P1 and P2, the Standing Idle colors match the variant already saved in Color Edit. The first candidate carries over the existing edits through the clean Special Operations Trio build for the current approved Import Stage.

## Blocked by

- None. Check current claims on the shared resources before starting.

## Acceptance criteria

- [ ] Carry the existing Guile and Dhalsim edits into private storage without re-entering them. Color Edit and the candidate build use the same fighter and variant mapping and saved source. Reopen the editor to verify both variants for both fighters. Saving one fighter preserves the other fighter's edits. The save confirmation distinguishes a disk write from candidate publication.
- [ ] Verify the edited in-match palette slot using the compiled Standing Idle frame and installed tables. Apply the saved visible words directly, preserving the dark bit and index zero. Compare A/B, effect palettes and unrelated slots with the approved baseline. Check any pose that uses a different slot separately and preserve that slot's colors.
- [ ] Resolve C and D independently. A missing variant or store uses the existing build colors, which Color Edit also previews. Chun-Li retains both current variants. A present variant accepts exactly 16 unsigned 16-bit words in the existing hex string and integer formats. Invalid entries or an unreadable store stop publication, with a diagnostic naming the fighter and variant whenever possible.
- [ ] Use synthetic data to verify two fighters with distinct C and D values, the installed slot, one missing variant, an absent store, malformed data, transparency and the dark bit. Build from a consistent snapshot and verify repeatable outputs from the same input.
- [ ] In the private candidate, compare Guile's and Dhalsim's C and D Standing Idle colors with Color Edit on P1 and P2. Check A and B as controls and Chun-Li's default C and D. Run the current stage's acceptance checks, including full-frame RGB comparisons of the Selection grid and Order Select on identical inputs.
- [ ] After the checks pass and the shared Rehearsal is available, repoint `Jogar-Ensaio.cmd`, verify that it resolves to the intended candidate and starts with `-Smoke`, and record how to test it. Keep game-derived palette values, builds and evidence private.

## Português (Brasil)

Abra o Ensaio pelo atalho de sempre e selecione Guile ou Dhalsim com C ou D. Em P1 e P2, as cores na pose parada correspondem à variante já salva no Color Edit. O primeiro candidato leva os ajustes existentes pela montagem limpa do trio de Operações Especiais na etapa de importação aprovada. Confira no painel quem está usando os recursos compartilhados antes de começar.

- Migrar os ajustes existentes para armazenamento privado sem redigitar cores. Editor e build usam a mesma fonte e o mesmo mapeamento. Conferir as duas variantes dos dois lutadores ao reabrir. Salvar um lutador preserva os ajustes do outro. A confirmação diferencia gravação em disco de publicação no Ensaio.
- Confirmar o slot editado no quadro compilado da pose parada e nas tabelas instaladas. Aplicar as palavras visíveis diretamente e preservar o bit de escurecimento e o índice zero. Comparar A e B, efeitos e outros slots com o candidato aprovado. Conferir separadamente poses que usam outro slot e preservar as cores dele.
- Resolver C e D separadamente. Se faltar a variante ou o arquivo, a montagem e a prévia usam as cores atuais do Ensaio. Chun-Li mantém suas duas variantes. Cada variante presente deve ter 16 palavras de 16 bits sem sinal nos formatos hexadecimal em texto ou inteiro. Dados inválidos ou arquivo ilegível impedem a publicação e geram diagnóstico por lutador e variante quando possível.
- Usar dados sintéticos para verificar dois lutadores com C e D distintos, o slot instalado, uma variante ausente, arquivo ausente, dados inválidos, transparência e bit de escurecimento. Montar a partir de uma leitura consistente e conferir a repetibilidade.
- No candidato privado, comparar C e D de Guile e Dhalsim com o Color Edit na pose parada em P1 e P2. Conferir A e B como controle e as cores padrão de Chun-Li. Rodar a bateria da etapa, incluindo comparações RGB dos quadros inteiros da grade e da Seleção de Ordem com as mesmas entradas.
- Após as verificações e a liberação do Ensaio, reapontar `Jogar-Ensaio.cmd`, conferir o destino e a abertura com `-Smoke` e registrar como jogar. Manter valores derivados do jogo, builds e provas em área privada.
