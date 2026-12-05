"""Regras de negócio de empréstimo e multa da biblioteca universitária.

RF01 — Elegibilidade e prazo de empréstimo por perfil de usuário.
RF02 — Cálculo de multa por atraso, com tolerância, duas faixas e teto.
"""
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum


class Perfil(Enum):
    """Perfis de usuário aceitos pela biblioteca."""

    GRADUACAO = "GRADUACAO"
    POS_GRADUACAO = "POS_GRADUACAO"
    PROFESSOR = "PROFESSOR"


class RegraNegocioException(Exception):
    """Empréstimo recusado por violar uma regra de negócio."""


@dataclass(frozen=True)
class RegraPerfil:
    """Limite de livros simultâneos e prazo de devolução de um perfil."""

    limite_livros: int
    prazo_dias: int


REGRAS_POR_PERFIL: dict[Perfil, RegraPerfil] = {
    Perfil.GRADUACAO: RegraPerfil(limite_livros=3, prazo_dias=15),
    Perfil.POS_GRADUACAO: RegraPerfil(limite_livros=5, prazo_dias=30),
    Perfil.PROFESSOR: RegraPerfil(limite_livros=10, prazo_dias=45),
}

DIAS_TOLERANCIA = 3
DIAS_PRIMEIRA_FAIXA = 10
VALOR_DIA_PRIMEIRA_FAIXA = Decimal("2.50")
VALOR_DIA_EXCEDENTE = Decimal("5.00")
TETO_MULTA = Decimal("150.00")
MULTA_ISENTA = Decimal("0.00")


def _validar_perfil(perfil: object) -> None:
    if not isinstance(perfil, Perfil):
        raise ValueError(f"Perfil de usuário inválido: {perfil!r}")


def _validar_inteiro(valor: object, minimo: int, descricao: str) -> None:
    # bool é subclasse de int em Python, por isso é recusado explicitamente
    if isinstance(valor, bool) or not isinstance(valor, int) or valor < minimo:
        raise ValueError(f"{descricao} inválida: {valor!r}")


class CalculadoraEmprestimo:
    """Valida empréstimos (RF01) e calcula multas por atraso (RF02)."""

    def validar_emprestimo(self, perfil: Perfil, livros_atuais: int,
                           livros_solicitados: int,
                           possui_pendencia: bool) -> int:
        """Valida um novo empréstimo e retorna o prazo de devolução em dias.

        Lança ValueError para entradas inválidas e RegraNegocioException
        quando há pendência ou quando o limite do perfil seria ultrapassado.
        """
        _validar_perfil(perfil)
        _validar_inteiro(livros_atuais, 0, "Quantidade de livros atuais")
        _validar_inteiro(livros_solicitados, 1,
                         "Quantidade de livros solicitados")

        if possui_pendencia:
            raise RegraNegocioException(
                "Empréstimo recusado: usuário possui multa ou livro em atraso")

        regra = REGRAS_POR_PERFIL[perfil]
        if livros_atuais + livros_solicitados > regra.limite_livros:
            raise RegraNegocioException(
                f"Empréstimo recusado: limite de {regra.limite_livros} "
                f"livros para {perfil.name} excedido")
        return regra.prazo_dias

    def calcular_multa(self, dias_atraso: int, perfil: Perfil) -> Decimal:
        """Calcula a multa (Decimal com 2 casas) para os dias de atraso."""
        _validar_perfil(perfil)
        _validar_inteiro(dias_atraso, 0, "Quantidade de dias de atraso")

        if dias_atraso <= DIAS_TOLERANCIA:
            return MULTA_ISENTA

        dias_primeira_faixa = min(dias_atraso, DIAS_PRIMEIRA_FAIXA)
        dias_excedentes = max(dias_atraso - DIAS_PRIMEIRA_FAIXA, 0)
        multa = (VALOR_DIA_PRIMEIRA_FAIXA * dias_primeira_faixa
                 + VALOR_DIA_EXCEDENTE * dias_excedentes)
        return min(multa, TETO_MULTA)
