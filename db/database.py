import sqlite3


# on ouvre la base, on l'appelle quand on en a besoin
def get_connection():
    connection = sqlite3.connect("pokedex.db")
    connection.row_factory = sqlite3.Row

    return connection