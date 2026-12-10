"""Image API schemas."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ImageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    file_name: str
    species: str | None
    width: int
    height: int
    image_url: str


class ImageDetails(ImageResponse):
    created_at: datetime
    feature_version: str | None


class ImageVector(BaseModel):
    stored: list[float]
    scaled: bool
    before_scaling: list[float] | None = None
