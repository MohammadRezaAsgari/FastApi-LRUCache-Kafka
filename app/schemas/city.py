from pydantic import BaseModel, ConfigDict, Field


class CityIn(BaseModel):
    """Request body for upserting a city."""

    model_config = ConfigDict(str_strip_whitespace=True, populate_by_name=True)

    city: str = Field(min_length=1, max_length=255, alias="City")
    country_code: str = Field(min_length=1, max_length=8, alias="CountryCode")


class CityOut(BaseModel):
    """Response body for a city lookup."""

    model_config = ConfigDict(from_attributes=True)

    city: str
    country_code: str
