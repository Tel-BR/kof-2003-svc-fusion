---
title: "Dhalsim ($31) intro voice placement — 71-page sample vs 58-page largest safe run"
triage: ready-for-human
---

# 10 Dhalsim ($31) intro voice placement

[Parent specification](../spec.md) · Split from [ticket 05](05-dhalsim-intro-animation-and-voice.md) by owner decision on 2026-11-25 (animation now, voice later).

## The blocker

Dhalsim's authentic SVC round-intro voice (sound-block slot **+8**, row `0x0A18`) is **18,176 bytes = 71 pages** of 256 B, at SVC V1 file offset `0x110700`–`0x114DFF` inclusive in `269-v1.v1`, SHA-256 `34fcbb00c914f6dc84b86d107e7f5efe5c50a314714e6dae31aca107ddfdcff8` (verified read-only 2026-11-25).

The Neo Geo ADPCM-A descriptor plays one **contiguous** start/end page range. Research 05 (VERIFIED STATIC + MAME attract run) established that only **7 runs / 269 pages** of Route B are outside every descriptor, and the largest is **58 pages** (Run 12, `$4EDA00`–`$4F1400`); the tail Run 65 has 64 pages with 49 free after Guile's attack voices. **No safe run fits 71 pages.** The spec's 131-page trio reservation (Guile 29 + Dhalsim 71 + Chun-Li 31) holds in aggregate but not per-run; research 05 already stated the 58-page per-sample cap. Chun-Li's 31 pages fit (Run 59/57/12 or tail remainder) — the blocker is Dhalsim-specific.

The [sound ledger](../../first-svc-character-import/sound-ledger.md) rule 5 **Stop Condition** applies: work stops and returns to the owner with options and costs; a separate native audio path is never built without explicit owner instruction.

_PT-BR: A voz autêntica de intro do Dhalsim no SVC (slot **+8** do bloco de sons, linha `0x0A18`) tem **18.176 bytes = 71 páginas** de 256 B, no offset `0x110700`–`0x114DFF` (inclusive) do arquivo SVC V1 `269-v1.v1`, SHA-256 `34fcbb00c914f6dc84b86d107e7f5efe5c50a314714e6dae31aca107ddfdcff8` (verificado somente-leitura em 25/11/2026)._

_O descritor ADPCM-A do Neo Geo toca um intervalo **contíguo** de páginas. A pesquisa 05 (ESTÁTICO VERIFICADO + execução MAME em attract) estabeleceu que só **7 trechos / 269 páginas** da Rota B estão fora de todo descritor, e o maior tem **58 páginas** (Run 12, `$4EDA00`–`$4F1400`); a cauda Run 65 tem 64 páginas com 49 livres após as vozes de ataque do Guile. **Nenhum trecho seguro comporta 71 páginas.** A reserva de 131 páginas do trio na spec (Guile 29 + Dhalsim 71 + Chun-Li 31) fecha no total, mas não por trecho; a pesquisa 05 já registrava o teto de 58 páginas por amostra. As 31 páginas da Chun-Li cabem (Run 59/57/12 ou resto da cauda) — o bloqueio é só do Dhalsim._

_A regra 5 (**Condição de Parada**) do [livro-caixa de sons](../../first-svc-character-import/sound-ledger.md) se aplica: o trabalho para e volta ao dono com opções e custos; uma rota nativa de áudio nunca é construída sem instrução expressa do dono._

## Options presented to the owner (2026-11-25, decision pending)

1. **Trim investigation** — decode the sample (scratch tooling under `private/`, studying the vendored ymfm reference; no decoder exists in `tools/`) and measure edge silence. If ≥13 pages (3,328 B) are silent, trim only silence and the whole audible voice fits Run 12 (58 pages), inside the spec directive. Cost: one read-only research step. If no silence: dead end, back to the other options.
2. **Split in two** — two descriptors in two safe runs (e.g. 58 pages Run 12 + 13 pages Run 59), two M1 rows, two 68000 entries, step script triggers part 2 when part 1 ends. Cost: extra wiring and tests. Consequence: risk of an audible gap/click mid-line — stock ADPCM-A cannot chain two samples gaplessly.
3. **Native audio route** — the native PC player plays the full voice from an external file synchronized with the intro animation, outside VROM (research 32 routes D/E/F). Cost: deviates from the spec's "strictly safe VROM pages" directive (spec amendment) and new engine work; ledger rule 5 forbids building it without explicit owner instruction. Benefit: full quality, no page limit.
4. **Group-8 reuse research** — research 05 showed 6,172 Route B pages are live group-8 samples; reusing them requires first knowing what the 229 sounds are and whether KOF 2003 can lose them. A new research question, not answered yet.

_PT-BR: Opções apresentadas ao dono em 25/11/2026, decisão pendente:_

1. _**Investigar aparo** — decodificar a amostra (ferramenta de rascunho em `private/`, estudando a referência ymfm vendada; não há decodificador em `tools/`) e medir silêncio nas bordas. Se ≥13 páginas (3.328 B) forem silêncio, aparar só o silêncio e a voz audível inteira cabe no Run 12 (58 páginas), dentro da diretiva da spec. Custo: uma etapa de pesquisa somente-leitura. Sem silêncio: beco sem saída, volta às outras opções._
2. _**Dividir em duas** — dois descritores em dois trechos seguros (ex.: 58 páginas no Run 12 + 13 no Run 59), duas linhas M1, duas entradas no 68000, o script dispara a parte 2 quando a parte 1 termina. Custo: fiação e testes extras. Consequência: risco de buraco/estalo audível no meio da fala — o ADPCM-A original não emenda duas amostras sem intervalo._
3. _**Rota de áudio nativa** — o player nativo de PC toca a voz completa de um arquivo externo sincronizado com a animação de intro, fora da VROM (rotas D/E/F da pesquisa 32). Custo: desvia da diretiva "estritamente nas páginas seguras" da spec (emenda) e trabalho novo no motor; a regra 5 do livro-caixa proíbe construir sem instrução expressa do dono. Benefício: qualidade integral, sem limite de páginas._
4. _**Pesquisa de reuso do grupo 8** — a pesquisa 05 mostrou que 6.172 páginas da Rota B são amostras vivas do grupo 8; reutilizá-las exige saber antes o que são os 229 sons e se o KOF 2003 pode perdê-los. Nova pergunta de pesquisa, ainda não respondida._

## Acceptance criteria

- [ ] Owner chooses a placement route; decision recorded in this ticket.
- [ ] If required by the route: research completed (trim measurement / group-8 inventory / native-route spec) and approved.
- [ ] Dhalsim intro voice installed per the chosen route; ledger rule 5 safety checks pass (no original reader touches the range, valid M1 descriptor/validity bit, 68000 queue parameters respected, scripted playback without regressions).
- [ ] M1 descriptor, 68000 sound-table entry and step-script opcode `0xFC` (`0x00737A`) trigger wired at the authentic animation frame and covered by tests.
- [ ] `docs/fighters/dhalsim.md` voice declarations and the [stage ledger](../../../playbooks/stage-counts.md) updated; sample recorded in the sound ledger.
- [x] [Ticket 05](05-dhalsim-intro-animation-and-voice.md) closed for animation; voice criteria transferred to this ticket.

_PT-BR:_

- _[ ] Dono escolhe a rota de alocação; decisão registrada neste ticket._
- _[ ] Se a rota exigir: pesquisa concluída (medição de aparo / inventário do grupo 8 / spec da rota nativa) e aprovada._
- _[ ] Voz de intro do Dhalsim instalada pela rota escolhida; verificações de segurança da regra 5 passam (nenhum leitor original alcança a faixa, descritor/bit de validade M1 válidos, parâmetros de fila do 68000 respeitados, execução scriptada sem regressões)._
- _[ ] Descritor M1, entrada na tabela de som do 68000 e disparo pelo opcode `0xFC` (`0x00737A`) no quadro autêntico da animação fiados e cobertos por testes._
- _[ ] Declarações de voz em `docs/fighters/dhalsim.md` e o [registro central](../../../playbooks/stage-counts.md) atualizados; amostra lançada no livro-caixa de sons._
- _[x] [Ticket 05](05-dhalsim-intro-animation-and-voice.md) fechado para a animação; critérios de voz transferidos para este ticket._

## Comments

- 2026-11-25 — Created after the owner chose "animation now, voice later" for ticket 05. Full fact base (allocation state, expected M1/68000 wiring scheme, open questions): `private/work/special-ops-pre-fight-intro/impl-05/exploration.md` (git-ignored). Per-run evidence: `git show research/05-route-b-pages-unread:docs/wayfinder/special-ops-trio/research/05-route-b-pages-unread.md`. Voice role as round-start line is INFERRED (static animation-index analogy, research 06 "Left unverified"); aural confirmation outstanding. The animation half of ticket 05 proceeds without voice; the compiled Dhalsim intro step script must remain silent until this ticket lands.

_PT-BR: Criado após o dono escolher "animação agora, voz depois" no ticket 05. Base completa de fatos (estado das alocações, esquema esperado de fiação M1/68000, perguntas abertas): `private/work/special-ops-pre-fight-intro/impl-05/exploration.md` (ignorado pelo git). Evidência por trecho: `git show research/05-route-b-pages-unread:docs/wayfinder/special-ops-trio/research/05-route-b-pages-unread.md`. O papel da voz como fala de início de round é INFERIDO (analogia estática de índice de animação, pesquisa 06 "Left unverified"); confirmação auditiva pendente. A metade da animação do ticket 05 prossegue sem voz; o script de passos compilado da intro do Dhalsim deve permanecer silencioso até este ticket ser resolvido._

- 2026-11-29 — **Role confirmed by ear** (was INFERRED): the owner listened to WAVs decoded from SVC V1 (Guile +10 `0x52C900`, Dhalsim +8 `0x110700`, Chun-Li +9 `0x51BB00`) and confirmed all three are the right intro lines. Placement is still blocked by the 71-page size. Use a row other than 0, 1 or 3 of a group: the Z80 NMI can take those argument bytes as commands ([ticket 04](04-guile-intro-animation-and-voice.md)).

_PT-BR: **Papel confirmado de ouvido** (era INFERIDO): o dono ouviu os WAVs decodificados da V1 do SVC (Guile +10, Dhalsim +8, Chun-Li +9) e confirmou que as três são as falas de intro certas. A alocação segue bloqueada pelo tamanho de 71 páginas. Use uma linha diferente de 0, 1 ou 3 do grupo: a NMI do Z80 pode tratar esses bytes de argumento como comandos._

- 2026-11-29 — **Trim analysis (Option 1): dead end; owner directive recorded.** Threshold sample analysis of `dhalsim-08-inicio-de-round.wav` established that edge silence is only ~0.5 pages (trailing silence ~140 B, leading silence 0 B). The audible speech spans 70.4 of the 71 pages; Option 1 cannot trim it to fit Run 12 (58 pages). The owner decided to close [ticket 05](05-dhalsim-intro-animation-and-voice.md) for the verified animation and keep the voice in this ticket with the directive: "Da mesma forma que for feito para Chun-li" (preserve consistency across the trio).

_PT-BR: **Análise de aparo (Opção 1): beco sem saída; diretriz do dono registrada.** A análise de amostras de `dhalsim-08-inicio-de-round.wav` estabeleceu que o silêncio de borda é de apenas ~0,5 páginas (silêncio final de ~140 B, inicial de 0 B). A fala audível ocupa 70,4 das 71 páginas; a Opção 1 não consegue aparar para caber no Run 12 (58 páginas). O dono decidiu fechar o [ticket 05](05-dhalsim-intro-animation-and-voice.md) para a animação verificada e manter a voz neste ticket com a diretriz: "Da mesma forma que for feito para Chun-li" (preservar consistência no trio)._

