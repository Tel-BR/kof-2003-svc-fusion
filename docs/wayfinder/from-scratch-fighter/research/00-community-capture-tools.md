# Research 00 · Community mapping projects and MUGEN/IKEMEN tools for SVC Chaos capture

Researched 2026-11-21. Primary sources inspected directly from repository files (`peon2/fbneo-training-mode`), prior repo research (`docs/wayfinder/base-direction/research/02-existing-documentation.md`), and GitHub repository metadata. No game data is included.

## Summary (English)

1. **Best existing RAM mapping for SVC Chaos (`svc`):** **`peon2/fbneo-training-mode`** (`hitboxes/svc-hitboxes.lua` and `games/svc/svc.lua`) already maps the exact SVC work-RAM offsets we need for **hitboxes, hurtboxes, pushboxes, and child objects** — saving us from starting from scratch on Tickets 02 and 04:
   - Player objects: `0x10A100` (P1) and `0x10A380` (P2), stride `0x280`.
   - **16 generic/child objects** (projectiles, effects): `0x101000 + n * 0x280`, using the same object layout (`pos_x` at `+0x18`, `pos_y` at `+0x20`, `flipx` at `+0x31`).
   - **Collision boxes:** active bitmask at `+0x261` (bits 0–3), 4 collision boxes at `+0x262`, `+0x268`, `+0x26E`, `+0x274` (6 bytes each: `+0` box ID, `+1` signed X×2, `+2` signed Y×2, `+3` half-width, `+4` half-height), and pushbox at `+0x27A`.
   - Camera: `0x10B4CE` (X), `0x10B4D6` (Y), draw gate `0x10B4B7`.
   - Note: `svc-hitboxes.lua` explicitly warns that its box-ID → color table was copied from older KOF scripts and may have minor inaccuracies; we should verify box IDs against SVC behavior.
2. **KOF 2003 (`kof2003`) side:** `hitboxes/kof2003-hitboxes.lua` in the same repo already maps the KOF 2003 object pointer table (`0x107D1C`, 16 pointers), coordinates (`+0x24`, `+0x28`), active bitmask (`+0x4F`), pushbox (`+0xB8`), and 4 collision boxes (`+0xA0..+0xB2`), which lets us verify coordinate/origin conversions directly between both games.
3. **MUGEN / IKEMEN GO ecosystem:** There is **no automated ROM/emulator-to-fighter extractor** in the MUGEN/IKEMEN community.
   - MUGEN/IKEMEN creators extract sprites manually (via MAME `gfxsave`, WinKawaks/Nebula shot/tile rippers) and author `.air` (animations + `Clsn1`/`Clsn2` boxes), `.sff` (sprites), and `.cns`/`.cmd` (physics/states) inside **Fighter Factory** by visual inspection or side-by-side reference with Lua hitbox viewers.
   - Python/web tools found (`libmugen`, `leiftheden/mugen-tools`, `PopovEvgeniy/sffdecompiler`, `Eiton/mugen-air-generator`, `Eiton/Ikemen-GO-tool`) manipulate MUGEN formats (`.sff`/`.air`/`.snd`) or Ikemen explods; they do not read Neo Geo or emulator RAM.
   - Existing community MUGEN ports of SVC characters are hand-authored approximations, not exact RAM/ROM captures, so they cannot replace MAME RAM extraction for accurate physics, hitboxes, or frame data.
4. **What remains unmapped publicly (still requires our MAME research):**
   - Velocities, gravity, friction, and move impulses (Ticket 03).
   - Hit-stun, block-stun, knockdown, and juggle timers/states (Ticket 05).
   - Input buffers, charge timers, and cancel windows (Ticket 06).

---

## Resumo (PT-BR)

1. **Melhor mapeamento de RAM existente para o SVC Chaos (`svc`):** o **`peon2/fbneo-training-mode`** (`hitboxes/svc-hitboxes.lua` e `games/svc/svc.lua`) já mapeia os deslocamentos exatos na RAM do SVC para **hitboxes, hurtboxes, pushboxes e objetos filhos** — evitando que partamos do zero nos Tickets 02 e 04:
   - Objetos de lutador: `0x10A100` (P1) e `0x10A380` (P2), passo (`stride`) de `0x280`.
   - **16 objetos genéricos/filhos** (projéteis, efeitos): `0x101000 + n * 0x280`, com a mesma estrutura (`pos_x` em `+0x18`, `pos_y` em `+0x20`, `flipx` em `+0x31`).
   - **Caixas de colisão:** máscara de ativação em `+0x261` (bits 0–3), 4 caixas em `+0x262`, `+0x268`, `+0x26E`, `+0x274` (6 bytes cada: `+0` ID da caixa, `+1` X com sinal ×2, `+2` Y com sinal ×2, `+3` meia-largura, `+4` meia-altura) e pushbox em `+0x27A`.
   - Câmera: `0x10B4CE` (X), `0x10B4D6` (Y), gate de desenho `0x10B4B7`.
   - Observação: o próprio `svc-hitboxes.lua` avisa que sua tabela de `ID → tipo de caixa` foi copiada de scripts antigos de KOF e pode conter pequenas imprecisões; precisaremos validar os IDs no SVC.
2. **Lado do KOF 2003 (`kof2003`):** o `hitboxes/kof2003-hitboxes.lua` do mesmo repositório mapeia a tabela de ponteiros de objetos do KOF 2003 (`0x107D1C`, 16 ponteiros), coordenadas (`+0x24`, `+0x28`), máscara ativa (`+0x4F`), pushbox (`+0xB8`) e 4 caixas (`+0xA0..+0xB2`), o que permite comparar diretamente as origens de coordenadas entre os dois jogos.
3. **Ecossistema MUGEN / IKEMEN GO:** **não existe extrator automático** de emulador/ROM para arquivos de lutador na comunidade MUGEN/IKEMEN.
   - Os criadores extraem sprites manualmente (via `gfxsave` do MAME, rippers do WinKawaks/Nebula) e montam `.air` (animações e caixas `Clsn`), `.sff` e `.cns`/`.cmd` (física e estados) manualmente no **Fighter Factory**, olhando visualmente ou usando viewers Lua de hitbox lado a lado.
   - Bibliotecas encontradas (`libmugen`, `leiftheden/mugen-tools`, `PopovEvgeniy/sffdecompiler`, `Eiton/mugen-air-generator`, `Eiton/Ikemen-GO-tool`) servem para ler/editar formatos do próprio MUGEN/Ikemen, não para ler RAM do Neo Geo/MAME.
   - Personagens de SVC feitos para MUGEN pela comunidade são recriações manuais aproximadas, não capturas exatas da memória/ROM.
4. **O que não existe pronto na comunidade (precisa da nossa pesquisa no MAME):**
   - Velocidades, gravidade, atrito e impulsos (Ticket 03).
   - Timers e estados de hit-stun, block-stun, derrubada e juggle (Ticket 05).
   - Buffers de entrada, tempos de carga e janelas de cancelamento (Ticket 06).

---

## Sources

- `peon2/fbneo-training-mode` (`hitboxes/svc-hitboxes.lua`, `games/svc/svc.lua`, `hitboxes/kof2003-hitboxes.lua`): https://github.com/peon2/fbneo-training-mode
- `Jesuszilla/mame-rr-scripts` (`kof-hitboxes.lua`, KOF '94–2002 reference): https://github.com/Jesuszilla/mame-rr-scripts
- `dev-dem/kof-training-mode-FBNeo` (KOF '96–'97 reference): https://github.com/dev-dem/kof-training-mode-FBNeo
- Prior repo research: [02-existing-documentation.md](../../base-direction/tickets/02-existing-documentation.md)
- MUGEN/IKEMEN tooling checked: `libmugen`, `leiftheden/mugen-tools`, `PopovEvgeniy/sffdecompiler`, `Eiton/mugen-air-generator`, `Eiton/Ikemen-GO-tool`, `odabugs/kof-combo-hitboxes` (KOF '98 UMFE only).
