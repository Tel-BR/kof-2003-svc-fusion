---
id: "12"
title: "Decide the release test gate"
label: wayfinder:grilling
mode: HITL
status: open
assignee:
blocked_by: ["11", "14"]
research:
---

# 12 Decide the release test gate

## Question

Which tests must pass for `v0.1.0-preview`, where do they run, and what does a skip mean? The owner decided that "the tests in the release scope pass, and the four sound failures are triaged first" and that the editors' tests stay out ([assessment](../../../release/first-release-assessment.md)). Start from [Inventory the tests by what input they need](11-inventory-tests-by-input-need.md) and from the verdict of [Triage the four failing sound tests](14-triage-sound-test-failures.md).

Put each choice to the owner with its causes and consequences in plain language:

- **Two groups, two moments.** Tests with synthetic inputs run on any machine (including before the user's files exist); tests that need the user's files run at the end of the Preparer, once decryption has produced them. The cost is a Preparer that ends with a test step; the gain is that a skip on a clean machine can no longer hide a gap.
- **What a skip means on release day.** A skip in the release scope counts as a failure, or is allowed with a stated reason. State which.
- **The tests that need a private candidate build.** Rewrite them to build their own, drop them from the release scope, or list them as known limits.
- **Each of the four sound failures,** by cause: fix the test, fix the code, or list as a known limit, with what the README then says.
- **The native MVS control** (6,000 frames, zero state divergences): part of the gate, and when it runs.

Record the decision; the split implementation goes to `/to-spec`.

### Português (Brasil)

Quais testes precisam passar na `v0.1.0-preview`, onde rodam e o que significa um skip? O dono decidiu que "os testes do escopo do release passam, e as quatro falhas de som são triadas antes" e que os testes dos editores ficam de fora ([avaliação](../../../release/first-release-assessment.md)). Partir de [Inventory the tests by what input they need](11-inventory-tests-by-input-need.md) e do veredito de [Triage the four failing sound tests](14-triage-sound-test-failures.md).

Pôr cada escolha ao dono com causas e consequências em linguagem simples:

- **Dois grupos, dois momentos.** Os testes com entradas sintéticas rodam em qualquer máquina (inclusive antes de os arquivos do usuário existirem); os que precisam dos arquivos do usuário rodam no fim do preparador, depois que a decifragem os produziu. O custo é um preparador que termina com uma etapa de testes; o ganho é que um skip numa máquina limpa deixa de esconder uma lacuna.
- **O que um skip significa no dia do release.** Um skip no escopo do release conta como falha, ou é permitido com motivo declarado. Dizer qual.
- **Os testes que exigem um build candidato privado.** Reescrevê-los para montarem o próprio build, tirá-los do escopo do release ou listá-los como limites conhecidos.
- **Cada uma das quatro falhas de som,** conforme a causa: corrigir o teste, corrigir o código ou listar como limite conhecido, e o que o README diz então.
- **O controle MVS nativo** (6.000 quadros, zero divergências de estado): parte do critério, e quando roda.

Registrar a decisão; a implementação da divisão vai para o `/to-spec`.
