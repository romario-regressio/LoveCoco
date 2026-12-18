from pydantic import BaseModel, Field, RootModel


class GenreRequest(BaseModel):
    name: str = Field(min_length=1)


class GenreResponse(BaseModel):
    id: int
    name: str


class GenresResponse(RootModel[list[GenreResponse]]):
    pass
