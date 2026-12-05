"""Testes da CalculadoraEmprestimo — escritos ANTES do código de produção (TDD).

Todos os testes seguem o padrão AAA: Arrange (configuração),
Act (chamada) e Assert (afirmação). Os nomes dos testes descrevem o cenário,
por isso docstrings individuais são dispensadas neste módulo.
"""
# pylint: disable=missing-function-docstring
from decimal import Decimal

import pytest

from calculadora_emprestimo import (
    CalculadoraEmprestimo,
    Perfil,
    RegraNegocioException,
)


@pytest.fixture(name="calculadora")
def fixture_calculadora():
    """Nova instância da calculadora para cada teste."""
    return CalculadoraEmprestimo()


# ---------------------------------------------------------------------------
# RF01 — Elegibilidade e prazo: Graduação
# ---------------------------------------------------------------------------

def test_graduacao_dentro_do_limite_retorna_prazo_de_15_dias(calculadora):
    # Arrange
    perfil, atuais, solicitados, pendencia = Perfil.GRADUACAO, 0, 1, False
    # Act
    prazo = calculadora.validar_emprestimo(perfil, atuais, solicitados, pendencia)
    # Assert
    assert prazo == 15


def test_graduacao_exatamente_no_limite_de_3_livros_e_aceito(calculadora):
    # Arrange
    perfil, atuais, solicitados, pendencia = Perfil.GRADUACAO, 2, 1, False
    # Act
    prazo = calculadora.validar_emprestimo(perfil, atuais, solicitados, pendencia)
    # Assert
    assert prazo == 15


# ---------------------------------------------------------------------------
# RF01 — Limites e prazos por perfil (Análise do Valor Limite)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "perfil, atuais, solicitados, prazo_esperado",
    [
        (Perfil.GRADUACAO, 0, 3, 15),        # limite exato (3)
        (Perfil.POS_GRADUACAO, 0, 1, 30),    # mínimo válido
        (Perfil.POS_GRADUACAO, 4, 1, 30),    # limite exato (5)
        (Perfil.PROFESSOR, 0, 1, 45),        # mínimo válido
        (Perfil.PROFESSOR, 9, 1, 45),        # limite exato (10)
    ],
)
def test_emprestimo_no_limite_do_perfil_retorna_prazo(
    calculadora, perfil, atuais, solicitados, prazo_esperado
):
    # Arrange — parâmetros recebidos via parametrize
    # Act
    prazo = calculadora.validar_emprestimo(perfil, atuais, solicitados, False)
    # Assert
    assert prazo == prazo_esperado


@pytest.mark.parametrize(
    "perfil, atuais, solicitados",
    [
        (Perfil.GRADUACAO, 3, 1),        # 4 > 3
        (Perfil.GRADUACAO, 0, 4),        # 4 > 3 (solicitação única)
        (Perfil.POS_GRADUACAO, 5, 1),    # 6 > 5
        (Perfil.PROFESSOR, 10, 1),       # 11 > 10
        (Perfil.PROFESSOR, 5, 6),        # 11 > 10
    ],
)
def test_emprestimo_acima_do_limite_do_perfil_e_recusado(calculadora, perfil, atuais, solicitados):
    # Arrange — parâmetros recebidos via parametrize
    # Act / Assert
    with pytest.raises(RegraNegocioException):
        calculadora.validar_emprestimo(perfil, atuais, solicitados, False)


def test_usuario_com_pendencia_tem_emprestimo_recusado(calculadora):
    # Arrange
    perfil, atuais, solicitados, pendencia = Perfil.PROFESSOR, 0, 1, True
    # Act / Assert
    with pytest.raises(RegraNegocioException):
        calculadora.validar_emprestimo(perfil, atuais, solicitados, pendencia)


# ---------------------------------------------------------------------------
# RF01 — Entradas inválidas (classes inválidas da Partição de Equivalência)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("perfil_invalido", [None, "ALUNO", "GRADUACAO", 1])
def test_validar_emprestimo_com_perfil_nulo_ou_desconhecido_lanca_value_error(
    calculadora, perfil_invalido
):
    # Arrange — perfil inválido recebido via parametrize
    # Act / Assert
    with pytest.raises(ValueError):
        calculadora.validar_emprestimo(perfil_invalido, 0, 1, False)


@pytest.mark.parametrize("atuais", [-1, -10, 1.5, "2", None, True])
def test_quantidade_de_livros_atuais_invalida_lanca_value_error(calculadora, atuais):
    # Arrange — quantidade inválida recebida via parametrize
    # Act / Assert
    with pytest.raises(ValueError):
        calculadora.validar_emprestimo(Perfil.GRADUACAO, atuais, 1, False)


@pytest.mark.parametrize("solicitados", [0, -1, 2.0, "1", None, False])
def test_quantidade_de_livros_solicitados_invalida_lanca_value_error(calculadora, solicitados):
    # Arrange — quantidade inválida recebida via parametrize
    # Act / Assert
    with pytest.raises(ValueError):
        calculadora.validar_emprestimo(Perfil.GRADUACAO, 0, solicitados, False)


def test_entrada_invalida_tem_prioridade_sobre_pendencia(calculadora):
    # Arrange
    perfil, atuais, solicitados, pendencia = None, 0, 1, True
    # Act / Assert
    with pytest.raises(ValueError):
        calculadora.validar_emprestimo(perfil, atuais, solicitados, pendencia)


# ---------------------------------------------------------------------------
# RF02 — Cálculo de multa por faixa de atraso (BVA: 0, 3, 4, 10, 11)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "dias, multa_esperada",
    [
        (0, Decimal("0.00")),     # fronteira inferior da isenção
        (1, Decimal("0.00")),
        (3, Decimal("0.00")),     # último dia de tolerância
        (4, Decimal("10.00")),    # primeiro dia cobrado: 4 x 2,50
        (7, Decimal("17.50")),    # valor típico da faixa 4-10
        (10, Decimal("25.00")),   # último dia da 1ª faixa: 10 x 2,50
        (11, Decimal("30.00")),   # 25,00 + 1 x 5,00
        (20, Decimal("75.00")),   # 25,00 + 10 x 5,00
    ],
)
def test_calcular_multa_por_faixa_de_atraso(calculadora, dias, multa_esperada):
    # Arrange
    perfil = Perfil.GRADUACAO
    # Act
    multa = calculadora.calcular_multa(dias, perfil)
    # Assert
    assert multa == multa_esperada


@pytest.mark.parametrize("perfil", list(Perfil))
def test_multa_independe_do_perfil(calculadora, perfil):
    # Arrange
    dias = 11
    # Act
    multa = calculadora.calcular_multa(dias, perfil)
    # Assert
    assert multa == Decimal("30.00")


# ---------------------------------------------------------------------------
# RF02 — Teto máximo de R$150,00
# 25,00 + 5,00 x (d - 10) = 150,00  =>  d = 35 (ponto exato em que a multa atinge o teto)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "dias, multa_esperada",
    [
        (34, Decimal("145.00")),   # imediatamente abaixo do teto
        (35, Decimal("150.00")),   # ponto exato do teto
        (36, Decimal("150.00")),   # seria 155,00 -> limitado
        (365, Decimal("150.00")),  # atraso muito grande
    ],
)
def test_multa_nunca_ultrapassa_o_teto_de_150(calculadora, dias, multa_esperada):
    # Arrange
    perfil = Perfil.PROFESSOR
    # Act
    multa = calculadora.calcular_multa(dias, perfil)
    # Assert
    assert multa == multa_esperada


# ---------------------------------------------------------------------------
# RF02 — Entradas inválidas
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("dias", [-1, -30, 2.5, "5", None, True])
def test_calcular_multa_com_dias_invalidos_lanca_value_error(calculadora, dias):
    # Arrange — dias inválidos recebidos via parametrize
    # Act / Assert
    with pytest.raises(ValueError):
        calculadora.calcular_multa(dias, Perfil.GRADUACAO)


@pytest.mark.parametrize("perfil_invalido", [None, "PROFESSOR", 0])
def test_calcular_multa_com_perfil_nulo_ou_desconhecido_lanca_value_error(
    calculadora, perfil_invalido
):
    # Arrange — perfil inválido recebido via parametrize
    # Act / Assert
    with pytest.raises(ValueError):
        calculadora.calcular_multa(5, perfil_invalido)


# ---------------------------------------------------------------------------
# Teste complementar criado após a Análise de Mutantes (mutante M3 sobreviveu):
# o valor monetário deve sempre ter exatamente 2 casas decimais (centavos).
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("dias", [0, 3, 4, 10, 11, 34, 35, 36, 365])
def test_multa_sempre_retorna_valor_com_duas_casas_decimais(calculadora, dias):
    # Arrange
    perfil = Perfil.GRADUACAO
    # Act
    multa = calculadora.calcular_multa(dias, perfil)
    # Assert
    assert isinstance(multa, Decimal)
    assert multa.as_tuple().exponent == -2
