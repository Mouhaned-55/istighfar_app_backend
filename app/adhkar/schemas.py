from typing import Annotated, Any

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
)

# Shared rule for dhikr text: trimmed, 1-200 characters after trimming.
DhikrText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)
]


class Dhikr(BaseModel):
    # Lets Pydantic build a Dhikr from a database row (DhikrModel).
    model_config = ConfigDict(from_attributes=True)

    id: int
    text: str
    transliteration: str | None = None
    target_count: int | None = None


class DhikrCreate(BaseModel):
    """Request body for creating a dhikr. The id is assigned by the server."""

    text: DhikrText
    transliteration: str | None = None
    target_count: int = Field(default=33, gt=0)


class DhikrUpdate(BaseModel):
    """Request body for a partial update. Only the fields sent are changed."""

    text: DhikrText | None = None
    transliteration: str | None = None
    target_count: int | None = Field(default=None, gt=0)

    @field_validator("text", "target_count", mode="before")
    @classmethod
    def reject_explicit_null(cls, value: Any) -> Any:
        # Leaving the field out is fine; sending null is not.
        if value is None:
            raise ValueError("may be omitted but cannot be null")
        return value
