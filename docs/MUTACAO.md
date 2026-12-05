# Análise de Mutantes (manual)

Cada mutante foi inserido **um por vez** em `src/calculadora_emprestimo.py` (versão anterior à refatoração), a suíte foi executada e o código foi revertido com `git checkout -- src/calculadora_emprestimo.py`. Saídas completas em `docs/evidencias/mut_*.txt`.

| ID | Tipo de mutação | Código original | Código mutante | Resultado | Testes que mataram / ajuste na suíte |
|----|-----------------|-----------------|----------------|-----------|---------------------------------------|
| M1 | Operador relacional (`<=` → `<`) | `if diasAtraso <= 3:` | `if diasAtraso < 3:` | **Morto** (1 falha / 54) | `test_calcular_multa_por_faixa_de_atraso[3]` — valor-limite 3 dias esperava R$0,00 e recebeu R$7,50 |
| M2 | Constante financeira (R$5,00 → R$4,00) | `Decimal("5.00") * (diasAtraso - 10)` | `Decimal("4.00") * (diasAtraso - 10)` | **Morto** (8 falhas / 54) | Testes de 11, 20, 34, 35 e 36 dias e os 3 de "multa independe do perfil" |
| M3 | Constante (escala monetária do teto) | `multa = Decimal("150.00")` | `multa = Decimal("150")` | **Sobrevivente** (54/54 passaram) | Os testes comparavam com `==`, e `Decimal("150") == Decimal("150.00")`. **Ajuste:** criado `test_multa_sempre_retorna_valor_com_duas_casas_decimais` (verifica `exponent == -2`). Reexecutado: **Morto** (2 falhas / 63) |

Todas as mutações foram revertidas; a versão final passa em 63/63 testes.
