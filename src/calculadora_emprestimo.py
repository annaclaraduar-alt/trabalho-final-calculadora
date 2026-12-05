from enum import Enum


class Perfil(Enum):
    GRADUACAO = "GRADUACAO"


class CalculadoraEmprestimo:

    def validar_emprestimo(self, perfil, livrosAtuais, livrosSolicitados, temPendencia):
        if livrosAtuais + livrosSolicitados <= 3:
            return 15
