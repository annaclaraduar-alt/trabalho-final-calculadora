# CalculadoraEmprestimo — Biblioteca Universitária

![Testes e qualidade](https://github.com/annaclaraduar-alt/trabalho-final-calculadora/actions/workflows/testes.yml/badge.svg)

Trabalho Final de **Testes Automatizados**, do curso de Engenharia de Software.
Autora: **Anna Clara Duarte Santos** · Professora: Vanessa Marques Alves da Silva Lima

Módulo de regras de negócio de uma biblioteca universitária, desenvolvido com **TDD**:

- **RF01:** elegibilidade e prazo de empréstimo por perfil (Graduação, Pós-Graduação, Professor), com bloqueio por pendência e por limite de livros.
- **RF02:** cálculo de multa por atraso (tolerância de 3 dias, R$ 2,50 por dia, R$ 5,00 por dia excedente e teto de R$ 150,00).

## Resultados

| Item | Resultado |
|---|---|
| Testes | **77 passando** (CT01–CT69, incluindo 5 testes de propriedade com Hypothesis) |
| Cobertura de linhas / ramos | **100% / 100%** (meta: ≥ 90% de ramos) |
| Mutantes manuais | M1 e M2 mortos; M3 sobreviveu → teste CT58 criado → morto |
| Mutação automática (mutmut) | 60/68 (88,2%) → **68/68 (100%)** após os testes CT64–CT69 |
| pylint | 5,10 → **10,00** |
| flake8 | 6 → **0** apontamentos |
| Complexidade ciclomática média | 7,2 (B) → **2,25 (A)** |
| mypy --strict | 2 erros → **0** |
| Histórico Git | ciclos Red → Green → Refactor, um commit por etapa |

## Documentação

| Documento | Conteúdo |
|---|---|
| [docs/casos-de-teste.md](docs/casos-de-teste.md) | Partição de Equivalência, Análise do Valor Limite e lista dos casos CT01–CT69 |
| [docs/cobertura.md](docs/cobertura.md) | Cobertura de linhas e ramos, antes e depois |
| [docs/mutantes.md](docs/mutantes.md) | Os 3 mutantes manuais e a mutação automática com mutmut |
| [docs/refatoracao.md](docs/refatoracao.md) | Análise estática (antes x depois) e refatoração |
| [docs/relatorio/](docs/relatorio/) | Relatório técnico em PDF (e versão editável em Word) |
| [docs/evidencias/](docs/evidencias/) | Saídas completas das ferramentas, separadas por tema |
| [docs/prints/](docs/prints/) | Prints usados no relatório |

## Estrutura

```
src/calculadora_emprestimo.py       código de produção
tests/test_calculadora_emprestimo.py  testes por exemplo (CT01–CT58, CT64–CT69), padrão AAA
tests/test_propriedades.py          testes de propriedade com Hypothesis (CT59–CT63)
.github/workflows/testes.yml        integração contínua: testes, cobertura mínima e análise estática
```

## Como rodar

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

pytest                                                        # suíte de testes
pytest --cov=src --cov-branch --cov-report=term-missing --cov-report=html   # cobertura (htmlcov/index.html)
pylint src tests                                              # análise estática
flake8 src tests
radon cc src -s -a                                            # complexidade ciclomática
mypy                                                          # tipos (modo strict)
mutmut run && mutmut results                                  # mutação automática (Linux/macOS/WSL)
```
