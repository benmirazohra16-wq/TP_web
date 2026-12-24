from db.database import get_connection
import json


def get_pokemon_by_number(number: int):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM pokemon WHERE number = ?", (number,))
    row = cursor.fetchone()
    connection.close()

    if row is None:
        return None
    else:
        pokemon = dict(row)
        pokemon["types"] = json.loads(pokemon["types"])
        return pokemon


def get_type_by_name(type_name: str):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM pokemon_types WHERE name = ?", (type_name,))
    row = cursor.fetchone()
    connection.close()

    if row is None:
        return None
    else:
        return dict(row)


def get_all_pokemons():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM pokemon ORDER BY number")
    rows = cursor.fetchall()
    connection.close()

    pokemons = []
    for row in rows:
        pokemon = dict(row)
        pokemon["types"] = json.loads(pokemon["types"])
        pokemons.append(pokemon)
    return pokemons


def create_pokemon(pokemon: dict):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        INSERT INTO pokemon (number, name, name_fr, types, image_url, height, weight, evolves_from_number)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            pokemon["number"],
            pokemon["name"],
            pokemon["name_fr"],
            json.dumps(pokemon["types"], ensure_ascii=False),
            pokemon["image_url"],
            pokemon["height"],
            pokemon["weight"],
            pokemon["evolves_from_number"],
        ),
    )
    connection.commit()
    connection.close()

    return pokemon


def create_type(type_data: dict):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO pokemon_types (id, name, name_fr) VALUES (?, ?, ?)",
        (type_data["id"], type_data["name"], type_data["name_fr"]),
    )
    connection.commit()
    connection.close()

    return type_data


# ---------------------------------------------------------------------------
# 18. Statistiques
# ---------------------------------------------------------------------------
def count_pokemons():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) AS total FROM pokemon")
    total = cursor.fetchone()["total"]
    connection.close()
    return total


def count_pokemons_by_type():
    # json_each éclate la liste JSON des types : un Pokémon à 2 types
    # produit 2 lignes, donc il est compté dans chacun de ses types.
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""
        SELECT j.value AS type_name, COUNT(*) AS total
        FROM pokemon, json_each(pokemon.types) AS j
        GROUP BY j.value
        ORDER BY total DESC, j.value
        """)
    rows = cursor.fetchall()
    connection.close()
    return {row["type_name"]: row["total"] for row in rows}


def _get_record(column: str):
    # `column` vient uniquement du code (jamais de l'utilisateur)
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        f"SELECT number, name_fr, {column} FROM pokemon "
        f"ORDER BY {column} DESC, number ASC LIMIT 1"
    )
    row = cursor.fetchone()
    connection.close()
    return dict(row) if row is not None else None


def get_tallest_pokemon():
    return _get_record("height")


def get_heaviest_pokemon():
    return _get_record("weight")


def get_highest_number_pokemon():
    return _get_record("number")


# ---------------------------------------------------------------------------
# 19. Recherche avancée
# ---------------------------------------------------------------------------
def search_pokemons(
    name=None,
    type=None,
    min_height=None,
    max_height=None,
    min_weight=None,
    max_weight=None,
):
    # height est en cm ; weight est stocké en grammes, alors que
    # min_weight / max_weight sont fournis en kg.
    conditions = []
    params = []

    if name:
        conditions.append("name_fr LIKE ?")
        params.append(f"%{name}%")
    if type:
        conditions.append(
            "EXISTS (SELECT 1 FROM json_each(pokemon.types) "
            "WHERE json_each.value = ? COLLATE NOCASE)"
        )
        params.append(type)
    if min_height is not None:
        conditions.append("height >= ?")
        params.append(min_height)
    if max_height is not None:
        conditions.append("height <= ?")
        params.append(max_height)
    if min_weight is not None:
        conditions.append("weight >= ?")
        params.append(min_weight * 1000)
    if max_weight is not None:
        conditions.append("weight <= ?")
        params.append(max_weight * 1000)

    query = "SELECT * FROM pokemon"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY number"

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(query, params)
    rows = cursor.fetchall()
    connection.close()

    pokemons = []
    for row in rows:
        pokemon = dict(row)
        pokemon["types"] = json.loads(pokemon["types"])
        pokemons.append(pokemon)
    return pokemons


# ---------------------------------------------------------------------------
# 20. Évolutions
# ---------------------------------------------------------------------------
def create_evolutions(relations: list[tuple[int, int]]):
    # INSERT OR IGNORE + index unique => pas de doublons
    connection = get_connection()
    cursor = connection.cursor()
    cursor.executemany(
        "INSERT OR IGNORE INTO pokemon_evolutions (from_number, to_number) VALUES (?, ?)",
        relations,
    )
    connection.commit()
    connection.close()


def get_previous_evolution_number(number: int):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "SELECT from_number FROM pokemon_evolutions WHERE to_number = ? LIMIT 1",
        (number,),
    )
    row = cursor.fetchone()
    connection.close()
    return row["from_number"] if row is not None else None


def get_next_evolution_numbers(number: int):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "SELECT to_number FROM pokemon_evolutions WHERE from_number = ? ORDER BY to_number",
        (number,),
    )
    rows = cursor.fetchall()
    connection.close()
    return [row["to_number"] for row in rows]


# ---------------------------------------------------------------------------
# Attaques
# ---------------------------------------------------------------------------
def get_attack_by_id(attack_id: int):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM attacks WHERE id = ?", (attack_id,))
    row = cursor.fetchone()
    connection.close()
    return dict(row) if row is not None else None


def create_attack(attack: dict):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        INSERT OR IGNORE INTO attacks (id, name, name_fr, type, power, accuracy, pp)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            attack["id"],
            attack["name"],
            attack["name_fr"],
            attack["type"],
            attack["power"],
            attack["accuracy"],
            attack["pp"],
        ),
    )
    connection.commit()
    connection.close()
    return attack


def link_pokemon_attack(pokemon_id: int, attack_id: int):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "INSERT OR IGNORE INTO pokemon_attacks (pokemon_id, attack_id) VALUES (?, ?)",
        (pokemon_id, attack_id),
    )
    connection.commit()
    connection.close()


def get_attacks_by_pokemon(number: int):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        SELECT a.* FROM attacks a
        JOIN pokemon_attacks pa ON pa.attack_id = a.id
        WHERE pa.pokemon_id = ?
        ORDER BY a.id
        """,
        (number,),
    )
    rows = cursor.fetchall()
    connection.close()
    return [dict(row) for row in rows]


def get_pokemons_by_attack(attack_id: int):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        SELECT p.* FROM pokemon p
        JOIN pokemon_attacks pa ON pa.pokemon_id = p.number
        WHERE pa.attack_id = ?
        ORDER BY p.number
        """,
        (attack_id,),
    )
    rows = cursor.fetchall()
    connection.close()

    pokemons = []
    for row in rows:
        pokemon = dict(row)
        pokemon["types"] = json.loads(pokemon["types"])
        pokemons.append(pokemon)
    return pokemons


# ---------------------------------------------------------------------------
# 22. Balls
# ---------------------------------------------------------------------------
def create_ball(ball: dict):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        INSERT OR REPLACE INTO balls (id, name, name_fr, purchase_price, sell_price)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            ball["id"],
            ball["name"],
            ball["name_fr"],
            ball["purchase_price"],
            ball["sell_price"],
        ),
    )
    connection.commit()
    connection.close()
    return ball


def get_all_balls():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM balls ORDER BY id")
    rows = cursor.fetchall()
    connection.close()
    return [dict(row) for row in rows]
