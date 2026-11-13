import json

from db.database import get_connection

COLUMNS = "number, name, name_fr, types, image_url, height, weight, evolves_from_number"


def get_pokemon_by_number(number: int) -> dict | None:
    connection = get_connection()
    try:
        row = connection.execute(
            f"SELECT {COLUMNS} FROM pokemon WHERE number = ?", (number,)
        ).fetchone()
    finally:
        connection.close()

    if row is None:
        return None

    return {"number": row[0],"name": row[1],"name_fr": row[2],"types": json.loads(row[3]), "image_url": row[4],"height": row[5],"weight": row[6],"evolves_from_number": row[7],}


def save_pokemon(pokemon: dict) -> None:
    connection = get_connection()
    try:
        connection.execute(
            f"INSERT INTO pokemon ({COLUMNS}) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                pokemon["number"],pokemon["name"],pokemon["name_fr"],json.dumps(pokemon["types"], ensure_ascii=False), pokemon["image_url"],pokemon["height"],pokemon["weight"],pokemon["evolves_from_number"],
            ),
        )
        connection.commit()
    finally:
        connection.close()