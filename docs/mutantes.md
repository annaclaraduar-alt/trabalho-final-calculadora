# Análise de Mutantes

A análise foi feita de duas formas: **manual**, com os 3 mutantes pedidos no enunciado, e **automática**, com a ferramenta `mutmut`, que gera todos os mutantes possíveis do código.

## 1. Mutantes manuais (exigidos no enunciado)

**Procedimento:** cada mutante foi inserido à mão em `src/calculadora_emprestimo.py` (versão anterior à refatoração), **um por vez**. A suíte foi executada com `pytest -q` e, em seguida, a mutação foi revertida com `git checkout -- src/calculadora_emprestimo.py`.

| ID | Tipo de mutação | Código original | Código mutante | Resultado | Testes que detectaram / ajuste na suíte |
|---|---|---|---|---|---|
| M1 | Operador relacional (`<=` → `<`) | `if diasAtraso <= 3:` | `if diasAtraso < 3:` | **Morto** (1 falha de 54) | CT36: com 3 dias de atraso esperava R$ 0,00 e recebeu R$ 7,50. |
| M2 | Constante financeira (R$ 5,00 → R$ 4,00) | `Decimal("5.00") * (diasAtraso - 10)` | `Decimal("4.00") * (diasAtraso - 10)` | **Morto** (8 falhas de 54) | CT40, CT41, CT42–CT44, CT45–CT47 |
| M3 | Constante (escala do teto) | `multa = Decimal("150.00")` | `multa = Decimal("150")` | **Sobrevivente** (54 de 54 passaram) | As asserções usavam `==`, e em `Decimal` vale `150 == 150.00`. **Ajuste:** criado o CT58, que exige exatamente 2 casas decimais em toda multa. Após o ajuste: **Morto** (2 falhas de 63). |

**Por que o M3 importa:** com o mutante, a multa máxima seria exibida como "R$ 150" em vez de "R$ 150,00", e um sistema que formata ou soma centavos poderia se comportar diferente. A suíte tinha 100% de cobertura de linhas e mesmo assim não percebia a diferença: o código era executado, mas a propriedade "valor monetário com 2 casas" não era verificada.

Todas as mutações foram revertidas ao final.

Evidências: `evidencias/mutantes/mut_M1.txt`, `mut_M2.txt`, `mut_M3.txt` e `mut_M3_depois.txt`; prints em `prints/mut_*.png`.

## 2. Mutação automática com mutmut (extra)

Para ir além dos 3 mutantes manuais, foi usada a ferramenta **mutmut**. Ela gera automaticamente todos os mutantes do código final (troca operadores, constantes, textos e condições) e roda a suíte contra cada um.

```bash
mutmut run
mutmut results
```

| Rodada | Mutantes gerados | Mortos | Sobreviventes | Escore de mutação |
|---|---|---|---|---|
| Antes dos testes CT64–CT69 | 68 | 60 | 8 | **88,2%** |
| Depois dos testes CT64–CT69 | 68 | 68 | 0 | **100%** |

**Os 8 sobreviventes** mudavam apenas o texto das mensagens de erro, por exemplo `"Quantidade de livros atuais"` → `"quantidade de livros atuais"` ou `"XXQuantidade...XX"`. Nenhum deles alterava valores ou decisões, mas a mensagem é a parte da regra que o usuário vê. Por isso foram criados os testes **CT64–CT69**, que verificam a mensagem exata de cada exceção, e todos os mutantes passaram a ser mortos.

Evidências: `evidencias/mutantes/mutmut_antes.txt` (inclui o diff de cada sobrevivente) e `evidencias/mutantes/mutmut_depois.txt`.
