---
title: "Apply saved C and D palettes in the Rehearsal"
triage: ready-for-agent
status: closed
touches: [rehearsal]
---

# 01 Apply saved C and D palettes in the Rehearsal

[Parent specification](../spec.md) · First delivery

## What to build

Open the Rehearsal with the usual shortcut and select Guile or Dhalsim with C or D. In P1 and P2, the Standing Idle colors match the variant already saved in Color Edit. The first candidate carries over the existing edits through the clean Special Operations Trio build for the current approved Import Stage.

## Blocked by

- None. Check current claims on the shared resources before starting.

## Acceptance criteria

- [x] Carry the existing Guile and Dhalsim edits into private storage without re-entering them. Color Edit and the candidate build use the same fighter and variant mapping and saved source. Reopen the editor to verify both variants for both fighters. Saving one fighter preserves the other fighter's edits. The save confirmation distinguishes a disk write from candidate publication.
- [x] Verify the edited in-match palette slot using the compiled Standing Idle frame and installed tables. Apply the saved visible words directly, preserving the dark bit and index zero. Compare A/B, effect palettes and unrelated slots with the approved baseline. Check any pose that uses a different slot separately and preserve that slot's colors.
- [x] Resolve C and D independently. A missing variant or store uses the existing build colors, which Color Edit also previews. Chun-Li retains both current variants. A present variant accepts exactly 16 unsigned 16-bit words in the existing hex string and integer formats. Invalid entries or an unreadable store stop publication, with a diagnostic naming the fighter and variant whenever possible.
- [x] Use synthetic data to verify two fighters with distinct C and D values, the installed slot, one missing variant, an absent store, malformed data, transparency and the dark bit. Build from a consistent snapshot and verify repeatable outputs from the same input.
- [x] In the private candidate, compare Guile's and Dhalsim's C and D Standing Idle colors with Color Edit on P1 and P2. Check A and B as controls and Chun-Li's default C and D. Run the current stage's acceptance checks, including full-frame RGB comparisons of the Selection grid and Order Select on identical inputs.
- [x] After the checks pass and the shared Rehearsal is available, repoint `Jogar-Ensaio.cmd`, verify that it resolves to the intended candidate and starts with `-Smoke`, and record how to test it. Keep game-derived palette values, builds and evidence private.

## Português (Brasil)

Abra o Ensaio pelo atalho de sempre e selecione Guile ou Dhalsim com C ou D. Em P1 e P2, as cores na pose parada correspondem à variante já salva no Color Edit. O primeiro candidato leva os ajustes existentes pela montagem limpa do trio de Operações Especiais na etapa de importação aprovada. Confira no painel quem está usando os recursos compartilhados antes de começar.

- Migrar os ajustes existentes para armazenamento privado sem redigitar cores. Editor e build usam a mesma fonte e o mesmo mapeamento. Conferir as duas variantes dos dois lutadores ao reabrir. Salvar um lutador preserva os ajustes do outro. A confirmação diferencia gravação em disco de publicação no Ensaio.
- Confirmar o slot editado no quadro compilado da pose parada e nas tabelas instaladas. Aplicar as palavras visíveis diretamente e preservar o bit de escurecimento e o índice zero. Comparar A e B, efeitos e outros slots com o candidato aprovado. Conferir separadamente poses que usam outro slot e preservar as cores dele.
- Resolver C e D separadamente. Se faltar a variante ou o arquivo, a montagem e a prévia usam as cores atuais do Ensaio. Chun-Li mantém suas duas variantes. Cada variante presente deve ter 16 palavras de 16 bits sem sinal nos formatos hexadecimal em texto ou inteiro. Dados inválidos ou arquivo ilegível impedem a publicação e geram diagnóstico por lutador e variante quando possível.
- Usar dados sintéticos para verificar dois lutadores com C e D distintos, o slot instalado, uma variante ausente, arquivo ausente, dados inválidos, transparência e bit de escurecimento. Montar a partir de uma leitura consistente e conferir a repetibilidade.
- No candidato privado, comparar C e D de Guile e Dhalsim com o Color Edit na pose parada em P1 e P2. Conferir A e B como controle e as cores padrão de Chun-Li. Rodar a bateria da etapa, incluindo comparações RGB dos quadros inteiros da grade e da Seleção de Ordem com as mesmas entradas.
- Após as verificações e a liberação do Ensaio, reapontar `Jogar-Ensaio.cmd`, conferir o destino e a abertura com `-Smoke` e registrar como jogar. Manter valores derivados do jogo, builds e provas em área privada.

## Resolution / Resolução

The owner confirmed on 2026-12-06 that Guile's saved C and D colours work in the integrated Rehearsal and approved them. The Windows battery recorded below verified the installed palette slots, the default variants and the full-frame Selection and Order Select captures. The editor and the build use the same private store.

The original delivery was tested as `cand-colors`. At closure, the shortcut opened the approved integrated `cand-run-palette-fix`, which carries the same published colour edits. See the [integrated candidate's verification](../../mugen-run-cycle/issues/03-install-chun-lis-mugen-run-in-the-rehearsal.md#resolution--resolução).

_O dono confirmou em 06/12/2026 que as cores C e D salvas do Guile funcionam no Ensaio integrado e aprovou a entrega. A bateria no Windows registrada abaixo conferiu os slots de paleta, as variantes padrão e as capturas completas das duas telas de seleção. O editor e o build usam o mesmo arquivo privado. No encerramento, o atalho abria o `cand-run-palette-fix` aprovado, que leva as mesmas edições de cor publicadas._

## Comments

### 2026-12-06 — Code, store migration and ROM candidate done; Windows player build, battery and shortcut remain (claude)

**Done.** Commits `9b7795d` and `fcb26b5` on `codex/special-ops-pre-fight-intro`.

- **One saved source.** Color Edit and the trio build read `private/color-edit/custom_palettes.json` (`custom_palettes.PALETTES_JSON`). The working copy of the tracked store was migrated there unchanged (validated, SHA-256 `ed0b030f…`). **For the Resolution:** the tracked `tools/kof2003/import_slot/custom_palettes.json` was removed from tracking (`git rm`, no history rewrite) and its path added to `.gitignore`; no placeholder was left. The store holds **Guile C and D only**: the owner discarded his Dhalsim C edit before this ticket, so Dhalsim and Chun-Li use the generated C/D. The editor previews those generated colours (no longer a copy of A/B).
- **Slot.** Every Standing Idle frame of `$30`, `$31` and `$32` draws with frame palette offset `$10` (slot 0), read from the installed step and frame directories. `round_fighter.round_palettes` writes colours 1–15 of a saved variant into slot 0 of that variant, dark bit as saved; index zero, A/B, the effect slots 8–11 and the slots other poses use (4, 5, 7) keep the generated colours.
- **Validation.** `custom_palettes.read_saved_palettes` reads one snapshot per build and refuses anything but 16 unsigned 16-bit words (hex string or integer) per C/D variant, naming `fighter/variant`; an unreadable store names the file. `prepare_trio_route_f.py` stops before writing anything (checked: exit 1, no output directory) and prints the store SHA-256 and which variants are saved or generated.
- **Tests (VM, Linux).** `tests/test_saved_palettes.py` (24, synthetic palettes; the trio-build cases use the private dumps) plus the import_slot suite: everything passes except `test_hud_alphabet` (needs the Windows CMake compiler path) and `test_crop_adjuster.py` (no tkinter in the VM). `test_match_install::test_command_registers…` failed once under load and passes alone.
- **ROM candidate.** `private/work/crop-adjuster-color-edit-01/cand-colors` (built by that folder's `build_cand.py --roms-only`): two builds, 20/20 identical ROM hashes, `271-pd.bin` SHA-256 `264aab6ca3d1bd52f1b4d916900119dd5658c5c2ab5fbd8f1aa44e93d01feae3`. The same code with no store rebuilds `cand-normals` byte for byte (`41c10823…`). Against `cand-normals`, only `271-pd.bin` differs, by 29 bytes, all inside Guile's C and D slot 0; `installed_palettes.py` reports PASS (`cand-colors-palettes.txt`).

**Remaining (Windows, owner).** Build the native player, run the palette check and the battery (`battery-colors.ps1`, which adds `test_recovered_rehearsal.py` for full-frame Selection/Order RGB and an intro-capture comparison with `cand-normals`), run `test_crop_adjuster.py` (reopen, save one fighter keeps the other, the disk-vs-Rehearsal message), compare Guile C/D and the Dhalsim/Chun-Li controls with Color Edit on P1 and P2, then repoint `Jogar-Ensaio.cmd` to `private/work/crop-adjuster-color-edit-01/Jogar-Ensaio.ps1` and run `-Smoke`. Criteria 1, 5 and 6 stay open until then. The code and the ROM candidate are done, so `touches:` is narrowed to `rehearsal`: the remaining steps change no file in `tools/kof2003/import_slot` and no program ROM patch.

_PT-BR: **Feito.** Editor e montagem leem o mesmo arquivo privado `private/color-edit/custom_palettes.json`; a cópia de trabalho foi migrada sem redigitar. **Para a Resolução:** o `custom_palettes.json` versionado saiu do rastreamento (`git rm`, sem reescrever histórico) e entrou no `.gitignore`, sem arquivo substituto. O arquivo tem só C e D do Guile: o dono descartou o C do Dhalsim antes deste ticket, então Dhalsim e Chun-Li usam as cores geradas, que o editor agora mostra. Toda pose parada dos três usa o slot 0 (offset `$10`), lido nas tabelas instaladas; a variante salva entra só nas cores 1–15 desse slot, com o bit escuro salvo, e índice zero, A/B, efeitos e os slots de outras poses ficam como estavam. Dados inválidos param a montagem antes de gravar e nomeiam lutador/variante. O candidato de ROMs `cand-colors` monta igual duas vezes (20/20) e difere do `cand-normals` só em 29 bytes, dentro de C e D do Guile; a conferência das paletas instaladas passa. **Falta no Windows:** compilar o player, rodar a conferência, a bateria e os testes do editor, comparar as cores no jogo em P1 e P2 e reapontar o atalho com `-Smoke`. Como código e ROMs estão prontos, o `touches:` ficou só com `rehearsal`._

### 2026-12-06 — Windows build, battery and shortcut done; owner's in-game check remains (claude)

- `build_cand.py` on Windows: two builds give 20/20 identical ROM hashes (`271-pd.bin` SHA-256 `264aab6ca3d1bd52f1b4d916900119dd5658c5c2ab5fbd8f1aa44e93d01feae3`), `installed_palettes` PASS (Guile C/D saved, everything else baseline, 29 program bytes differ, 0 outside the saved palettes), native player built with clang.
- First battery run failed on a full C: drive (0.28 GB free): 3 Route F normals tests and 46 of 279 replays crashed the player, and 4 editor tests hit `No space left on device`. A crashing replay passed when run alone on both `cand-colors` and `cand-normals`. After the owner freed space, the rerun is green: editor tests 38 passed, 1 skipped (Tk included); Route F normals 3/3; trio fault replay 279/279; Route F trio 9/9, idle replay and proofs, Selection grid and Order Select RGB vs approved Selection (0 px), intro captures vs `cand-normals` (0 px) from the first run.
- `Jogar-Ensaio.cmd` now launches `private\work\crop-adjuster-color-edit-01\Jogar-Ensaio.ps1` (`cand-colors`); `-Smoke` exits 0 and names `cand-colors`. Previous shortcut kept at `private/work/Jogar-Ensaio.cmd.bak-normals`.
- **How to test:** open `Jogar-Ensaio.cmd`, pick Guile with C and with D and compare with Color Edit, on P1 and P2; Dhalsim and Chun-Li C/D (generated colors) and A/B are controls. Remaining: criterion 5, the owner's visual check; then close.

_PT-BR: montagem, bateria e atalho feitos no Windows. A primeira bateria falhou por disco cheio; depois da faxina tudo passou. O atalho abre o `cand-colors`. Falta o dono conferir no jogo as cores C e D do Guile contra o Color Edit em P1 e P2 e fechar o ticket._

### 2026-12-06 — Publish Chun-Li's saved C and D palettes

The owner reported that Guile and Dhalsim were using their Color Edit palettes while Chun-Li was still showing her previous C/D colours. The approved `cand-run-palette-fix` used a snapshot of the already-published palettes to isolate the run-sprite fix. Comparison with the editor store showed three differing visible entries in Chun-Li C and five in D. Guile and Dhalsim matched the store.

The normal trio builder prepared `private/work/mugen-run-guile/cand-run-chunli-cd` from a snapshot of the current Color Edit store. Two builds produced 20 matching ROM hashes. Against `cand-run-palette-fix`, exactly 14 program bytes changed, all in Chun-Li's C/D slot 0. Program SHA-256 is `a1caa98273bfb8024bebb3f62e6cfe7c06213db8b7e200c07e1f3e48e935f956`. The native player loaded the new values at runtime. C and D matched the visible Standing Idle sprite and all six running poses on P1 and P2. The six trio run replays passed. Evidence is under `private/work/mugen-run-guile/chunli-cd-runtime-proof/`.

`Jogar-Ensaio.cmd` now opens `cand-run-chunli-cd`; `-Smoke` exits 0. Select Chun-Li with C or D, check Standing Idle, then tap forward twice and hold the second tap to check the run.

_PT-BR: O Ensaio integrado ainda usava a cópia das cores já publicadas para isolar a correção do sprite da corrida. Três entradas em C e cinco em D da Chun-Li diferiam do Color Edit. O candidato `cand-run-chunli-cd` foi montado duas vezes com uma cópia do arquivo atual do editor e produziu 20 hashes iguais. Só mudaram 14 bytes, todos nas paletas C e D da Chun-Li. O player confirmou repouso e as seis poses da corrida em P1 e P2. O atalho já abre esse candidato._

The owner reviewed the P1 and P2 captures of Standing Idle and the run and approved both saved variants on 2026-12-06.

_O dono conferiu as capturas de repouso e corrida em P1 e P2 e aprovou as duas variantes salvas em 06/12/2026._
