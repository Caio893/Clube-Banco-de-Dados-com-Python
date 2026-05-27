"""
exportar.py

Exporta uma tabela do banco para CSV, JSON ou XML.
Recebe os dados do CRUD.py e cuida apenas da criação dos arquivos.
"""

import csv
import json
import xml.etree.ElementTree as ET
from pathlib import Path

import CRUD as crud


FORMATOS_EXPORTACAO = ["CSV", "JSON", "XML"]


def montar_linhas_exportacao(colunas, registros):
    linhas = []
    for registro in registros:
        linhas.append({
            crud.nome_amigavel_coluna(crud.nome_coluna(coluna)): crud.valor_para_texto(valor)
            for coluna, valor in zip(colunas, registro)
        })
    return linhas


def montar_caminho_exportacao(tabela, formato, pasta_destino):
    formato = str(formato).upper()
    pasta = Path(str(pasta_destino or ".").strip()).expanduser().resolve()

    if formato not in FORMATOS_EXPORTACAO:
        return False, "Formato de exportação inválido.", None
    if not pasta.is_dir():
        return False, "Pasta de destino não encontrada.", None

    caminho = pasta / f"exportacao_{tabela}.{formato.lower()}"
    return True, "", caminho


def exportar_csv(caminho, colunas, registros):
    with caminho.open("w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.writer(arquivo, delimiter=";")
        escritor.writerow([crud.nome_amigavel_coluna(crud.nome_coluna(coluna)) for coluna in colunas])

        for registro in registros:
            escritor.writerow([crud.valor_para_texto(valor) for valor in registro])


def exportar_json(caminho, colunas, registros):
    with caminho.open("w", encoding="utf-8") as arquivo:
        json.dump(montar_linhas_exportacao(colunas, registros), arquivo, ensure_ascii=False, indent=4)


def exportar_xml(caminho, colunas, registros):
    raiz = ET.Element("registros")

    for registro in registros:
        item = ET.SubElement(raiz, "registro")
        for coluna, valor in zip(colunas, registro):
            campo = ET.SubElement(item, crud.nome_coluna(coluna))
            campo.text = crud.valor_para_texto(valor)

    arvore = ET.ElementTree(raiz)
    ET.indent(arvore, space="    ")
    arvore.write(caminho, encoding="utf-8", xml_declaration=True)


EXPORTADORES = {
    "CSV": exportar_csv,
    "JSON": exportar_json,
    "XML": exportar_xml,
}


def exportar_tabela(tabela, formato, pasta_destino="."):
    formato = str(formato).upper()
    colunas = crud.obter_colunas(tabela)
    registros = crud.listar_registros(tabela)
    caminho_valido, mensagem, caminho = montar_caminho_exportacao(tabela, formato, pasta_destino)

    if not caminho_valido:
        return False, mensagem
    if not colunas:
        return False, "A tabela não possui colunas para exportar."

    try:
        EXPORTADORES[formato](caminho, colunas, registros)
        return True, f"Arquivo criado: {caminho}"
    except OSError:
        return False, "Erro ao salvar o arquivo de exportação."
