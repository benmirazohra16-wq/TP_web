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

# 20.1 Table pivot des évolutions
cursor.execute("""
    CREATE TABLE IF NOT EXISTS pokemon_evolutions (
        from_number INTEGER NOT NULL,
        to_number INTEGER NOT NULL
    )
""")

# Empêche les doublons dans les relations d'évolution
cursor.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS idx_pokemon_evolutions_unique
    ON pokemon_evolutions (from_number, to_number)
""")

# Attaques
cursor.execute("""
    CREATE TABLE IF NOT EXISTS attacks (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        name_fr TEXT NOT NULL,
        type TEXT NOT NULL,
        power INTEGER NULL,
        accuracy INTEGER NULL,
        pp INTEGER NULL
    )
""")

# Pivot : quelles attaques connaît quel Pokémon
cursor.execute("""
    CREATE TABLE IF NOT EXISTS pokemon_attacks (
        pokemon_id INTEGER NOT NULL,
        attack_id INTEGER NOT NULL,
        PRIMARY KEY (pokemon_id, attack_id)
    )
""")

# 22. Balls
cursor.execute("""
    CREATE TABLE IF NOT EXISTS balls (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        name_fr TEXT NOT NULL,
        purchase_price INTEGER NOT NULL,
        sell_price INTEGER NOT NULL
    )
""")

connection.commit()
connection.close()
print("Base de données créée avec succès.")
