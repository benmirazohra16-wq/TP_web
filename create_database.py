import sqlite3

connection = sqlite3.connect("pokedex.db")
cursor = connection.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS pokemon (
        number INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        name_fr TEXT NOT NULL,
        types TEXT NOT NULL, 
        image_url TEXT NOT NULL,
        height INTEGER NOT NULL,
        weight INTEGER NOT NULL,
        evolves_from_number INTEGER NULL
    )
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS pokemon_types (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        name_fr TEXT NOT NULL
    )
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS pokemon_evolutions (
        from_number INTEGER NOT NULL,
        to_number INTEGER NOT NULL,
        PRIMARY KEY (from_number, to_number)
    )
""")

cursor.execute("""
    DELETE FROM pokemon WHERE number = 25
    )
""")

connection.commit()
connection.close()
print("Base de données créée avec succès.")
