# Casos de Teste — Partição de Equivalência e Análise do Valor Limite

Documentação elaborada **a partir da especificação**, antes do código (TDD). Cada caso tem um identificador `CTxx` que aparece no nome/ID do teste automatizado, o que permite rastrear cada linha desta tabela até o teste correspondente (`pytest -v` mostra os IDs).

## Premissas adotadas

Onde a especificação é omissa, foram adotadas estas interpretações:

1. `livros_atuais` deve ser inteiro ≥ 0, e `livros_solicitados`, inteiro ≥ 1 (pedir 0 livros não é um empréstimo). Valores `bool` são recusados, mesmo sendo subclasse de `int` em Python.
2. A validação das entradas acontece **antes** das regras de negócio: entrada inválida → `ValueError`, mesmo que o usuário também tenha pendência.
3. Pendência é verificada **antes** do limite: se as duas regras forem violadas, o motivo informado é a pendência.
4. O perfil não altera o valor da multa, mas precisa ser válido.
5. A multa é um `Decimal` com exatamente 2 casas decimais (valor monetário).

## 1. Partição de Equivalência

### RF01 — `validar_emprestimo(perfil, livros_atuais, livros_solicitados, possui_pendencia)`

| Entrada | Classes válidas | Classes inválidas | Resultado da classe inválida |
|---|---|---|---|
| `perfil` | **V1** GRADUACAO (limite 3, prazo 15) · **V2** POS_GRADUACAO (limite 5, prazo 30) · **V3** PROFESSOR (limite 10, prazo 45) | **I1** nulo · **I2** desconhecido (texto, número) | `ValueError` |
| `livros_atuais` | **V4** inteiro ≥ 0 | **I3** negativo · **I4** não inteiro (float, texto, nulo, bool) | `ValueError` |
| `livros_solicitados` | **V5** inteiro ≥ 1 | **I5** zero ou negativo · **I6** não inteiro (float, texto, nulo, bool) | `ValueError` |
| `atuais + solicitados` | **V6** soma ≤ limite do perfil → retorna o prazo | **I7** soma > limite do perfil | `RegraNegocioException` |
| `possui_pendencia` | **V7** `False` | **I8** `True` | `RegraNegocioException` |

### RF02 — `calcular_multa(dias_atraso, perfil)`

| Entrada | Classes válidas | Classes inválidas | Resultado da classe inválida |
|---|---|---|---|
| `dias_atraso` | **V8** 0–3 → R$ 0,00 · **V9** 4–10 → R$ 2,50 × d · **V10** 11–34 → R$ 25,00 + R$ 5,00 × (d − 10) · **V11** ≥ 35 → R$ 150,00 (teto) | **I9** negativo · **I10** não inteiro (float, texto, nulo, bool) | `ValueError` |
| `perfil` | **V12** qualquer um dos 3 perfis (mesmo valor) | **I11** nulo ou desconhecido | `ValueError` |

## 2. Análise do Valor Limite (BVA)

O ponto exato do teto: 25,00 + 5,00 × (d − 10) = 150,00 ⇒ **d = 35 dias**.

| Fronteira | Abaixo / no limite | Acima do limite | Casos |
|---|---|---|---|
| Limite Graduação (3) | soma 3 → 15 dias | soma 4 → recusado | CT02, CT03 · CT08, CT09 |
| Limite Pós-Graduação (5) | soma 5 → 30 dias | soma 6 → recusado | CT05 · CT10 |
| Limite Professor (10) | soma 10 → 45 dias | soma 11 → recusado | CT07 · CT11, CT12 |
| Mínimo de `livros_atuais` | 0 → aceito | −1 → `ValueError` | CT01 · CT21 |
| Mínimo de `livros_solicitados` | 1 → aceito | 0 → `ValueError` | CT01 · CT27 |
| Mínimo de dias | 0 → R$ 0,00 | −1 → `ValueError` | CT34 · CT49 |
| Fim da tolerância | 3 → R$ 0,00 | 4 → R$ 10,00 | CT36 · CT37 |
| Fim da 1ª faixa | 10 → R$ 25,00 | 11 → R$ 30,00 | CT39 · CT40 |
| Teto | 34 → R$ 145,00 · 35 → R$ 150,00 | 36 → R$ 150,00 | CT45 · CT46 · CT47 |

## 3. Lista completa de casos de teste

### RF01 — Elegibilidade e prazo

| ID | Classe / fronteira | Entrada (perfil, atuais, solicitados, pendência) | Resultado esperado |
|---|---|---|---|
| CT01 | V1, V4, V5, V6, V7 | GRADUACAO, 0, 1, False | 15 dias |
| CT02 | BVA limite 3 | GRADUACAO, 2, 1, False | 15 dias |
| CT03 | BVA limite 3 | GRADUACAO, 0, 3, False | 15 dias |
| CT04 | V2 | POS_GRADUACAO, 0, 1, False | 30 dias |
| CT05 | BVA limite 5 | POS_GRADUACAO, 4, 1, False | 30 dias |
| CT06 | V3 | PROFESSOR, 0, 1, False | 45 dias |
| CT07 | BVA limite 10 | PROFESSOR, 9, 1, False | 45 dias |
| CT08 | I7, BVA | GRADUACAO, 3, 1, False | `RegraNegocioException` (limite) |
| CT09 | I7, BVA | GRADUACAO, 0, 4, False | `RegraNegocioException` (limite) |
| CT10 | I7, BVA | POS_GRADUACAO, 5, 1, False | `RegraNegocioException` (limite) |
| CT11 | I7, BVA | PROFESSOR, 10, 1, False | `RegraNegocioException` (limite) |
| CT12 | I7 | PROFESSOR, 5, 6, False | `RegraNegocioException` (limite) |
| CT13–CT15 | I8 | cada perfil, 0, 1, True | `RegraNegocioException` (pendência) |
| CT16 | I7 + I8 | GRADUACAO, 3, 5, True | `RegraNegocioException` (pendência, não limite) |
| CT17–CT20 | I1, I2 | None, "ALUNO", "GRADUACAO", 1 | `ValueError` |
| CT21–CT26 | I3, I4 | atuais = −1, −10, 1.5, "2", None, True | `ValueError` |
| CT27–CT32 | I5, I6 | solicitados = 0, −1, 2.0, "1", None, False | `ValueError` |
| CT33 | I1 + I8 | None, 0, 1, True | `ValueError` (entrada tem prioridade) |

### RF02 — Multa

| ID | Classe / fronteira | Dias | Resultado esperado |
|---|---|---|---|
| CT34 | V8, BVA | 0 | R$ 0,00 |
| CT35 | V8 | 1 | R$ 0,00 |
| CT36 | V8, BVA | 3 | R$ 0,00 |
| CT37 | V9, BVA | 4 | R$ 10,00 |
| CT38 | V9 | 7 | R$ 17,50 |
| CT39 | V9, BVA | 10 | R$ 25,00 |
| CT40 | V10, BVA | 11 | R$ 30,00 |
| CT41 | V10 | 20 | R$ 75,00 |
| CT42–CT44 | V12 | 11 (cada perfil) | R$ 30,00 |
| CT45 | V10, BVA | 34 | R$ 145,00 |
| CT46 | V11, BVA | 35 | R$ 150,00 |
| CT47 | V11, BVA | 36 | R$ 150,00 |
| CT48 | V11 | 365 | R$ 150,00 |
| CT49–CT54 | I9, I10 | −1, −30, 2.5, "5", None, True | `ValueError` |
| CT55–CT57 | I11 | perfil None, "PROFESSOR", 0 | `ValueError` |
| CT58 | — | 0, 3, 4, 10, 11, 34, 35, 36, 365 | `Decimal` com 2 casas (criado após o mutante M3) |

### Casos adicionais (além do mínimo pedido)

| ID | Tipo | Propriedade verificada |
|---|---|---|
| CT59 | Propriedade (Hypothesis) | 0 ≤ multa ≤ 150 para qualquer dia de 0 a 10.000 |
| CT60 | Propriedade (Hypothesis) | a multa nunca diminui quando o atraso aumenta |
| CT61 | Propriedade (Hypothesis) | a multa sempre tem 2 casas e é múltipla de R$ 0,50 |
| CT62 | Propriedade (Hypothesis) | a multa é igual para os 3 perfis |
| CT63 | Propriedade (Hypothesis) | empréstimo aceito **se e somente se** atuais + solicitados ≤ limite |
| CT64–CT69 | Mensagem exata | texto de cada exceção (criados após a mutação automática) |

**Total:** 77 execuções de teste (os testes parametrizados contam uma vez por caso), todas passando.
