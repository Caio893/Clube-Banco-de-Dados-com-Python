"""
menu.py

Executa o CRUD pelo terminal.
Coleta dados com input, chama funções do CRUD.py e exibe o resultado.
python -m pip install -r requirements.txt
py -m pip install -r requirements.txt
"""

import CRUD as crud
import exportar


def pedir_inteiro(mensagem, minimo=None, maximo=None):
    while True:
        valor = input(mensagem).strip()
        if valor.isdigit():
            numero = int(valor)
            if (minimo is None or numero >= minimo) and (maximo is None or numero <= maximo):
                return numero
        print("Opção inválida.")


def confirmar(mensagem):
    return input(f"{mensagem} Digite S para confirmar: ").strip().upper() == "S"


def escolher_tabela():
    tabelas = crud.listar_tabelas()
    if not tabelas:
        print("Nenhuma tabela encontrada. Verifique a conexão e o banco.")
        return None

    print("\nEscolha uma tabela:")
    for indice, tabela in enumerate(tabelas, start=1):
        print(f"{indice} - {crud.nome_amigavel_tabela(tabela)}")
    print(f"{len(tabelas) + 1} - Voltar")

    opcao = pedir_inteiro("\nDigite a opção: ", 1, len(tabelas) + 1)
    return None if opcao == len(tabelas) + 1 else tabelas[opcao - 1]


def pedir_valor(coluna):
    nome = crud.nome_amigavel_coluna(crud.nome_coluna(coluna))
    exemplo = crud.exemplo_para_campo(coluna)

    while True:
        valor = input(f"{nome} ({exemplo}): ").strip()
        if crud.valor_valido(coluna, valor):
            return valor
        print("Valor inválido. Tente novamente.")


def mostrar_registros(tabela, registros):
    colunas = crud.obter_colunas(tabela)
    if not registros:
        print("Nenhum registro encontrado.")
        return

    for registro in registros:
        print("-" * 50)
        for coluna, valor in zip(colunas, registro):
            nome = crud.nome_amigavel_coluna(crud.nome_coluna(coluna))
            print(f"{nome}: {crud.valor_para_texto(valor)}")
    print("-" * 50)


def cadastrar():
    tabela = escolher_tabela()
    if tabela is None:
        return

    dados = {}
    print("\nPreencha os campos do cadastro.")
    for coluna in crud.campos_cadastro(tabela):
        dados[crud.nome_coluna(coluna)] = pedir_valor(coluna)

    if not confirmar("Deseja cadastrar esse registro?"):
        print("Operação cancelada.")
        return

    sucesso, mensagem = crud.cadastrar_registro(tabela, dados)
    print(mensagem)


def listar():
    tabela = escolher_tabela()
    if tabela is None:
        return

    colunas = crud.obter_colunas(tabela)
    coluna_id = crud.obter_coluna_id(colunas)

    print("\n1 - Mostrar todos")
    print("2 - Buscar por ID")
    print("3 - Voltar")
    opcao = pedir_inteiro("\nDigite a opção: ", 1, 3)

    if opcao == 1:
        mostrar_registros(tabela, crud.listar_registros(tabela))
    elif opcao == 2 and coluna_id is not None:
        valor_id = pedir_valor(coluna_id)
        mostrar_registros(tabela, crud.buscar_registros_por_id(tabela, valor_id))


def atualizar():
    tabela = escolher_tabela()
    if tabela is None:
        return

    mostrar_registros(tabela, crud.listar_registros(tabela))
    colunas = crud.obter_colunas(tabela)
    coluna_id = crud.obter_coluna_id(colunas)
    colunas_editaveis = crud.campos_atualizacao(tabela)

    if coluna_id is None or not colunas_editaveis:
        print("Não há campos para atualizar nessa tabela.")
        return

    valor_id = pedir_valor(coluna_id)

    print("\nEscolha a coluna que deseja atualizar:")
    for indice, coluna in enumerate(colunas_editaveis, start=1):
        print(f"{indice} - {crud.nome_amigavel_coluna(crud.nome_coluna(coluna))}")
    print(f"{len(colunas_editaveis) + 1} - Voltar")

    opcao = pedir_inteiro("\nDigite a opção: ", 1, len(colunas_editaveis) + 1)
    if opcao == len(colunas_editaveis) + 1:
        return

    coluna = colunas_editaveis[opcao - 1]
    novo_valor = pedir_valor(coluna)

    if not confirmar("Deseja atualizar esse registro?"):
        print("Operação cancelada.")
        return

    sucesso, mensagem = crud.atualizar_registro(tabela, valor_id, crud.nome_coluna(coluna), novo_valor)
    print(mensagem)


def deletar():
    tabela = escolher_tabela()
    if tabela is None:
        return

    mostrar_registros(tabela, crud.listar_registros(tabela))
    coluna_id = crud.obter_coluna_id(crud.obter_colunas(tabela))
    if coluna_id is None:
        print("Não foi possível encontrar o ID da tabela.")
        return

    valor_id = pedir_valor(coluna_id)
    if not confirmar("Tem certeza que deseja deletar esse registro?"):
        print("Operação cancelada.")
        return

    sucesso, mensagem = crud.deletar_registro(tabela, valor_id)
    print(mensagem)


def exportar():
    tabela = escolher_tabela()
    if tabela is None:
        return

    print("\nEscolha o formato:")
    for indice, formato in enumerate(exportar.FORMATOS_EXPORTACAO, start=1):
        print(f"{indice} - {formato}")
    print(f"{len(exportar.FORMATOS_EXPORTACAO) + 1} - Voltar")

    opcao = pedir_inteiro("\nDigite a opção: ", 1, len(exportar.FORMATOS_EXPORTACAO) + 1)
    if opcao == len(exportar.FORMATOS_EXPORTACAO) + 1:
        return

    pasta = input("Pasta de destino (ENTER para usar a pasta atual): ").strip() or "."
    sucesso, mensagem = exportar.exportar_tabela(tabela, exportar.FORMATOS_EXPORTACAO[opcao - 1], pasta)
    print(mensagem)


def main():
    while True:
        print("\n===== CRUD Sistema de Aviação =====")
        print("1 - Cadastrar")
        print("2 - Listar/consultar")
        print("3 - Atualizar")
        print("4 - Deletar")
        print("5 - Exportar")
        print("6 - Sair")

        opcao = pedir_inteiro("\nEscolha uma opção: ", 1, 6)

        if opcao == 1:
            cadastrar()
        elif opcao == 2:
            listar()
        elif opcao == 3:
            atualizar()
        elif opcao == 4:
            deletar()
        elif opcao == 5:
            exportar()
        else:
            print("Programa encerrado.")
            break


if __name__ == "__main__":
    main()
