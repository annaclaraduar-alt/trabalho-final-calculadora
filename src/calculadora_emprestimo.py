from enum import Enum


class Perfil(Enum):
    GRADUACAO = "GRADUACAO"
    POS_GRADUACAO = "POS_GRADUACAO"
    PROFESSOR = "PROFESSOR"


class RegraNegocioException(Exception):
    pass


class CalculadoraEmprestimo:

    def validar_emprestimo(self, perfil, livrosAtuais, livrosSolicitados, temPendencia):
        if perfil == None or not isinstance(perfil, Perfil):
            raise ValueError("Perfil inválido")
        if type(livrosAtuais) != int or livrosAtuais < 0:
            raise ValueError("Quantidade de livros atuais inválida")
        if type(livrosSolicitados) != int or livrosSolicitados < 1:
            raise ValueError("Quantidade de livros solicitados inválida")
        if temPendencia == True:
            raise RegraNegocioException("Usuário possui pendências")
        if perfil == Perfil.GRADUACAO:
            if livrosAtuais + livrosSolicitados > 3:
                raise RegraNegocioException("Limite de livros excedido")
            return 15
        elif perfil == Perfil.POS_GRADUACAO:
            if livrosAtuais + livrosSolicitados > 5:
                raise RegraNegocioException("Limite de livros excedido")
            return 30
        elif perfil == Perfil.PROFESSOR:
            if livrosAtuais + livrosSolicitados > 10:
                raise RegraNegocioException("Limite de livros excedido")
            return 45
