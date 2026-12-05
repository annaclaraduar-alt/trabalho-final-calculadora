"""Testes baseados em propriedades (Hypothesis) — CT59 a CT63.

Em vez de poucos exemplos fixos, o Hypothesis gera centenas de entradas
aleatórias e verifica regras que devem valer para QUALQUER entrada válida.
Se encontrar um contraexemplo, ele o reduz ao menor caso que falha.
"""
# pylint: disable=missing-function-docstring
from decimal import Decimal

from hypothesis import given
from hypothesis import strategies as st

from calculadora_emprestimo import (
    CalculadoraEmprestimo,
    Perfil,
    RegraNegocioException,
)

LIMITES = {Perfil.GRADUACAO: 3, Perfil.POS_GRADUACAO: 5, Perfil.PROFESSOR: 10}
PRAZOS = {Perfil.GRADUACAO: 15, Perfil.POS_GRADUACAO: 30, Perfil.PROFESSOR: 45}

perfis = st.sampled_from(list(Perfil))
dias_validos = st.integers(min_value=0, max_value=10_000)


@given(dias=dias_validos, perfil=perfis)
def test_ct59_multa_fica_sempre_entre_zero_e_o_teto(dias, perfil):
    # Arrange
    calculadora = CalculadoraEmprestimo()
    # Act
    multa = calculadora.calcular_multa(dias, perfil)
    # Assert
    assert Decimal("0.00") <= multa <= Decimal("150.00")


@given(dias=st.integers(min_value=0, max_value=9_999), perfil=perfis)
def test_ct60_multa_nunca_diminui_quando_o_atraso_aumenta(dias, perfil):
    # Arrange
    calculadora = CalculadoraEmprestimo()
    # Act
    multa_hoje = calculadora.calcular_multa(dias, perfil)
    multa_amanha = calculadora.calcular_multa(dias + 1, perfil)
    # Assert
    assert multa_amanha >= multa_hoje


@given(dias=dias_validos, perfil=perfis)
def test_ct61_multa_e_multiplo_de_50_centavos_com_duas_casas(dias, perfil):
    # Arrange
    calculadora = CalculadoraEmprestimo()
    # Act
    multa = calculadora.calcular_multa(dias, perfil)
    # Assert
    assert multa.as_tuple().exponent == -2
    assert multa % Decimal("0.50") == 0


@given(dias=dias_validos)
def test_ct62_multa_e_igual_para_todos_os_perfis(dias):
    # Arrange
    calculadora = CalculadoraEmprestimo()
    # Act
    multas = {calculadora.calcular_multa(dias, perfil) for perfil in Perfil}
    # Assert
    assert len(multas) == 1


@given(
    perfil=perfis,
    atuais=st.integers(min_value=0, max_value=20),
    solicitados=st.integers(min_value=1, max_value=20),
)
def test_ct63_emprestimo_aceito_se_e_somente_se_respeita_o_limite(perfil, atuais, solicitados):
    # Arrange
    calculadora = CalculadoraEmprestimo()
    dentro_do_limite = atuais + solicitados <= LIMITES[perfil]
    # Act
    try:
        resultado = calculadora.validar_emprestimo(perfil, atuais, solicitados, False)
    except RegraNegocioException:
        resultado = None
    # Assert
    if dentro_do_limite:
        assert resultado == PRAZOS[perfil]
    else:
        assert resultado is None
