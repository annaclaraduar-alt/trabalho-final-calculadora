# Análise Estática e Refatoração

## Ferramentas

| Ferramenta | O que verifica | Comando |
|---|---|---|
| **pylint** | code smells, nomenclatura, más práticas (nota de 0 a 10) | `pylint src tests` |
| **flake8** | estilo PEP 8 e erros comuns | `flake8 src tests` |
| **radon** | complexidade ciclomática (CC) e índice de manutenibilidade (MI) | `radon cc src -s -a` e `radon mi src -s` |
| **mypy** (strict) | consistência de tipos | `mypy` |

As duas medições usam a mesma configuração (`setup.cfg` e `.pylintrc`, com linhas de até 100 colunas), então a comparação é justa.

## 1. Apontamentos iniciais (antes)

A medição foi feita na versão obtida ao fim do ciclo TDD, quando todos os testes já passavam. Evidências em `evidencias/analise-estatica/estatica_antes_*.txt`.

| Categoria | Apontamento | Ocorrências | Onde |
|---|---|---|---|
| Nomenclatura | `invalid-name`: parâmetros em camelCase (`livrosAtuais`, `diasAtraso`...) | 4 | código |
| Comparações não idiomáticas | `singleton-comparison` / E711 / E712: `== None`, `== True` | 3 + 3 | código |
| Checagem de tipo | `unidiomatic-typecheck` / E721: `type(x) != int` | 3 + 3 | código |
| Fluxo | `no-else-return`: `elif` desnecessário depois de `return` | 2 | código |
| Fluxo | `inconsistent-return-statements`: caminho sem `return` (perfil desconhecido) | 1 | código |
| Complexidade | `validar_emprestimo` com CC = 14 (C) e `calcular_multa` com CC = 8 (B) | 2 | código |
| Números mágicos | 3, 5, 10, 15, 30, 45, 2.50, 5.00 e 150 espalhados no código | — | código |
| Duplicação | a regra `atuais + solicitados > limite` repetida 3 vezes | 3 | código |
| Documentação | `missing-*-docstring` (módulo, classes e funções) | 22 | código e testes |
| Testes | `redefined-outer-name`: fixture com o mesmo nome do parâmetro | 15 | testes |
| Tipos | `no-untyped-def` (mypy strict): funções sem anotação de tipo | 2 | código |

## 2. Código antes x depois

**Antes**: cadeia `if/elif` por perfil, com números mágicos e regra duplicada:

```python
def validar_emprestimo(self, perfil, livrosAtuais, livrosSolicitados, temPendencia):
    if perfil == None or not isinstance(perfil, Perfil):
        raise ValueError("Perfil inválido")
    if type(livrosAtuais) != int or livrosAtuais < 0:
        raise ValueError("Quantidade de livros atuais inválida")
    ...
    if temPendencia == True:
        raise RegraNegocioException("Usuário possui pendências")
    if perfil == Perfil.GRADUACAO:
        if livrosAtuais + livrosSolicitados > 3:
            raise RegraNegocioException("Limite de livros excedido")
        return 15
    elif perfil == Perfil.POS_GRADUACAO:
        ...           # mesma regra, com 5 e 30
    elif perfil == Perfil.PROFESSOR:
        ...           # mesma regra, com 10 e 45
                      # (perfil desconhecido: retorna None implicitamente)
```

**Depois**: regras de cada perfil numa tabela imutável, validações extraídas para funções e constantes com nome:

```python
REGRAS_POR_PERFIL: dict[Perfil, RegraPerfil] = {
    Perfil.GRADUACAO: RegraPerfil(limite_livros=3, prazo_dias=15),
    Perfil.POS_GRADUACAO: RegraPerfil(limite_livros=5, prazo_dias=30),
    Perfil.PROFESSOR: RegraPerfil(limite_livros=10, prazo_dias=45),
}

def validar_emprestimo(self, perfil: Perfil, livros_atuais: int,
                       livros_solicitados: int, possui_pendencia: bool) -> int:
    _validar_perfil(perfil)
    _validar_inteiro(livros_atuais, 0, "Quantidade de livros atuais")
    _validar_inteiro(livros_solicitados, 1, "Quantidade de livros solicitados")
    if possui_pendencia:
        raise RegraNegocioException(...)
    regra = REGRAS_POR_PERFIL[perfil]
    if livros_atuais + livros_solicitados > regra.limite_livros:
        raise RegraNegocioException(...)
    return regra.prazo_dias

def calcular_multa(self, dias_atraso: int, perfil: Perfil) -> Decimal:
    ...
    if dias_atraso <= DIAS_TOLERANCIA:
        return MULTA_ISENTA
    dias_primeira_faixa = min(dias_atraso, DIAS_PRIMEIRA_FAIXA)
    dias_excedentes = max(dias_atraso - DIAS_PRIMEIRA_FAIXA, 0)
    multa = (VALOR_DIA_PRIMEIRA_FAIXA * dias_primeira_faixa
             + VALOR_DIA_EXCEDENTE * dias_excedentes)
    return min(multa, TETO_MULTA)
```

## 3. Correções aplicadas

| Apontamento | Correção |
|---|---|
| camelCase | parâmetros renomeados para snake_case (`livros_atuais`, `dias_atraso`, `possui_pendencia`) |
| `== None`, `== True`, `type() !=` | `isinstance()` e teste de verdade direto; `bool` recusado de forma explícita |
| CC alta, `elif` encadeado, regra duplicada | tabela `REGRAS_POR_PERFIL` (dataclass imutável `RegraPerfil`); a regra de limite agora aparece uma vez só |
| Retorno inconsistente / ramo morto | com a tabela, não existe mais caminho sem `return`. Isso também levou a cobertura de ramos de 96,7% para 100% |
| Números mágicos | constantes `DIAS_TOLERANCIA`, `DIAS_PRIMEIRA_FAIXA`, `VALOR_DIA_PRIMEIRA_FAIXA`, `VALOR_DIA_EXCEDENTE`, `TETO_MULTA` e `MULTA_ISENTA` |
| Teto com `if` | `min(multa, TETO_MULTA)`, uma decisão a menos |
| Validação repetida | funções `_validar_perfil` e `_validar_inteiro`, reaproveitadas pelos dois métodos |
| Sem docstrings | docstrings no módulo, nas classes e nos métodos públicos |
| Fixture `redefined-outer-name` | `@pytest.fixture(name="calculadora")` com função `fixture_calculadora` |
| Sem tipos | anotações em todas as funções; `mypy --strict` sem erros |

A refatoração foi feita **sem alterar nenhum teste de comportamento**: os 63 testes que existiam na época continuaram passando, o que mostra que o comportamento foi preservado.

## 4. Comparativo final

| Métrica | Antes | Depois |
|---|---|---|
| Nota pylint | **5,10 / 10** (50 apontamentos) | **10,00 / 10** (0) |
| Apontamentos flake8 | 6 (E711, E712, E721) | **0** |
| CC de `validar_emprestimo` | 14 (C) | **3 (A)** |
| CC de `calcular_multa` | 8 (B) | **2 (A)** |
| CC média (radon) | 7,2 (B) | **2,25 (A)** |
| Índice de manutenibilidade (radon) | 41,78 | **66,97** |
| Erros mypy --strict | 2 | **0** |
| Cobertura de ramos | 96,7% | **100%** |

Evidências: `evidencias/analise-estatica/estatica_antes_*.txt` e `estatica_depois_*.txt`; prints em `prints/est_*.png`.

A integração contínua (`.github/workflows/testes.yml`) roda essas ferramentas a cada push, para que a qualidade não volte a cair.
