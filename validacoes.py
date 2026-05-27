"""
validacoes.py

Valida e normaliza valores antes de enviar para o banco.
É usado pelo CRUD e pelo menu para impedir campos vazios, números inválidos e datas erradas.
"""

from datetime import datetime


STATUS_OPTIONS = {"S": "Sim", "N": "Não"}

NOMES_COLUNAS = {
    "id_cia": "ID da Companhia",
    "id_aeronave": "ID da Aeronave",
    "cod_aeroporto": "Código do Aeroporto",
    "id_passageiro": "ID do Passageiro",
    "cod_voo": "Código do Voo",
    "cod_reserva": "Código da Reserva",
    "dt_nasc": "Data de Nascimento",
    "dt_reserva": "Data da Reserva",
    "data_aquisicao": "Data de Aquisição",
    "status_ativo": "Status Ativo",
}


def nome_coluna(coluna):
    return coluna[0]


def tipo_coluna(coluna):
    return str(coluna[1]).lower()


def nome_amigavel_coluna(nome):
    return NOMES_COLUNAS.get(nome, nome.replace("_", " ").title())


def data_valida(valor):
    try:
        datetime.strptime(str(valor), "%Y-%m-%d")
        return True
    except ValueError:
        return False


def valor_valido(coluna, valor):
    valor = "" if valor is None else str(valor).strip()
    tipo = tipo_coluna(coluna)

    if not valor:
        return False
    if nome_coluna(coluna) == "status_ativo":
        return valor.upper() in STATUS_OPTIONS
    if "int" in tipo:
        return valor.isdigit()
    if "date" in tipo:
        return data_valida(valor)
    return True


def normalizar_valor(coluna, valor):
    valor = str(valor).strip()
    if "int" in tipo_coluna(coluna):
        return int(valor)
    if nome_coluna(coluna) == "status_ativo":
        return valor.upper()
    return valor


def validar_e_normalizar_dados(colunas, dados):
    dados_normalizados = {}

    for coluna in colunas:
        nome = nome_coluna(coluna)
        valor = dados.get(nome, "")

        if not valor_valido(coluna, valor):
            return False, f"Confira o campo: {nome_amigavel_coluna(nome)}.", {}

        dados_normalizados[nome] = normalizar_valor(coluna, valor)

    return True, "", dados_normalizados
