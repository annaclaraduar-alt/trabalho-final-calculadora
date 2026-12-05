"""Testes da CalculadoraEmprestimo — escritos ANTES do código de produção (TDD).

Todos os testes seguem o padrão AAA: Arrange (configuração),
Act (chamada) e Assert (afirmação). Cada caso tem um identificador CTxx que
corresponde à tabela de docs/casos-de-teste.md (rastreabilidade).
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


# ===========================================================================
# RF01 — Elegibilidade e prazo de empréstimo
# ===========================================================================

def test_ct01_graduacao_dentro_do_limite_retorna_prazo_de_15_dias(calculadora):
    # Arrange
    perfil, atuais, solicitados, pendencia = Perfil.GRADUACAO, 0, 1, False
    # Act
    prazo = calculadora.validar_emprestimo(perfil, atuais, solicitados, pendencia)
    # Assert
    assert prazo == 15


def test_ct02_graduacao_exatamente_no_limite_de_3_livros_e_aceito(calculadora):
    # Arrange
    perfil, atuais, solicitados, pendencia = Perfil.GRADUACAO, 2, 1, False
    # Act
    prazo = calculadora.validar_emprestimo(perfil, atuais, solicitados, pendencia)
    # Assert
    assert prazo == 15


@pytest.mark.parametrize(
    "perfil, atuais, solicitados, prazo_esperado",
    [
        pytest.param(Perfil.GRADUACAO, 0, 3, 15, id="CT03-grad-0+3=limite"),
        pytest.param(Perfil.POS_GRADUACAO, 0, 1, 30, id="CT04-pos-0+1=minimo"),
        pytest.param(Perfil.POS_GRADUACAO, 4, 1, 30, id="CT05-pos-4+1=limite"),
        pytest.param(Perfil.PROFESSOR, 0, 1, 45, id="CT06-prof-0+1=minimo"),
        pytest.param(Perfil.PROFESSOR, 9, 1, 45, id="CT07-prof-9+1=limite"),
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
        pytest.param(Perfil.GRADUACAO, 3, 1, id="CT08-grad-3+1=4"),
        pytest.param(Perfil.GRADUACAO, 0, 4, id="CT09-grad-0+4=4"),
        pytest.param(Perfil.POS_GRADUACAO, 5, 1, id="CT10-pos-5+1=6"),
        pytest.param(Perfil.PROFESSOR, 10, 1, id="CT11-prof-10+1=11"),
        pytest.param(Perfil.PROFESSOR, 5, 6, id="CT12-prof-5+6=11"),
    ],
)
def test_emprestimo_acima_do_limite_do_perfil_e_recusado(calculadora, perfil, atuais, solicitados):
    # Arrange — parâmetros recebidos via parametrize
    # Act
    with pytest.raises(RegraNegocioException) as erro:
        calculadora.validar_emprestimo(perfil, atuais, solicitados, False)
    # Assert
    assert "limite" in str(erro.value)


@pytest.mark.parametrize(
    "perfil",
    [
        pytest.param(Perfil.GRADUACAO, id="CT13-grad"),
        pytest.param(Perfil.POS_GRADUACAO, id="CT14-pos"),
        pytest.param(Perfil.PROFESSOR, id="CT15-prof"),
    ],
)
def test_usuario_com_pendencia_tem_emprestimo_recusado(calculadora, perfil):
    # Arrange
    atuais, solicitados, pendencia = 0, 1, True
    # Act
    with pytest.raises(RegraNegocioException) as erro:
        calculadora.validar_emprestimo(perfil, atuais, solicitados, pendencia)
    # Assert
    assert "pendência" in str(erro.value) or "atraso" in str(erro.value)


def test_ct16_pendencia_e_verificada_antes_do_limite(calculadora):
    # Arrange — pendência E limite excedido ao mesmo tempo
    perfil, atuais, solicitados, pendencia = Perfil.GRADUACAO, 3, 5, True
    # Act
    with pytest.raises(RegraNegocioException) as erro:
        calculadora.validar_emprestimo(perfil, atuais, solicitados, pendencia)
    # Assert — o motivo informado é a pendência
    assert "limite" not in str(erro.value)


@pytest.mark.parametrize(
    "perfil_invalido",
    [
        pytest.param(None, id="CT17-nulo"),
        pytest.param("ALUNO", id="CT18-desconhecido"),
        pytest.param("GRADUACAO", id="CT19-texto"),
        pytest.param(1, id="CT20-numero"),
    ],
)
def test_validar_emprestimo_com_perfil_nulo_ou_desconhecido_lanca_value_error(
    calculadora, perfil_invalido
):
    # Arrange — perfil inválido recebido via parametrize
    # Act
    with pytest.raises(ValueError) as erro:
        calculadora.validar_emprestimo(perfil_invalido, 0, 1, False)
    # Assert
    assert "Perfil" in str(erro.value)


@pytest.mark.parametrize(
    "atuais",
    [
        pytest.param(-1, id="CT21-(-1)"),
        pytest.param(-10, id="CT22-(-10)"),
        pytest.param(1.5, id="CT23-float"),
        pytest.param("2", id="CT24-texto"),
        pytest.param(None, id="CT25-nulo"),
        pytest.param(True, id="CT26-bool"),
    ],
)
def test_quantidade_de_livros_atuais_invalida_lanca_value_error(calculadora, atuais):
    # Arrange — quantidade inválida recebida via parametrize
    # Act
    with pytest.raises(ValueError) as erro:
        calculadora.validar_emprestimo(Perfil.GRADUACAO, atuais, 1, False)
    # Assert
    assert "livros atuais" in str(erro.value)


@pytest.mark.parametrize(
    "solicitados",
    [
        pytest.param(0, id="CT27-zero"),
        pytest.param(-1, id="CT28-(-1)"),
        pytest.param(2.0, id="CT29-float"),
        pytest.param("1", id="CT30-texto"),
        pytest.param(None, id="CT31-nulo"),
        pytest.param(False, id="CT32-bool"),
    ],
)
def test_quantidade_de_livros_solicitados_invalida_lanca_value_error(calculadora, solicitados):
    # Arrange — quantidade inválida recebida via parametrize
    # Act
    with pytest.raises(ValueError) as erro:
        calculadora.validar_emprestimo(Perfil.GRADUACAO, 0, solicitados, False)
    # Assert
    assert "livros solicitados" in str(erro.value)


def test_ct33_entrada_invalida_tem_prioridade_sobre_pendencia(calculadora):
    # Arrange
    perfil, atuais, solicitados, pendencia = None, 0, 1, True
    # Act / Assert
    with pytest.raises(ValueError):
        calculadora.validar_emprestimo(perfil, atuais, solicitados, pendencia)


# ===========================================================================
# RF02 — Cálculo de multa por atraso
# ===========================================================================

@pytest.mark.parametrize(
    "dias, multa_esperada",
    [
        pytest.param(0, Decimal("0.00"), id="CT34-0d-isento"),
        pytest.param(1, Decimal("0.00"), id="CT35-1d-isento"),
        pytest.param(3, Decimal("0.00"), id="CT36-3d-ultimo-isento"),
        pytest.param(4, Decimal("10.00"), id="CT37-4d-primeiro-cobrado"),
        pytest.param(7, Decimal("17.50"), id="CT38-7d-meio-faixa"),
        pytest.param(10, Decimal("25.00"), id="CT39-10d-fim-1a-faixa"),
        pytest.param(11, Decimal("30.00"), id="CT40-11d-1o-excedente"),
        pytest.param(20, Decimal("75.00"), id="CT41-20d-excedente"),
    ],
)
def test_calcular_multa_por_faixa_de_atraso(calculadora, dias, multa_esperada):
    # Arrange
    perfil = Perfil.GRADUACAO
    # Act
    multa = calculadora.calcular_multa(dias, perfil)
    # Assert
    assert multa == multa_esperada


@pytest.mark.parametrize(
    "perfil",
    [
        pytest.param(Perfil.GRADUACAO, id="CT42-grad"),
        pytest.param(Perfil.POS_GRADUACAO, id="CT43-pos"),
        pytest.param(Perfil.PROFESSOR, id="CT44-prof"),
    ],
)
def test_multa_independe_do_perfil(calculadora, perfil):
    # Arrange
    dias = 11
    # Act
    multa = calculadora.calcular_multa(dias, perfil)
    # Assert
    assert multa == Decimal("30.00")


# Teto: 25,00 + 5,00 x (d - 10) = 150,00  =>  d = 35
@pytest.mark.parametrize(
    "dias, multa_esperada",
    [
        pytest.param(34, Decimal("145.00"), id="CT45-34d-abaixo-do-teto"),
        pytest.param(35, Decimal("150.00"), id="CT46-35d-ponto-exato-do-teto"),
        pytest.param(36, Decimal("150.00"), id="CT47-36d-limitado"),
        pytest.param(365, Decimal("150.00"), id="CT48-365d-limitado"),
    ],
)
def test_multa_nunca_ultrapassa_o_teto_de_150(calculadora, dias, multa_esperada):
    # Arrange
    perfil = Perfil.PROFESSOR
    # Act
    multa = calculadora.calcular_multa(dias, perfil)
    # Assert
    assert multa == multa_esperada


@pytest.mark.parametrize(
    "dias",
    [
        pytest.param(-1, id="CT49-(-1)"),
        pytest.param(-30, id="CT50-(-30)"),
        pytest.param(2.5, id="CT51-float"),
        pytest.param("5", id="CT52-texto"),
        pytest.param(None, id="CT53-nulo"),
        pytest.param(True, id="CT54-bool"),
    ],
)
def test_calcular_multa_com_dias_invalidos_lanca_value_error(calculadora, dias):
    # Arrange — dias inválidos recebidos via parametrize
    # Act
    with pytest.raises(ValueError) as erro:
        calculadora.calcular_multa(dias, Perfil.GRADUACAO)
    # Assert
    assert "dias" in str(erro.value)


@pytest.mark.parametrize(
    "perfil_invalido",
    [
        pytest.param(None, id="CT55-nulo"),
        pytest.param("PROFESSOR", id="CT56-texto"),
        pytest.param(0, id="CT57-numero"),
    ],
)
def test_calcular_multa_com_perfil_nulo_ou_desconhecido_lanca_value_error(
    calculadora, perfil_invalido
):
    # Arrange — perfil inválido recebido via parametrize
    # Act
    with pytest.raises(ValueError) as erro:
        calculadora.calcular_multa(5, perfil_invalido)
    # Assert
    assert "Perfil" in str(erro.value)


# Teste complementar criado após a Análise de Mutantes (mutante M3 sobreviveu):
# o valor monetário deve sempre ter exatamente 2 casas decimais (centavos).
@pytest.mark.parametrize("dias", [0, 3, 4, 10, 11, 34, 35, 36, 365],
                         ids=lambda d: f"CT58-{d}d")
def test_multa_sempre_retorna_valor_com_duas_casas_decimais(calculadora, dias):
    # Arrange
    perfil = Perfil.GRADUACAO
    # Act
    multa = calculadora.calcular_multa(dias, perfil)
    # Assert
    assert isinstance(multa, Decimal)
    assert multa.as_tuple().exponent == -2


# Testes complementares criados após a mutação automática (mutmut): os 8
# mutantes sobreviventes alteravam apenas o texto das mensagens de erro.
# A mensagem é a parte da regra que o usuário vê, então passa a ser verificada.
@pytest.mark.parametrize(
    "chamada, excecao, mensagem",
    [
        pytest.param(lambda c: c.validar_emprestimo(Perfil.GRADUACAO, -1, 1, False),
                     ValueError, "Quantidade de livros atuais inválida: -1",
                     id="CT64-msg-livros-atuais"),
        pytest.param(lambda c: c.validar_emprestimo(Perfil.GRADUACAO, 0, 0, False),
                     ValueError, "Quantidade de livros solicitados inválida: 0",
                     id="CT65-msg-livros-solicitados"),
        pytest.param(lambda c: c.validar_emprestimo(Perfil.GRADUACAO, 0, 1, True),
                     RegraNegocioException,
                     "Empréstimo recusado: usuário possui multa ou livro em atraso",
                     id="CT66-msg-pendencia"),
        pytest.param(lambda c: c.calcular_multa(-1, Perfil.GRADUACAO),
                     ValueError, "Quantidade de dias de atraso inválida: -1",
                     id="CT67-msg-dias"),
        pytest.param(lambda c: c.validar_emprestimo(Perfil.GRADUACAO, 3, 1, False),
                     RegraNegocioException,
                     "Empréstimo recusado: limite de 3 livros para GRADUACAO excedido",
                     id="CT68-msg-limite"),
        pytest.param(lambda c: c.calcular_multa(5, None),
                     ValueError, "Perfil de usuário inválido: None",
                     id="CT69-msg-perfil"),
    ],
)
def test_mensagem_de_erro_exata(calculadora, chamada, excecao, mensagem):
    # Arrange — chamada inválida recebida via parametrize
    # Act
    with pytest.raises(excecao) as erro:
        chamada(calculadora)
    # Assert
    assert str(erro.value) == mensagem
