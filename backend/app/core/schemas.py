import uuid
from decimal import Decimal
from typing import Annotated, Any

from pydantic import BaseModel, Field, PlainSerializer


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: Any | None = None


ERROR_RESPONSES = {
    404: {"model": ErrorResponse},
    409: {"model": ErrorResponse},
    422: {"model": ErrorResponse},
}


class HealthRead(BaseModel):
    status: str
    database: str


ERROR_RESPONSES_UNAVAILABLE = {503: {"model": ErrorResponse}}

_as_json_number = PlainSerializer(float, return_type=float, when_used="json")

# Kilograms entered by the user: non-negative, fits Numeric(6, 2); serialized as a JSON number.
WeightKg = Annotated[Decimal, Field(ge=0, le=Decimal("9999.99"), decimal_places=2), _as_json_number]
# Kilograms computed by the API (volume, 1RM): no bounds; serialized as a JSON number.
KilogramsTotal = Annotated[Decimal, _as_json_number]


class Page[ItemT](BaseModel):
    items: list[ItemT]
    total: int
    page: int
    page_size: int


class PageParams(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=100)

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


class OrderRequest(BaseModel):
    ids: list[uuid.UUID] = Field(min_length=1)
