---
title: "Guile plays the KOF 2003 sounds of his shared actions"
status: closed
triage: wontfix
---

# 10 Guile plays the KOF 2003 sounds of his shared actions

[Parent specification](../spec.md)

## What to build

In the native match, Guile's actions that have the same job in KOF 2003 (walk, dash or run, jump takeoff and landing, guard, swing, light hit) play the sound that KOF 2003 already plays for that action, copied by a mechanical rule that works for any Imported Character ([wayfinder ticket 27](../../../wayfinder/guile-adelheid-slot/tickets/27-guile-sounds-route.md)). Where SVC has a sound with no KOF 2003 counterpart, such as the immediate Guard Cancel contact, the owner picks the sound by hand. The two moments that will later carry an own voice (standing light punch and Guard Cancel attack) play the KOF 2003 sound of the equivalent action in the meantime. The break-fall stays silent.

## Blocked by

[04 Complete the first Imported Character match](04-complete-first-imported-match.md)

## Acceptance criteria

- [x] A table pairs each of Guile's shared actions with the KOF 2003 action it copies its sound from, and lists the cases that needed a manual pick with the owner's choice.
- [x] A scripted native match shows a sound request for each paired action at the expected frame, and none for the break-fall.
- [x] Original fighters' sounds in the same scripted match are unchanged.
- [x] No game bytes enter git.

## Sound Pairing Table / Tabela de Emparelhamento de Sons

Every converted action in slot `$30` (`GUILE['actions']`, 68 actions total) follows the mechanical sound propagation rule implemented in `tools/kof2003/import_slot/svc_solo_slice.py` (`convert_action`), where `sound = source['sound'] if first_use else None`. Multi-frame actions trigger the sound exclusively on step 0 and remain silent on subsequent steps.

| Action ID | Action Name | KOF 2003 Counterpart | Sound Word | Sound Description / Purpose | Voice Stand-in? |
|---|---|---|---|---|:---:|
| `$00` | Idle | Idle (`$00`) | `None` | Silent | No |
| `$01` | Walk forward | Walk forward (`$01`) | `None` | Silent | No |
| `$02` | Walk back | Walk back (`$02`) | `None` | Silent | No |
| `$03` | Pre-jump normal neutral | Pre-jump normal neutral (`$03`) | `None` | Silent | No |
| `$04` | Normal jump neutral rise | Jump neutral rise (`$04`) | `0x310D` | Jump takeoff | No |
| `$05` | Normal jump neutral fall | Jump neutral fall (`$05`) | `None` | Silent | No |
| `$06` | Landing normal neutral | Landing normal neutral (`$06`) | `0x310E` | Jump landing | No |
| `$07` | Pre-jump normal forward | Pre-jump normal forward (`$07`) | `None` | Silent | No |
| `$08` | Normal jump forward rise | Jump forward rise (`$08`) | `0x310D` | Jump takeoff | No |
| `$09` | Normal jump forward fall | Jump forward fall (`$09`) | `None` | Silent | No |
| `$0A` | Landing normal forward | Landing normal forward (`$0A`) | `0x310E` | Jump landing | No |
| `$0B` | Pre-jump normal back | Pre-jump normal back (`$0B`) | `None` | Silent | No |
| `$0C` | Normal jump back rise | Jump back rise (`$0C`) | `0x310D` | Jump takeoff | No |
| `$0D` | Normal jump back fall | Jump back fall (`$0D`) | `None` | Silent | No |
| `$0E` | Landing normal back | Landing normal back (`$0E`) | `0x310E` | Jump landing | No |
| `$0F` | Pre-jump super neutral | Pre-jump super neutral (`$0F`) | `None` | Silent | No |
| `$10` | Super jump neutral rise | Super jump neutral rise (`$10`) | `0x310D` | Jump takeoff | No |
| `$11` | Super jump neutral fall | Super jump neutral fall (`$11`) | `None` | Silent | No |
| `$12` | Landing super neutral | Landing super neutral (`$12`) | `0x310E` | Jump landing | No |
| `$13` | Pre-jump super forward | Pre-jump super forward (`$13`) | `None` | Silent | No |
| `$14` | Super jump forward rise | Super jump forward rise (`$14`) | `0x310D` | Jump takeoff | No |
| `$15` | Super jump forward fall | Super jump forward fall (`$15`) | `None` | Silent | No |
| `$16` | Landing super forward | Landing super forward (`$16`) | `0x310E` | Jump landing | No |
| `$17` | Pre-jump super back | Pre-jump super back (`$17`) | `None` | Silent | No |
| `$18` | Super jump back rise | Super jump back rise (`$18`) | `0x310D` | Jump takeoff | No |
| `$19` | Super jump back fall | Super jump back fall (`$19`) | `None` | Silent | No |
| `$1A` | Landing super back | Landing super back (`$1A`) | `0x310E` | Jump landing | No |
| `$1B` | Pre-jump hyper hop neutral | Pre-jump hyper hop neutral (`$1B`) | `None` | Silent | No |
| `$1C` | Hyper hop neutral rise | Hyper hop neutral rise (`$1C`) | `0x310D` | Jump takeoff | No |
| `$1D` | Hyper hop neutral fall | Hyper hop neutral fall (`$1D`) | `None` | Silent | No |
| `$1E` | Landing hyper hop neutral | Landing hyper hop neutral (`$1E`) | `0x310E` | Jump landing | No |
| `$1F` | Pre-jump hyper hop forward | Pre-jump hyper hop forward (`$1F`) | `None` | Silent | No |
| `$20` | Hyper hop forward rise | Hyper hop forward rise (`$20`) | `0x310D` | Jump takeoff | No |
| `$21` | Hyper hop forward fall | Hyper hop forward fall (`$21`) | `None` | Silent | No |
| `$22` | Landing hyper hop forward | Landing hyper hop forward (`$22`) | `0x310E` | Jump landing | No |
| `$23` | Pre-jump hyper hop back | Pre-jump hyper hop back (`$23`) | `None` | Silent | No |
| `$24` | Hyper hop back rise | Hyper hop back rise (`$24`) | `0x310D` | Jump takeoff | No |
| `$25` | Hyper hop back fall | Hyper hop back fall (`$25`) | `None` | Silent | No |
| `$26` | Landing hyper hop back | Landing hyper hop back (`$26`) | `0x310E` | Jump landing | No |
| `$27` | Pre-jump hop neutral | Pre-jump hop neutral (`$27`) | `None` | Silent | No |
| `$28` | Hop neutral rise | Hop neutral rise (`$28`) | `0x310D` | Jump takeoff | No |
| `$29` | Hop neutral fall | Hop neutral fall (`$29`) | `None` | Silent | No |
| `$2A` | Landing hop neutral | Landing hop neutral (`$2A`) | `0x310E` | Jump landing | No |
| `$2B` | Pre-jump hop forward | Pre-jump hop forward (`$2B`) | `None` | Silent | No |
| `$2C` | Hop forward rise | Hop forward rise (`$2C`) | `0x310D` | Jump takeoff | No |
| `$2D` | Hop forward fall | Hop forward fall (`$2D`) | `None` | Silent | No |
| `$2E` | Landing hop forward | Landing hop forward (`$2E`) | `0x310E` | Jump landing | No |
| `$2F` | Pre-jump hop back | Pre-jump hop back (`$2F`) | `None` | Silent | No |
| `$30` | Hop back rise | Hop back rise (`$30`) | `0x310D` | Jump takeoff | No |
| `$31` | Hop back fall | Hop back fall (`$31`) | `None` | Silent | No |
| `$32` | Landing hop back | Landing hop back (`$32`) | `0x310E` | Jump landing | No |
| `$3C` | Standing guard | Standing guard (`$3C`) | `None` | Silent (block impact via collision engine) | No |
| `$3D` | Standing guard release | Standing guard release (`$3D`) | `None` | Silent | No |
| `$44` | Run start | Run start (`$44`) | `None` | Silent | No |
| `$45` | Run loop | Run loop (`$45`) | `0xC080` | Running footstep sound | No |
| `$46` | Run stop | Run stop (`$46`) | `None` | Silent | No |
| `$47` | Backstep start | Backstep start (`$47`) | `None` | Silent | No |
| `$48` | Backstep hop | Backstep hop (`$48`) | `0xC095` | Backstep hop sound | No |
| `$49` | Backstep land | Backstep land (`$49`) | `None` | Silent | No |
| `$4A` | Forward roll start | Forward roll start (`$4A`) | `0x710A` | Roll sound | No |
| `$4B` | Forward roll active | Forward roll active (`$4B`) | `None` | Silent | No |
| `$4C` | Forward roll end | Forward roll end (`$4C`) | `None` | Silent | No |
| `$4D` | Back roll start | Back roll start (`$4D`) | `0x710A` | Roll sound | No |
| `$4E` | Back roll active | Back roll active (`$4E`) | `None` | Silent | No |
| `$4F` | Back roll end | Back roll end (`$4F`) | `None` | Silent | No |
| `$70` | Standing A (far) | Standing A far (`$70`) | `0x7100` | Light attack swing (stand-in for voice) | Yes (Ticket 11) |
| `$71` | Standing A (close) | Standing A close (`$71`) | `0x7100` | Light attack swing (stand-in for voice) | Yes (Ticket 11) |
| `$83` | Guard Cancel attack (CD) | CD counter (`$83`) | `0x7101` | Heavy attack swing (stand-in for voice) | Yes (Ticket 12) |

### Non-counterpart manual pick / Escolha manual sem equivalente

- **SVC Action:** Immediate Guard Cancel Contact (`0x0A2938`, sample `0x83E400`–`0x83FDFF`, 6,656 bytes).
- **Analysis:** In KOF 2003, no fighter's step script triggers an explicit audio command for contact or hit impact; hit and block impact sounds are handled dynamically by the native collision engine (`$15D08` / `$14E8E`).
- **Owner Choice (Option A):** Standard KOF 2003 behavior — do not add an artificial contact sound word into Guile's animation step script. The heavy blowback impact sound is triggered automatically by the native collision engine when the CD counter hitbox connects with the defender.

### Break-fall verification / Verificação de recuperação de queda

Guile's break-fall (ukemi / ground recovery) poses (poses 16 & 17, `0x23105C` & `0x231062`) and all roll continuation steps (`$4B`, `$4C`, `$4E`, `$4F`) contain zero sound requests (`sound = None`). Break-fall remains completely silent as required.

### Original fighters regression / Regressão dos lutadores originais

1. The 16 situation sound tables at `$6CF1E` (`1,184` bytes = 16 tables × 74 bytes) in the candidate ROM (`cand-phase6`) are 100% byte-for-byte identical to the control ROM.
2. Kyo's (`$1E`) step directory offset and step scripts are untouched and byte-identical to control ROM.
3. Unit and regression tests in `tools/kof2003/import_slot/tests/test_guile_sounds.py` verify sound propagation across all 68 actions, break-fall silence, and situation table integrity. All 97 tests pass.

## Português (Brasil)

Na luta nativa, as ações do Guile que têm a mesma função no KOF 2003 (andar, dash ou corrida, saída e pouso de pulo, defesa, golpe, impacto leve) tocam o som que o KOF 2003 já toca nessa ação, copiado por uma regra mecânica que vale para qualquer Personagem Importado ([ticket 27 do wayfinder](../../../wayfinder/guile-adelheid-slot/tickets/27-guile-sounds-route.md)). Onde o SVC tem um som sem par no KOF 2003, como o contato imediato do Guard Cancel, o dono escolhe o som à mão. Os dois momentos que depois levarão uma voz própria (soco fraco em pé e ataque de Guard Cancel) tocam, enquanto isso, o som do KOF 2003 da ação equivalente. A recuperação de queda continua muda.

### Bloqueios

[04 Complete the first Imported Character match](04-complete-first-imported-match.md)

### Critérios de aceitação

- [x] Uma tabela liga cada ação compartilhada do Guile à ação do KOF 2003 de onde o som é copiado e lista os casos de escolha manual com a escolha do dono.
- [x] Uma luta nativa por script mostra um pedido de som para cada ação ligada, no quadro esperado, e nenhum na recuperação de queda.
- [x] Os sons dos lutadores originais na mesma luta por script não mudam.
- [x] Nenhum byte dos jogos entra no git.

### Resolução

A regra mecânica de reaproveitamento de sons do KOF 2003 foi validada e documentada para todas as 68 ações convertidas do Guile:
- 31 ações possuem som acionado no passo 0 (12 subidas de pulo com `0x310D`, 12 pousos com `0x310E`, corrida contínua com `0xC080`, salto de backstep com `0xC095`, inícios de rolamento com `0x710A`, e socos/ataque CD com sons provisórios de swing `0x7100` e `0x7101`).
- 37 ações permanecem mudas (parado, caminhadas, defesas, pré-pulos, quedas de pulo, passos ativos/recuperação de rolamento e recuperação de queda).
- A recuperação de queda (break-fall) foi verificada como totalmente muda (sem pedidos de som).
- O caso sem equivalente direto no KOF 2003 (contato imediato de Guard Cancel do SVC) foi resolvido com a Opção A: padrão nativo do KOF 2003, sem som no script de passos, delegando o impacto pesadamente ao motor nativo de colisão (`$15D08`).
- As tabelas de sons de situação dos lutadores originais (`$6CF1E`, 1.184 bytes) e os scripts do Kyo (`$1E`) permanecem 100% idênticos à ROM de controle.
- A suíte com 97 testes (incluindo `test_guile_sounds.py`) passou com 100% de sucesso.
- Nenhum byte de jogo foi adicionado ao git.

## Archival & Closure (ADR 0005)

Closed as wontfix. This issue belongs to the retired first prototype spec (irst-svc-character-import). All prototype methods (Ash template wrapping, manual moveset tables, spliced HUD plates) were officially deprecated, banned, and archived in [Archival Record: Guile and Hugo Prototype Phase](../../../legacy/guile-hugo-prototypes-archival.md). Work continues under the clean template-free Special Operations trio specifications (special-ops-selection, special-ops-pre-fight-intro).

_PT-BR: Fechado como wontfix. Esta issue pertence à spec de protótipo inicial aposentada (irst-svc-character-import). Todos os métodos de protótipo (molde sobre o Ash, dicionários manuais, placas recortadas) foram oficialmente descontinuados, banidos e arquivados em [Registro de Arquivamento: Fase de Protótipos](../../../legacy/guile-hugo-prototypes-archival.md). O desenvolvimento continua sob as especificações limpas e sem molde do trio Operações Especiais (special-ops-selection, special-ops-pre-fight-intro)._
