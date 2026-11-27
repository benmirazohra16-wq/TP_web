from db.database import get_connection
from schemas.pokemon import Overview, Heaviest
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


def get_records_pokemon() -> Heaviest:
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "SELECT number,name_fr,weight FROM pokemon WHERE weight=(SELECT MAX(weight) FROM pokemon)"
    )
    rows = cursor.fetchall()[0]

    test = dict(rows)

    connection.close()

    print("---------------------> ", test)

    rows1 = cursor.fetchall()[1]
    rows2 = cursor.fetchone()[2]

    test1 = dict(rows1)
    test2 = dict(rows2)

    print("---------------------> ", test1)

    connection = get_connection()
    cursor = connection.cursor()
