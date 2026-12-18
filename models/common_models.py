from pydantic import BaseModel, ConfigDict, Field


class PaginationQuery(BaseModel):
    page: int = Field(default=1, ge=1)
    pageSize: int = Field(default=10, ge=1)


class PageResponse(BaseModel):
    count: int
    page: int
    pageSize: int
    pageCount: int


class MessageResponse(BaseModel):
    message: str


class ErrorResponse(BaseModel):
    message: str | list[str]
    error: str
    statusCode: int


class EmptyResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
