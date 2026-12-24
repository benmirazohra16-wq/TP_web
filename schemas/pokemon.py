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


# 19. Recherche avancée
class SearchResult(BaseModel):
    number: int
    name_fr: str
    types: list[str]
    height: int
    weight: int


class SearchResponse(BaseModel):
    count: int
    results: list[SearchResult]


# Attaques
class Attack(BaseModel):
    id: int
    name: str
    name_fr: str
    type: str
    power: int | None = None
    accuracy: int | None = None
    pp: int | None = None


class Ball(BaseModel):
    id: int
    name: str
    name_fr: str
    purchase_price: int
    sell_price: int
