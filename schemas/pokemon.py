from pydantic import BaseModel


class Pokemon(BaseModel):
    number: int
    name: str
    name_fr: str
    types: list[str]
    image_url: str
    height: int
    weight: int
    evolves_from_number: int | None = None


# p = Pokemon(number=1, name="bulbasaur", name_fr="Bulbizarre",
#           types=["Plante", "Poison"], image_url="x",
#          height=70, weight=6900,evolves_from_number=None)
# print(p)


class Overview(BaseModel):
    discovered: int
    remaining: int
    completion_pourcentage: float


class dict[str, int](BaseModel):
    type: str
    type_count: int


class Heaviest(BaseModel):
    number: int
    name_fr: str
    weight: int
