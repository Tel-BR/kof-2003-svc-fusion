---
id: "09"
title: "Where the trio's sounds live now that Route B holds only 269 safe pages"
label: wayfinder:grilling
mode: HITL
status: closed
assignee: "antigravity"
blocked_by: []
---

# 09 Where the trio's sounds live now that Route B holds only 269 safe pages

## Question

The carried decision was Route B: reclaim the KOF 2003 V pages no descriptor points to. Research 05 found a tenth M1 sample table that plays 6,172 of those 6,441 pages; only 269 pages (7 runs, one of them the tail already holding Guile's two attack voices) are safe, and only under an unproven condition. Research 06 says the trio needs 2,360 pages, 97 of the 111 free rows and 105 of the 1,093 free positions. Where do the trio's sounds go now, and what is cut, shared or deferred per Import Stage? Options to weigh with the owner: grow the V ROM (and what that costs the port), sacrifice some of the 229 group-8 sounds once they are identified, silence or share voices stage by stage, or route sound natively in C. Also settles the fog item on Guile's two attack voices already in the tail.

_PT-BR:_

## Pergunta

A decisão herdada era a Rota B: reaproveitar as páginas da V do KOF 2003 sem descritor. A pesquisa 05 achou uma décima tabela do M1 que toca 6.172 dessas 6.441 páginas; só 269 páginas (7 trechos, um deles a cauda que já guarda as duas vozes de ataque do Guile) são seguras, e ainda sob uma condição não provada. A pesquisa 06 diz que o trio precisa de 2.360 páginas, 97 das 111 linhas livres e 105 das 1.093 posições. Onde ficam os sons do trio agora, e o que se corta, compartilha ou adia em cada etapa? Opções a pesar com o dono: aumentar a ROM V (e o custo disso no port), sacrificar parte dos 229 sons do grupo 8 depois de identificá-los, silenciar ou compartilhar vozes etapa a etapa, ou tocar o som nativamente em C. Também resolve o item da névoa sobre as duas vozes de ataque do Guile na cauda.

## Resolution

Owner decisions (2026-12-01), formalised in [ADR 0008](../../../adr/0008-native-audio-route-for-imported-fighters.md):

- **Audio route:** Adopt **Route F (Native Audio Route in C)** in the native PC player for all Imported Characters (the Special Operations trio, the Shotos in Round 2, and all future rounds). This removes the 16 MiB V ROM ceiling, the 111-row M1 descriptor ceiling, and Z80/NMI argument-byte restrictions without touching KOF 2003's original audio. Route F is removed from the map's `Out of scope` (Route E remains out of scope).
- **Schedule:** Specify and build Route F **now**, tracked by [ticket 15](15-native-audio-route-f.md) (`Define the Native Audio Route (Route F) and trio intro migration, ready for /to-spec`), before any combat stage that carries fighter-specific sounds (Standing Idle in [ticket 14](14-idle-stance-stage.md) has zero fighter-specific sounds in SVC and proceeded in parallel).
- **Migration of the 3 intro voices:** Once Route F is ready, migrate Guile's (+10), Dhalsim's (+8, restored as a single unsplit 71-page sample) and Chun-Li's (+9) round-intro voices from Route B to Route F and remove the Route B V/M1 patches from the trio build, leaving KOF 2003's V ROM and M1 100% stock and eliminating Condition S exposure.
- **Per-stage scope (shared vs. own):** Shared combat effects (footsteps, jumps, guard, standard swings/impacts, menus, announcer) remain on KOF 2003's stock YM2610 path. **100% of each fighter's own sounds** (voices and fighter-specific effects) play through Route F with no per-stage cuts or deferrals — excluding only what is already silent in SVC (break-fall ground recovery) and the 11 untriggered ranges unless a trigger appears during combat stages.
- **Guile's two legacy tail voices (`$FFC000`–`$FFCF00`):** Officially archived as historical records of the superseded first import (`first-svc-character-import`); the 64-page V tail is unused in the clean trio build and marked retired in the [sound ledger](../../../specs/first-svc-character-import/sound-ledger.md).
- **Privacy boundary:** No audio data enters git; Route F reads strictly from the owner's local SVC dump under `private/`.

_PT-BR:_

## Resolução

Decisões do dono (01/12/2026), formalizadas na [ADR 0008](../../../adr/0008-native-audio-route-for-imported-fighters.md):

- **Rota de áudio:** Adotar a **Rota F (Caminho de Áudio Nativo em C)** no player nativo de PC para todos os Personagens Importados (trio Operações Especiais, Shotos na Rodada 2 e rodadas futuras). Isso elimina os limites de 16 MiB da V ROM, de 111 linhas da M1 e de bytes de argumento da NMI do Z80 sem tocar no áudio original do KOF 2003. A Rota F sai de *Out of scope* no mapa (a Rota E permanece fora).
- **Cronograma:** Especificar e construir a Rota F **agora mesmo**, acompanhada pelo [ticket 15](15-native-audio-route-f.md) (`Define the Native Audio Route (Route F) and trio intro migration, ready for /to-spec`), antes de qualquer etapa de combate com sons próprios (a Postura Parada no [ticket 14](14-idle-stance-stage.md) tem zero sons próprios no SVC e avançou em paralelo).
- **Migração das 3 vozes de intro:** Assim que a Rota F estiver pronta, migrar as vozes de início de round do Guile (+10), do Dhalsim (+8, restaurada como amostra única de 71 páginas sem divisão) e da Chun-Li (+9) da Rota B para a Rota F e remover os patches de V/M1 da Rota B do build do trio, deixando a V ROM e a M1 do KOF 2003 100% originais e eliminando a exposição à Condição S.
- **Escopo por etapa (compartilhado vs. próprio):** Efeitos compartilhados de combate (passos, pulos, defesa, impactos padrão, menus, narrador) continuam no caminho original do YM2610 do KOF 2003. **100% dos sons próprios de cada lutador** (vozes e efeitos exclusivos) entram pela Rota F sem cortes nem adiamentos por etapa — ficando de fora apenas o que já é mudo no SVC (queda segura) e os 11 trechos sem gatilho caso não tenham uso nas etapas de combate.
- **Duas vozes antigas do Guile na cauda (`$FFC000`–`$FFCF00`):** Arquivadas oficialmente como registro histórico do primeiro protótipo superado (`first-svc-character-import`); a cauda de 64 páginas não é usada no build limpo do trio e fica marcada como aposentada no [livro-caixa de sons](../../../specs/first-svc-character-import/sound-ledger.md).
- **Regra de privacidade:** Nenhum dado de áudio entra no git; a Rota F lê estritamente do dump local do SVC do dono em `private/`.
