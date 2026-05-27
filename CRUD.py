"""
CRUD.py

Concentra a lógica do sistema: ler a estrutura do banco, cadastrar, listar,
atualizar e deletar registros.
É usado pelo menu de terminal e pela interface NiceGUI.
"""

import re

from mysql.connector import Error

from connection import conectar
from validacoes import STATUS_OPTIONS, normalizar_valor, validar_e_normalizar_dados, valor_valido


IDENTIFICADOR_VALIDO = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

NOMES_COLUNAS = {
    "id_cia": "ID da Companhia",
    "id_aeronave": "ID da Aeronave",
    "cod_aeroporto": "Código do Aeroporto",
    "id_passageiro": "ID do Passageiro",
    "cod_voo": "Código do Voo",
    "cod_reserva": "Código da Reserva",
    "cnpj": "CNPJ",
    "email": "E-mail",
    "tel": "Telefone",
    "dt_nasc": "Data de Nascimento",
    "dt_reserva": "Data da Reserva",
    "data_aquisicao": "Data de Aquisição",
    "status_ativo": "Status Ativo",
    "hora_partida": "Hora de Partida",
    "hora_chegada": "Hora de Chegada",
    "cidade_origem": "Cidade de Origem",
    "cidade_destino": "Cidade de Destino",
}

NOMES_TABELAS = {
    "cia_aerea": "Companhia Aérea",
    "aeronave_cia": "Aeronave da Companhia",
}


def nome_amigavel_coluna(nome):
    return NOMES_COLUNAS.get(nome, nome.replace("_", " ").title())


def nome_amigavel_tabela(nome):
    return NOMES_TABELAS.get(nome, nome.replace("_", " ").title())


def valor_para_texto(valor):
    return "" if valor is None else str(valor)


def identificador(nome):
    if not IDENTIFICADOR_VALIDO.fullmatch(nome):
        raise ValueError(f"Identificador inválido: {nome}")
    return f"`{nome}`"


def consultar(sql, parametros=(), unico=False):
    conexao = conectar()
    if conexao is None:
        return None if unico else []

    cursor = None
    try:
        cursor = conexao.cursor()
        cursor.execute(sql, parametros)
        return cursor.fetchone() if unico else cursor.fetchall()
    except Error as erro:
        print(f"Erro na consulta SQL: {erro}")
        return None if unico else []
    finally:
        if cursor is not None:
            cursor.close()
        conexao.close()


def gravar(sql, parametros=()):
    conexao = conectar()
    if conexao is None:
        return False

    cursor = None
    try:
        cursor = conexao.cursor()
        cursor.execute(sql, parametros)
        conexao.commit()
        return True
    except Error as erro:
        conexao.rollback()
        print(f"Erro ao gravar no banco: {erro}")
        return False
    finally:
        if cursor is not None:
            cursor.close()
        conexao.close()


def listar_tabelas():
    return [linha[0] for linha in consultar("SHOW TABLES")]


def obter_colunas(tabela):
    return consultar(f"DESCRIBE {identificador(tabela)}")


def nome_coluna(coluna):
    return coluna[0]


def tipo_coluna(coluna):
    return str(coluna[1]).lower()


def chave_coluna(coluna):
    return coluna[3]


def extra_coluna(coluna):
    return str(coluna[5]).lower()


def campo_auto_incremento(coluna):
    return "auto_increment" in extra_coluna(coluna)


def obter_coluna_id(colunas):
    for coluna in colunas:
        if chave_coluna(coluna) == "PRI":
            return coluna
    return colunas[0] if colunas else None


def buscar_coluna(colunas, nome):
    return next((coluna for coluna in colunas if nome_coluna(coluna) == nome), None)


def campos_cadastro(tabela):
    return [coluna for coluna in obter_colunas(tabela) if not campo_auto_incremento(coluna)]


def campos_atualizacao(tabela):
    return [
        coluna
        for coluna in obter_colunas(tabela)
        if chave_coluna(coluna) != "PRI" and not campo_auto_incremento(coluna)
    ]


def exemplo_para_campo(coluna):
    exemplos = {
        "cod_reserva": "Ex.: R005",
        "cod_voo": "Ex.: G31001",
        "id_passageiro": "Ex.: 1",
        "id_aeronave": "Ex.: 1",
        "id_cia": "Ex.: 1",
        "cod_aeroporto": "Ex.: 1",
        "assento": "Ex.: 12A",
        "email": "Ex.: usuario@email.com",
        "tel": "Ex.: 84999999999",
        "cnpj": "Ex.: 111111111111110",
        "sigla": "Ex.: GRU",
    }
    nome = nome_coluna(coluna)
    tipo = tipo_coluna(coluna)

    if nome in exemplos:
        return exemplos[nome]
    if nome == "status_ativo":
        return "Selecione Sim ou Não"
    if "hora" in nome:
        return "Ex.: 0830"
    if "date" in tipo:
        return "Ex.: 2026-05-24"
    if "int" in tipo:
        return "Ex.: 1"
    return "Digite um texto"


def contar(sql, parametros=()):
    resultado = consultar(sql, parametros, unico=True)
    return int(resultado[0]) if resultado else 0


def registro_existe(tabela, coluna, valor):
    sql = f"SELECT COUNT(*) FROM {identificador(tabela)} WHERE {identificador(coluna)} = %s"
    return contar(sql, (valor,)) > 0


def listar_registros(tabela):
    return consultar(f"SELECT * FROM {identificador(tabela)}")


def buscar_registros_por_id(tabela, valor_id):
    colunas = obter_colunas(tabela)
    coluna_id = obter_coluna_id(colunas)
    if coluna_id is None:
        return []

    sql = (
        f"SELECT * FROM {identificador(tabela)} "
        f"WHERE {identificador(nome_coluna(coluna_id))} = %s"
    )
    return consultar(sql, (valor_id,))


def buscar_registro_por_id(tabela, valor_id):
    registros = buscar_registros_por_id(tabela, valor_id)
    return registros[0] if len(registros) == 1 else None


def valor_por_nome(colunas, valores, nome):
    for coluna, valor in zip(colunas, valores):
        if nome_coluna(coluna) == nome:
            return valor
    return ""


def validar_criacao_especial(tabela, dados):
    if tabela == "reserva":
        cod_reserva = dados.get("cod_reserva")
        id_passageiro = dados.get("id_passageiro")
        cod_voo = dados.get("cod_voo")
        assento = dados.get("assento")

        if registro_existe("reserva", "cod_reserva", cod_reserva):
            return "Já existe uma reserva com esse código."
        if not registro_existe("passageiro", "id_passageiro", id_passageiro):
            return "Não existe passageiro com esse ID."
        if not registro_existe("voo", "cod_voo", cod_voo):
            return "Não existe voo com esse código."
        if contar("SELECT COUNT(*) FROM reserva WHERE cod_voo = %s AND assento = %s", (cod_voo, assento)):
            return "Esse assento já está reservado nesse voo."

    if tabela == "voo":
        cod_voo = dados.get("cod_voo")
        cod_aeroporto = dados.get("cod_aeroporto")

        if registro_existe("voo", "cod_voo", cod_voo):
            return "Já existe um voo com esse código."
        if not registro_existe("aeroporto", "cod_aeroporto", cod_aeroporto):
            return "Não existe aeroporto com esse código."

    if tabela == "aeronave_cia":
        id_aeronave = dados.get("id_aeronave")
        id_cia = dados.get("id_cia")

        if not registro_existe("aeronave", "id_aeronave", id_aeronave):
            return "Não existe aeronave com esse ID."
        if not registro_existe("cia_aerea", "id_cia", id_cia):
            return "Não existe companhia aérea com esse ID."
        sql = "SELECT COUNT(*) FROM aeronave_cia WHERE id_aeronave = %s AND id_cia = %s"
        if contar(sql, (id_aeronave, id_cia)):
            return "Essa aeronave já está vinculada a essa companhia."

    return ""


def validar_atualizacao_especial(tabela, coluna_id, valor_id, coluna, novo_valor):
    nome = nome_coluna(coluna)

    if tabela == "reserva":
        if nome == "id_passageiro" and not registro_existe("passageiro", "id_passageiro", novo_valor):
            return "Não existe passageiro com esse ID."
        if nome == "cod_voo" and not registro_existe("voo", "cod_voo", novo_valor):
            return "Não existe voo com esse código."
        if nome in ("cod_voo", "assento"):
            colunas = obter_colunas("reserva")
            registro = buscar_registro_por_id("reserva", valor_id)
            if registro is None:
                return "Nenhum registro encontrado com esse ID."

            cod_voo = novo_valor if nome == "cod_voo" else valor_por_nome(colunas, registro, "cod_voo")
            assento = novo_valor if nome == "assento" else valor_por_nome(colunas, registro, "assento")
            sql = (
                "SELECT COUNT(*) FROM reserva "
                "WHERE cod_voo = %s AND assento = %s AND cod_reserva <> %s"
            )
            if contar(sql, (cod_voo, assento, valor_id)):
                return "Esse assento já está reservado nesse voo."

    if tabela == "voo" and nome == "cod_aeroporto":
        if not registro_existe("aeroporto", "cod_aeroporto", novo_valor):
            return "Não existe aeroporto com esse código."

    return ""


def validar_exclusao_especial(tabela, valor_id):
    regras = {
        "passageiro": (
            "SELECT COUNT(*) FROM reserva WHERE id_passageiro = %s",
            "Esse passageiro possui reserva. Delete a reserva primeiro.",
        ),
        "voo": (
            "SELECT COUNT(*) FROM reserva WHERE cod_voo = %s",
            "Esse voo possui reserva. Delete a reserva primeiro.",
        ),
        "aeroporto": (
            "SELECT COUNT(*) FROM voo WHERE cod_aeroporto = %s",
            "Esse aeroporto está sendo usado em um voo.",
        ),
        "aeronave": (
            "SELECT COUNT(*) FROM aeronave_cia WHERE id_aeronave = %s",
            "Essa aeronave está vinculada a uma companhia.",
        ),
        "cia_aerea": (
            "SELECT COUNT(*) FROM aeronave_cia WHERE id_cia = %s",
            "Essa companhia possui aeronave vinculada.",
        ),
    }

    if tabela not in regras:
        return ""

    sql, mensagem = regras[tabela]
    return mensagem if contar(sql, (valor_id,)) else ""


def cadastrar_registro(tabela, dados):
    colunas = campos_cadastro(tabela)
    if not colunas:
        return False, "Essa tabela não possui campos para cadastrar."

    valido, mensagem, dados_normalizados = validar_e_normalizar_dados(colunas, dados)
    if not valido:
        return False, mensagem

    mensagem = validar_criacao_especial(tabela, dados_normalizados)
    if mensagem:
        return False, mensagem

    campos = ", ".join(identificador(nome_coluna(coluna)) for coluna in colunas)
    marcadores = ", ".join(["%s"] * len(colunas))
    valores = [dados_normalizados[nome_coluna(coluna)] for coluna in colunas]
    sql = f"INSERT INTO {identificador(tabela)} ({campos}) VALUES ({marcadores})"

    if gravar(sql, valores):
        return True, "Registro cadastrado com sucesso."
    return False, "Erro ao cadastrar registro. Confira os dados."


def atualizar_registro(tabela, valor_id, coluna_nome, novo_valor):
    colunas = obter_colunas(tabela)
    coluna_id = obter_coluna_id(colunas)
    coluna = buscar_coluna(colunas, coluna_nome)

    if coluna_id is None or coluna is None:
        return False, "Não foi possível encontrar a coluna informada."
    if chave_coluna(coluna) == "PRI" or campo_auto_incremento(coluna):
        return False, "Essa coluna não deve ser atualizada por aqui."
    if not valor_valido(coluna_id, valor_id):
        return False, "Confira o ID digitado."
    if not valor_valido(coluna, novo_valor):
        return False, "Confira o novo valor."

    valor_id = normalizar_valor(coluna_id, valor_id)
    novo_valor = normalizar_valor(coluna, novo_valor)
    registros = buscar_registros_por_id(tabela, valor_id)

    if len(registros) == 0:
        return False, "Nenhum registro encontrado com esse ID."
    if len(registros) > 1:
        return False, "Esse ID encontrou mais de um registro. Atualização cancelada."

    mensagem = validar_atualizacao_especial(tabela, coluna_id, valor_id, coluna, novo_valor)
    if mensagem:
        return False, mensagem

    sql = (
        f"UPDATE {identificador(tabela)} SET {identificador(coluna_nome)} = %s "
        f"WHERE {identificador(nome_coluna(coluna_id))} = %s"
    )
    if gravar(sql, (novo_valor, valor_id)):
        return True, "Registro atualizado com sucesso."
    return False, "Erro ao atualizar registro."


def deletar_registro(tabela, valor_id):
    colunas = obter_colunas(tabela)
    coluna_id = obter_coluna_id(colunas)

    if coluna_id is None:
        return False, "Não foi possível encontrar o ID da tabela."
    if not valor_valido(coluna_id, valor_id):
        return False, "Confira o ID digitado."

    valor_id = normalizar_valor(coluna_id, valor_id)
    registros = buscar_registros_por_id(tabela, valor_id)

    if len(registros) == 0:
        return False, "Nenhum registro encontrado com esse ID."
    if len(registros) > 1:
        return False, "Esse ID encontrou mais de um registro. Exclusão cancelada."

    mensagem = validar_exclusao_especial(tabela, valor_id)
    if mensagem:
        return False, mensagem

    sql = f"DELETE FROM {identificador(tabela)} WHERE {identificador(nome_coluna(coluna_id))} = %s"
    if gravar(sql, (valor_id,)):
        return True, "Registro deletado com sucesso."
    return False, "Erro ao deletar registro. Talvez ele esteja sendo usado em outra tabela."


def buscar_passageiros_por_reserva():
    return consultar(
        "SELECT r.cod_reserva, r.assento, r.dt_reserva, "
        "p.id_passageiro, p.nome, p.email, p.tel, "
        "v.cod_voo, v.cidade_origem, v.cidade_destino "
        "FROM reserva r "
        "INNER JOIN passageiro p ON r.id_passageiro = p.id_passageiro "
        "LEFT JOIN voo v ON r.cod_voo = v.cod_voo "
        "ORDER BY r.cod_reserva, p.nome"
    )
