from db.database import get_connection
from schemas.pokemon import Overview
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


def get_max_number_pokemon() -> Overview:
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(""" SELECT COUNT(*) FROM pokemon ORDER BY number DESC LIMIT 1""")

    rows = cursor.fetchone()[0]
    connection.close()

    print(rows)

    discovered = rows
    remaining = 151 - rows
    completion_pourcentage = (rows / 151) * 100

    print(discovered, remaining, completion_pourcentage)

    return Overview(
        discovered=discovered,
        remaining=remaining,
        completion_pourcentage=completion_pourcentage,
    )


def get_type_number_pokemon() -> dict[str, int]:
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT types FROM pokemon")
    rows = cursor.fetchall()
    connection.close()

    type_counts = {}

    for row in rows:
        for t in json.loads(row[0]):
            type_counts[t] = type_counts.get(t, 0) + 1

    return type_counts


def _get_record(column: str):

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


def get_plage_pokemon():
    pass


def search_pokemons(
    name=None,
    type=None,
    min_height=None,
    max_height=None,
    min_weight=None,
    max_weight=None,
):
    """Recherche multicritères (taille en cm, poids en kg dans les paramètres)."""
    conditions = []
    params = []

    if name:
        escaped = name.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        conditions.append("name_fr LIKE ? ESCAPE '\\'")
        params.append(f"%{escaped}%")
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
        params.append(min_weight * 1000)  # kg -> g (poids stocké en grammes)
    if max_weight is not None:
        conditions.append("weight <= ?")
        params.append(max_weight * 1000)

    query = "SELECT number, name_fr, types, height, weight FROM pokemon"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY number"

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(query, params)
    rows = cursor.fetchall()
    connection.close()

    results = []
    for row in rows:
        pokemon = dict(row)
        pokemon["types"] = json.loads(pokemon["types"])
        results.append(pokemon)
    return results


def create_evolutions(relations: list[tuple[int, int]]):
    """Enregistre les relations (from, to) ; les doublons sont ignorés."""
    connection = get_connection()
    cursor = connection.cursor()
    cursor.executemany(
        "INSERT OR IGNORE INTO pokemon_evolutions (from_number, to_number) VALUES (?, ?)",
        relations,
    )
    connection.commit()
    connection.close()


def get_evolution_tree(number: int) -> dict:
    """Reconstruit l'arbre d'évolution complet à partir de la table pivot."""
    connection = get_connection()
    cursor = connection.cursor()

    def get_name(n: int) -> str:
        cursor.execute("SELECT name_fr FROM pokemon WHERE number = ?", (n,))
        row = cursor.fetchone()
        return row["name_fr"] if row is not None else "?"

    # 1. Remonter jusqu'à la racine de la chaîne
    root = number
    seen = {root}
    while True:
        cursor.execute(
            "SELECT from_number FROM pokemon_evolutions WHERE to_number = ?", (root,)
        )
        row = cursor.fetchone()
        if row is None or row["from_number"] in seen:
            break
        root = row["from_number"]
        seen.add(root)

    # 2. Redescendre en conservant les ramifications
    def build(n: int, visited: set) -> dict:
        cursor.execute(
            "SELECT to_number FROM pokemon_evolutions WHERE from_number = ? "
            "ORDER BY to_number",
            (n,),
        )
        children = [r["to_number"] for r in cursor.fetchall()]
        return {
            "number": n,
            "name": get_name(n),
            "evolutions": [
                build(c, visited | {n}) for c in children if c not in visited
            ],
        }

    tree = build(root, set())
    connection.close()
    return tree
