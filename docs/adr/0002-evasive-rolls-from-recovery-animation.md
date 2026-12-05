# Imported SVC fighters use their own poses for KOF 2003 evasive rolls

SVC Chaos has no evasive roll, because A+B is a throw there. KOF 2003 uses A+B for its evasive rolls, including the roll performed as a Guard Cancel while blocking. Both games have a knockdown recovery roll, triggered by A+B before landing, and the owner reports that it looks very close to KOF 2003's backward roll and differs mainly in travel distance. He checked that every SVC fighter has it, Earthquake included. [Guile research](../specs/first-svc-character-import/research-guile-svc.md)

An Imported Character uses their SVC fall recovery as the first visual reference. In the default adaptation, the backward evasion plays that animation in order and the forward evasion plays it in reverse. On 2026-12-05 the owner approved choosing the source per fighter and direction. When the recovery does not read clearly as a grounded roll, the corresponding directional jump may supply the rotation. Record the selected poses after reviewing the entry, turn and return to stance close to the ground. Dhalsim is the first comparison, because his SVC fall recovery fades and disappears and his directional jumps contain complete rotations. [Pose study](../specs/special-ops-basic-combat/issues/04-air-movement-with-collision-boxes.md#2026-12-05--visual-candidates-for-individual-evasions)

Guard Cancel evasion uses the same visual choice. KOF 2003 supplies the travel distance in each direction, duration, invulnerable and vulnerable frames, collision rules and Guard Cancel cost. Retime the chosen frames to that duration using the fighter's existing SVC poses.

This keeps imported fighters on equal terms with the base roster and avoids per-fighter art work. It is one of the system adaptations to record as reusable work under [ADR 0001](0001-kof-2003-base-for-first-import.md).

## Personagens importados do SVC usam suas próprias poses nas esquivas do KOF 2003

O SVC Chaos não tem esquiva, porque A+B é arremesso nele. O KOF 2003 usa A+B para as esquivas, incluindo a esquiva feita como Guard Cancel durante a defesa. Os dois jogos têm a recuperação de queda, acionada com A+B antes de tocar o chão. Segundo o dono, ela é muito parecida com a esquiva para trás do KOF 2003 e difere principalmente no deslocamento. Ele conferiu que todos os lutadores do SVC a possuem, inclusive o Earthquake. [Pesquisa do Guile](../specs/first-svc-character-import/research-guile-svc.md)

A recuperação de queda do próprio lutador no SVC é a primeira referência visual. Pela adaptação padrão, a esquiva para trás toca essa animação em ordem e a esquiva para frente toca em ordem inversa. Em 05/12/2026, o dono aprovou escolher a fonte por lutador e por direção. Quando a recuperação não ficar legível como uma cambalhota rente ao chão, o pulo na direção correspondente pode fornecer o giro. Registre as poses escolhidas depois de conferir a entrada, a rotação e a volta à postura junto ao chão. Dhalsim é a primeira comparação, pois desaparece na recuperação de queda e tem um giro completo nos dois pulos direcionais. [Estudo das poses](../specs/special-ops-basic-combat/issues/04-air-movement-with-collision-boxes.md#2026-12-05--visual-candidates-for-individual-evasions)

A esquiva de Guard Cancel usa a mesma escolha visual. O KOF 2003 define o deslocamento em cada direção, a duração, os quadros de invencibilidade e vulnerabilidade, a colisão e o custo do Guard Cancel. A sequência escolhida usa as poses existentes do lutador no SVC com os tempos ajustados à duração do KOF 2003.

Assim os importados ficam em pé de igualdade com o elenco original, sem trabalho de arte por lutador. É uma das adaptações de sistema a registrar como trabalho reaproveitável, conforme a [ADR 0001](0001-kof-2003-base-for-first-import.md).
