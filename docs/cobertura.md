# Cobertura de Código

**Ferramenta:** coverage.py, via `pytest-cov`, com medição de ramos ligada (`--cov-branch`).

```bash
pytest --cov=src --cov-branch --cov-report=term-missing --cov-report=html
# relatório navegável em htmlcov/index.html
```

## Resultado

| Medição | Instruções (linhas) | Ramos (decisões) | Testes |
|---|---|---|---|
| Inicial (fim do ciclo TDD) | 43/43 = **100%** | 29/30 = **96,7%** | 54 passando |
| Final | 45/45 = **100%** | 10/10 = **100%** | 77 passando |

As duas medições superam a meta de 90% de cobertura de ramos. A integração contínua (`.github/workflows/testes.yml`) roda com `--cov-fail-under=90`: se uma mudança futura derrubar a cobertura abaixo disso, o build falha.

## O ramo que faltava

Na medição inicial, o ramo parcial era `34->exit`: a saída "falsa" do último `elif perfil == Perfil.PROFESSOR`, ou seja, o caso em que o perfil não é nenhum dos três.

Nenhum teste consegue alcançar esse caminho, porque o perfil já foi validado no início do método e um perfil inválido lança `ValueError` antes de chegar ali. Era **código morto**: criar um teste "forçado" só para cobri-lo não testaria nada real. A solução foi eliminar o ramo na refatoração, trocando a cadeia `if/elif` pela tabela `REGRAS_POR_PERFIL` (ver [refatoracao.md](refatoracao.md)). Depois disso, a cobertura de ramos chegou a 100%.

## Evidências

- Saída da medição inicial: [evidencias/cobertura/01_pytest_cobertura_antes.txt](evidencias/cobertura/01_pytest_cobertura_antes.txt)
- Saída da medição final: [evidencias/cobertura/02_pytest_cobertura_final.txt](evidencias/cobertura/02_pytest_cobertura_final.txt)
- Prints: `prints/02_cobertura_inicial.png`, `prints/01_suite_passando.png`, `prints/03_cobertura_html.png`

> Cobertura de 100% não prova ausência de defeitos: com 100% de linhas, o mutante M3 ainda sobreviveu. Ver [mutantes.md](mutantes.md).
