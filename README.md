# CalculadoraEmprestimo — Biblioteca Universitária

Trabalho Final de Testes Automatizados (Engenharia de Software).

Módulo de regras de negócio para elegibilidade de empréstimos (RF01) e cálculo de multa por atraso (RF02), desenvolvido com TDD.

## Como rodar

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

pytest                                            # suíte de testes
pytest --cov=src --cov-branch --cov-report=term-missing --cov-report=html   # cobertura de linhas e ramos
pylint src tests                                  # análise estática
flake8 src tests
radon cc src -s -a                                # complexidade ciclomática
```
