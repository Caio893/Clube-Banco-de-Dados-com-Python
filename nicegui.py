"""
nicegui.py

Executa o CRUD com interface web local em NiceGUI.
Monta telas, botões e tabelas; a lógica de banco fica no CRUD.py.
"""

import sys
from pathlib import Path

PASTA_PROJETO = Path(__file__).resolve().parent
CAMINHOS_ORIGINAIS = list(sys.path)
sys.path = [
    caminho
    for caminho in sys.path
    if Path(caminho or ".").resolve() != PASTA_PROJETO
]
from nicegui import ui
sys.path = CAMINHOS_ORIGINAIS

import CRUD as crud
import exportar


PORTA_NICEGUI = 8081


def pasta_downloads():
    pasta = Path.home() / "Downloads"
    return str(pasta if pasta.is_dir() else Path.cwd())


def notificar(sucesso, mensagem):
    ui.notify(mensagem, color="positive" if sucesso else "warning")


def criar_campo(coluna):
    label = crud.nome_amigavel_coluna(crud.nome_coluna(coluna))
    if crud.nome_coluna(coluna) == "status_ativo":
        return ui.select(crud.STATUS_OPTIONS, label=label, value="S").props("outlined dense options-dense").classes("w-full")

    campo = ui.input(label, placeholder=crud.exemplo_para_campo(coluna)).props("outlined dense").classes("w-full")
    if "int" in crud.tipo_coluna(coluna):
        campo.props("type=number")
    return campo


def iniciar_interface():
    ui.page_title("CRUD Sistema de Aviação")
    ui.query("body").classes("bg-gray-50")

    tabelas = crud.listar_tabelas()
    estado = {"campo_id_atualizar": None, "campo_id_deletar": None}

    def tabela_atual():
        return tabela_select.value

    def ir_para_atualizacao(valor_id):
        abas.set_value("Atualizar")
        paineis.set_value("Atualizar")
        campo = estado["campo_id_atualizar"]
        if campo is not None:
            campo.value = valor_id
            campo.update()

    def ir_para_delecao(valor_id):
        abas.set_value("Deletar")
        paineis.set_value("Deletar")
        campo = estado["campo_id_deletar"]
        if campo is not None:
            campo.value = valor_id
            campo.update()

    def montar_listagem():
        area_listar.clear()
        tabela = tabela_atual()
        colunas = crud.obter_colunas(tabela)
        registros = crud.listar_registros(tabela)
        coluna_id = crud.obter_coluna_id(colunas)
        indice_id = colunas.index(coluna_id) if coluna_id in colunas else 0

        colunas_ui = [
            {
                "name": crud.nome_coluna(coluna),
                "label": crud.nome_amigavel_coluna(crud.nome_coluna(coluna)),
                "field": crud.nome_coluna(coluna),
                "align": "left",
                "sortable": True,
            }
            for coluna in colunas
        ]

        linhas = []
        for numero, registro in enumerate(registros, start=1):
            linha = {
                crud.nome_coluna(coluna): crud.valor_para_texto(valor)
                for coluna, valor in zip(colunas, registro)
            }
            linha["__linha"] = str(numero)
            linha["__id_registro"] = crud.valor_para_texto(registro[indice_id]) if coluna_id else ""
            linhas.append(linha)

        with area_listar:
            ui.label(f"{len(linhas)} registro(s)").classes("text-subtitle1")
            area_selecao = ui.row().classes("w-full items-center gap-2")

            def mostrar_acoes(linha):
                area_selecao.clear()
                if not linha or not linha.get("__id_registro"):
                    return

                valor_id = linha["__id_registro"]
                texto_id = crud.nome_amigavel_coluna(crud.nome_coluna(coluna_id)) if coluna_id else "ID"
                with area_selecao:
                    ui.label(f"{texto_id}: {valor_id}").classes("text-weight-medium")
                    ui.button("Atualizar", icon="edit", on_click=lambda: ir_para_atualizacao(valor_id)).props("dense")
                    ui.button("Deletar", icon="delete", on_click=lambda: ir_para_delecao(valor_id)).props("dense color=negative")

            def selecionar_linha(evento):
                mostrar_acoes(evento.selection[0] if evento.selection else None)

            def clicar_linha(evento):
                linha = evento.args[0] if isinstance(evento.args, list) and evento.args else evento.args
                if linha:
                    tabela_registros.selected.clear()
                    tabela_registros.selected.append(linha)
                    tabela_registros.update()
                    mostrar_acoes(linha)

            tabela_registros = ui.table(
                columns=colunas_ui,
                rows=linhas,
                row_key="__linha",
                selection="single",
                on_select=selecionar_linha,
            ).props("flat bordered dense").classes("w-full")
            tabela_registros.on("rowClick", clicar_linha, js_handler="(evento, linha) => emit(linha)")

            if tabela == "reserva":
                montar_tabela_passageiros_reservas()

    def montar_tabela_passageiros_reservas():
        ui.separator().classes("my-4")
        ui.label("Passageiros vinculados às reservas").classes("text-subtitle1")
        linhas = [
            {
                "cod_reserva": crud.valor_para_texto(registro[0]),
                "assento": crud.valor_para_texto(registro[1]),
                "dt_reserva": crud.valor_para_texto(registro[2]),
                "id_passageiro": crud.valor_para_texto(registro[3]),
                "nome": crud.valor_para_texto(registro[4]),
                "email": crud.valor_para_texto(registro[5]),
                "tel": crud.valor_para_texto(registro[6]),
                "cod_voo": crud.valor_para_texto(registro[7]),
                "cidade_origem": crud.valor_para_texto(registro[8]),
                "cidade_destino": crud.valor_para_texto(registro[9]),
            }
            for registro in crud.buscar_passageiros_por_reserva()
        ]
        colunas = [
            {"name": "cod_reserva", "label": "Reserva", "field": "cod_reserva", "align": "left"},
            {"name": "assento", "label": "Assento", "field": "assento", "align": "left"},
            {"name": "dt_reserva", "label": "Data da Reserva", "field": "dt_reserva", "align": "left"},
            {"name": "id_passageiro", "label": "ID do Passageiro", "field": "id_passageiro", "align": "left"},
            {"name": "nome", "label": "Passageiro", "field": "nome", "align": "left"},
            {"name": "email", "label": "E-mail", "field": "email", "align": "left"},
            {"name": "tel", "label": "Telefone", "field": "tel", "align": "left"},
            {"name": "cod_voo", "label": "Voo", "field": "cod_voo", "align": "left"},
            {"name": "cidade_origem", "label": "Origem", "field": "cidade_origem", "align": "left"},
            {"name": "cidade_destino", "label": "Destino", "field": "cidade_destino", "align": "left"},
        ]
        ui.table(columns=colunas, rows=linhas).props("flat bordered dense").classes("w-full")

    def montar_cadastro():
        area_cadastrar.clear()
        campos = []

        with area_cadastrar:
            with ui.element("div").classes("w-full grid grid-cols-1 md:grid-cols-2 gap-3"):
                for coluna in crud.campos_cadastro(tabela_atual()):
                    campos.append((coluna, criar_campo(coluna)))

            def salvar():
                dados = {crud.nome_coluna(coluna): campo.value for coluna, campo in campos}
                sucesso, mensagem = crud.cadastrar_registro(tabela_atual(), dados)
                notificar(sucesso, mensagem)
                if sucesso:
                    for coluna, campo in campos:
                        campo.value = "S" if crud.nome_coluna(coluna) == "status_ativo" else ""
                        campo.update()
                    montar_listagem()

            ui.button("Cadastrar", icon="save", on_click=salvar).props("color=primary")

    def montar_atualizacao():
        area_atualizar.clear()
        colunas = crud.obter_colunas(tabela_atual())
        coluna_id = crud.obter_coluna_id(colunas)
        editaveis = crud.campos_atualizacao(tabela_atual())
        opcoes = {crud.nome_coluna(coluna): crud.nome_amigavel_coluna(crud.nome_coluna(coluna)) for coluna in editaveis}
        primeira_coluna = next(iter(opcoes), None)

        with area_atualizar:
            if not primeira_coluna or coluna_id is None:
                ui.label("Não há campos para atualizar nessa tabela.")
                return

            campo_id = ui.input("ID do registro", placeholder=crud.exemplo_para_campo(coluna_id)).props("outlined dense").classes("w-full")
            estado["campo_id_atualizar"] = campo_id
            campo_coluna = ui.select(opcoes, label="Coluna", value=primeira_coluna).props("outlined dense options-dense").classes("w-full")
            campo_valor = ui.input("Novo valor", placeholder="Informe o novo valor").props("outlined dense").classes("w-full")
            campo_status = ui.select(crud.STATUS_OPTIONS, label="Novo valor", value="S").props("outlined dense options-dense").classes("w-full")

            def ajustar_campo_valor(_=None):
                coluna = crud.buscar_coluna(colunas, campo_coluna.value)
                status = coluna is not None and crud.nome_coluna(coluna) == "status_ativo"
                campo_valor.set_visibility(not status)
                campo_status.set_visibility(status)

            ajustar_campo_valor()
            campo_coluna.on_value_change(ajustar_campo_valor)

            def salvar():
                novo_valor = campo_status.value if campo_coluna.value == "status_ativo" else campo_valor.value
                sucesso, mensagem = crud.atualizar_registro(tabela_atual(), campo_id.value, campo_coluna.value, novo_valor)
                notificar(sucesso, mensagem)
                if sucesso:
                    montar_listagem()

            ui.button("Atualizar", icon="edit", on_click=salvar).props("color=primary")

    def montar_delecao():
        area_deletar.clear()
        coluna_id = crud.obter_coluna_id(crud.obter_colunas(tabela_atual()))

        with area_deletar:
            if coluna_id is None:
                ui.label("Não foi possível encontrar o ID da tabela.")
                return

            campo_id = ui.input("ID do registro", placeholder=crud.exemplo_para_campo(coluna_id)).props("outlined dense").classes("w-full")
            estado["campo_id_deletar"] = campo_id

            def salvar():
                sucesso, mensagem = crud.deletar_registro(tabela_atual(), campo_id.value)
                notificar(sucesso, mensagem)
                if sucesso:
                    campo_id.value = ""
                    campo_id.update()
                    montar_listagem()

            ui.button("Deletar", icon="delete", on_click=salvar).props("color=negative")

    def atualizar_tela(_=None):
        montar_listagem()
        montar_cadastro()
        montar_atualizacao()
        montar_delecao()

    def abrir_exportacao():
        campo_pasta_exportacao.value = pasta_downloads()
        campo_pasta_exportacao.update()
        dialogo_exportacao.open()

    def salvar_exportacao():
        sucesso, mensagem = exportar.exportar_tabela(tabela_atual(), formato_exportacao.value, campo_pasta_exportacao.value)
        notificar(sucesso, mensagem)
        if sucesso:
            dialogo_exportacao.close()

    with ui.column().classes("w-full max-w-7xl mx-auto p-4 gap-4"):
        ui.label("CRUD Sistema de Aviação").classes("text-h4")

        if not tabelas:
            ui.label("Nenhuma tabela encontrada. Verifique o MySQL e o banco sistema_aviacao.").classes("text-negative")
            return

        with ui.row().classes("w-full items-end gap-3"):
            tabela_select = ui.select(
                {tabela: crud.nome_amigavel_tabela(tabela) for tabela in tabelas},
                label="Tabela",
                value=tabelas[0],
            ).props("outlined dense options-dense").classes("min-w-[260px]")
            ui.button("Listar", icon="refresh", on_click=atualizar_tela).props("color=primary")
            formato_exportacao = ui.select(exportar.FORMATOS_EXPORTACAO, label="Formato", value="CSV").props("outlined dense options-dense").classes("w-32")
            ui.button("Exportar", icon="download", on_click=abrir_exportacao)

        with ui.tabs().classes("w-full") as abas:
            aba_listar = ui.tab("Listar")
            aba_cadastrar = ui.tab("Cadastrar")
            aba_atualizar = ui.tab("Atualizar")
            aba_deletar = ui.tab("Deletar")

        with ui.tab_panels(abas, value=aba_listar).classes("w-full bg-white p-0") as paineis:
            with ui.tab_panel(aba_listar):
                area_listar = ui.column().classes("w-full gap-3")
            with ui.tab_panel(aba_cadastrar):
                area_cadastrar = ui.column().classes("w-full gap-3")
            with ui.tab_panel(aba_atualizar):
                area_atualizar = ui.column().classes("w-full gap-3 max-w-2xl")
            with ui.tab_panel(aba_deletar):
                area_deletar = ui.column().classes("w-full gap-3 max-w-2xl")

    with ui.dialog() as dialogo_exportacao:
        with ui.card().classes("w-full").style("max-width: 560px;"):
            ui.label("Exportar tabela").classes("text-h6")
            campo_pasta_exportacao = ui.input("Pasta de destino", value=pasta_downloads()).props("outlined dense").classes("w-full")
            with ui.row().classes("justify-between w-full"):
                ui.button("Projeto", icon="folder", on_click=lambda: campo_pasta_exportacao.set_value(str(Path.cwd())))
                ui.button("Downloads", icon="folder_open", on_click=lambda: campo_pasta_exportacao.set_value(pasta_downloads()))
            with ui.row().classes("justify-end w-full gap-2"):
                ui.button("Cancelar", on_click=dialogo_exportacao.close)
                ui.button("Salvar", icon="save", on_click=salvar_exportacao).props("color=primary")

    tabela_select.on_value_change(atualizar_tela)
    atualizar_tela()


if __name__ in {"__main__", "__mp_main__"}:
    iniciar_interface()
    ui.run(title="CRUD Sistema de Aviação", port=PORTA_NICEGUI, reload=False)
