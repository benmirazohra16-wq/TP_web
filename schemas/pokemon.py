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


class FilterParams(BaseModel):
    name: str | None = None
    type: str | None = None
    min_height: int | None = None
    max_height: int | None = None
    min_weight: float | None = None
    max_weight: float | None = None


class SearchResult(BaseModel):
    number: int
    name_fr: str
    types: list[str]
    height: int
    weight: int


class SearchResponse(BaseModel):
    count: int
    results: list[SearchResult]


class EvolutionNode(BaseModel):
    number: int
    name: str
    evolutions: list["EvolutionNode"] = []
