"""Testes da CalculadoraEmprestimo — escritos ANTES do código de produção (TDD).

Todos os testes seguem o padrão AAA: Arrange (configuração), Act (chamada), Assert (afirmação).
"""
import pytest

from calculadora_emprestimo import CalculadoraEmprestimo, Perfil


@pytest.fixture
def calculadora():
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
