# Attract / demo fight fidelity — owner priority (2026-11-25)

_Not yet specified. Owner priority: **HIGHEST**. Route via `/wayfinder` → `/to-spec` → `/to-tickets` before implementation. Recorded from the owner's playtest of `Jogar-Ensaio.cmd` (candidate `cand-selection`)._

## Observation (owner playtest)

- Boot → memory-card screen ("CARREGANDO DADOS DO MEMORY CARD. NÃO DESLIGUE O SISTEMA." / "ACESSANDO MEMORY CARD") → an **opening video** right after it, where a sound fires. The owner flags this sound as a **diagnostic clue, NOT a priority**.
- Character-select screen sounds are audible, and a **demo fight (attract mode) almost starts**.

## Requirement (owner, highest priority)

The attract **demo fight must render exactly as it does in the original game** (picture and sound). This is the top priority to work perfectly. The opening-video sound is secondary/diagnostic only.

## Open questions / hypotheses

1. Does the demo fight complete and render correctly in `cand-selection`, or diverge / stall / crash? At which frame or scene?
2. Is any divergence caused by the **selection-stage patches** in the `cand-selection` ROM perturbing attract, or by the **native player runtime** (boot / attract path)? Compare against a stock reference build.
3. The opening-video sound after the memory-card screen: which sample / 68000 request fires it? Useful diagnostic for the audio path (and for Condition S / group-8 safety).

## Pointers

- Research 05 (`git show research/05-route-b-pages-unread:docs/wayfinder/special-ops-trio/research/05-route-b-pages-unread.md`): a 25-min MAME attract run played 59 distinct group-8 samples from 29 runs; Condition S unproven; `adpcm_log.lua` key-on method.
- [graphics-set-growth spec](../specs/graphics-set-growth/spec.md): headless native-player capture seam covering boot, attract, selection and fight; reference-vs-build capture comparison by hash.
- [research-id30-table-reads](../specs/first-svc-character-import/research-id30-table-reads.md): attract logs (39,300 frames).
- Candidate + launcher: `private/work/special-ops-trio/cand-selection/` (`Jogar-Ensaio.ps1`, `-Smoke` = headless/mute/30 frames); root `Jogar-Ensaio.cmd`.

---

# Fidelidade do attract / luta de demonstração — prioridade do dono (25/11/2026)

_Ainda não especificado. Prioridade do dono: **MÁXIMA**. Rotear via `/wayfinder` → `/to-spec` → `/to-tickets` antes de implementar. Registrado do teste jogável do dono com `Jogar-Ensaio.cmd` (candidato `cand-selection`)._

## Observação (teste jogável do dono)

- Boot → tela de memory card ("CARREGANDO DADOS DO MEMORY CARD. NÃO DESLIGUE O SISTEMA." / "ACESSANDO MEMORY CARD") → um **vídeo de abertura** logo depois, onde dispara um som. O dono marca esse som como **pista de diagnóstico, NÃO prioridade**.
- Ouvem-se sons da tela de seleção de personagens, e uma **luta de demonstração (attract) quase começa**.

## Requisito (dono, prioridade máxima)

A **luta de demonstração do attract deve renderizar exatamente como no jogo original** (imagem e som). É a prioridade máxima para funcionar perfeitamente. O som do vídeo de abertura é secundário/diagnóstico apenas.

## Perguntas abertas / hipóteses

1. A luta de demonstração completa e renderiza corretamente no `cand-selection`, ou diverge / trava / quebra? Em qual quadro ou cena?
2. A divergência vem dos **patches da etapa de seleção** na ROM do `cand-selection` perturbando o attract, ou do **runtime do player nativo** (caminho de boot / attract)? Comparar contra um build de referência stock.
3. O som do vídeo de abertura após a tela de memory card: qual amostra / pedido do 68000 o dispara? Diagnóstico útil para o caminho de áudio (e para a condição S / segurança do grupo 8).

## Ponteiros

- Pesquisa 05 (`git show research/05-route-b-pages-unread:docs/wayfinder/special-ops-trio/research/05-route-b-pages-unread.md`): execução MAME de 25 min em attract tocou 59 amostras distintas do grupo 8 em 29 trechos; condição S não provada; método de key-on `adpcm_log.lua`.
- [Spec graphics-set-growth](../specs/graphics-set-growth/spec.md): ponto de captura headless do player nativo cobrindo boot, attract, seleção e luta; comparação de capturas referência-vs-build por hash.
- [research-id30-table-reads](../specs/first-svc-character-import/research-id30-table-reads.md): logs de attract (39.300 quadros).
- Candidato + lançador: `private/work/special-ops-trio/cand-selection/` (`Jogar-Ensaio.ps1`, `-Smoke` = headless/mute/30 quadros); `Jogar-Ensaio.cmd` na raiz.

---

## Diagnosis (2026-11-25, headless research)

_Method: empty input script (idle → boot → opening video → title → attract), 12,000 frames headless, captures at frames 600/1500/3000/5000/7000/9000/11000. Three runs: native stock reference (`private/work/graphics-growth/build-a` + `mvs-control-v0.1.0/roms`), native candidate (`cand-selection` build + roms), and MAME MVS original (`kof2003`, euro BIOS) via `match.run.run_mame`. Reproduce: `private/work/special-ops-pre-fight-intro/attract-diag/diag.py` (native ref vs cand) and `diag2.py` (cand vs MAME). Captures stay under `private/`; only hashes/frames recorded here._

**Result 1 — selection patches are innocent.** Candidate vs stock native: **EQUAL, 7/7 captures byte-identical**; both `--verify` report 0 state mismatches. The attract demo fights render correctly in the candidate (frame 5000 = Benimaru vs Shingo, frame 11000 = K' vs Maxima, with the attract "INSERT COIN" overlay). So the selection-stage ROM patches do **not** perturb boot/attract, and ticket 05's code-only changes are unrelated.

**Result 2 — native attract does not line up with the original.** Native vs MAME at matched power-on frames: **NOT equal** (first difference at frame 600, the boot/memory-card screen whose timing is known to differ). More importantly the attract *content* is out of phase: native@5000 = Benimaru/Shingo (round timer 53) while MAME@5000 = Kyo/Leona (timer 56); MAME@11000 = Benimaru/Shingo (timer 54), closely resembling native@5000. The demo-fight rotation/phase of the native runtime therefore does not match the original at matched power-on frames. MAME capture hashes (frame: sha256 prefix): 600 `2faddc9b…`, 1500 `9db57d9b…`, 3000 `ac067c86…`, 5000 `355b58a8…`, 7000 `d184e6d8…`, 9000 `540bf742…`, 11000 `924c545f…`; the native ref and cand sets are identical to each other (full sets re-printable by the diag scripts).

**Open questions for the spec:**
1. Is the native-vs-original attract mismatch a constant boot-length offset, or a genuine demo-rotation / RNG / timer divergence? Align by attract-entry frame (not power-on) and re-compare before concluding.
2. Trace the opening-video sound after the memory-card screen (owner's diagnostic): which sample / 68000 request fires it, and does the native audio path reproduce it?
3. Define "renders exactly as the original" for attract: same demo-fight rotation and timing, or same visual fidelity per fight? This decides the acceptance seam.

_Conclusion: the fidelity gap lives in the **native runtime's boot/attract path**, not in the selection patches and not in ticket 05. Route to a spec (native attract fidelity); first sub-step is the attract-entry alignment above._

_PT-BR: **Método:** roteiro vazio (idle → boot → vídeo de abertura → título → attract), 12.000 quadros headless, capturas nos quadros 600/1500/3000/5000/7000/9000/11000. Três execuções: referência nativa stock (`graphics-growth/build-a` + ROMs `mvs-control`), candidato nativo (`cand-selection`), e original MAME MVS (`kof2003`, BIOS euro) via `match.run.run_mame`. Reproduzir: `private/work/special-ops-pre-fight-intro/attract-diag/diag.py` e `diag2.py`. Capturas ficam em `private/`; aqui só hashes/quadros._

_PT-BR: **Resultado 1 — os patches de seleção são inocentes.** Candidato vs nativo stock: **IGUAIS, 7/7 capturas byte-idênticas**; ambos `--verify` com 0 divergências de estado. As lutas de demonstração renderizam corretamente no candidato (quadro 5000 = Benimaru vs Shingo, 11000 = K' vs Maxima, com overlay "INSERT COIN" do attract). Logo os patches de ROM da seleção **não** perturbam boot/attract, e as mudanças só-de-código do ticket 05 não têm relação._

_PT-BR: **Resultado 2 — o attract nativo não alinha com o original.** Nativo vs MAME nos mesmos quadros desde o power-on: **DIFERENTES** (primeira diferença no quadro 600, tela de boot/memory-card cujo timing já se sabe diferir). Mais importante, o *conteúdo* do attract está fora de fase: nativo@5000 = Benimaru/Shingo (timer 53) enquanto MAME@5000 = Kyo/Leona (timer 56); MAME@11000 = Benimaru/Shingo (timer 54), muito parecido com o nativo@5000. A rotação/fase das lutas de demonstração do runtime nativo portanto não coincide com a original nos quadros pareados. Hashes MAME (prefixo sha256): 600 `2faddc9b…`, 1500 `9db57d9b…`, 3000 `ac067c86…`, 5000 `355b58a8…`, 7000 `d184e6d8…`, 9000 `540bf742…`, 11000 `924c545f…`; os conjuntos nativo-ref e cand são idênticos entre si (conjuntos completos reimprimíveis pelos scripts diag)._

_PT-BR: **Perguntas abertas para a spec:** (1) o descasamento é um deslocamento constante de boot ou divergência real de rotação/RNG/timer? Alinhar pelo quadro de entrada do attract e recomparar antes de concluir. (2) Rastrear o som do vídeo de abertura após o memory card (diagnóstico do dono): qual amostra/pedido do 68000 o dispara e o caminho de áudio nativo o reproduz? (3) Definir "renderiza exatamente como o original" para o attract: mesma rotação/timing das demos, ou mesma fidelidade visual por luta? Isso decide o seam de aceitação._

_PT-BR: **Conclusão:** o gap de fidelidade está no **caminho de boot/attract do runtime nativo**, não nos patches de seleção nem no ticket 05. Rotear para uma spec (fidelidade do attract nativo); primeiro sub-passo é o alinhamento pela entrada do attract acima._
