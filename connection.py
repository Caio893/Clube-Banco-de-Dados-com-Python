"""
connection.py

Centraliza os dados de conexão com o MySQL.
Se usuário, senha, banco ou porta mudarem, ajuste apenas o DB_CONFIG.
"""

import mysql.connector
from mysql.connector import Error


DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "sistema_aviacao",
    "port": 3306,
}


def conectar():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except Error as erro:
        print(f"Erro ao conectar com o MySQL: {erro}")
        return None
