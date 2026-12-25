
from pydantic import BaseModel, Field


class OrderCreate(BaseModel):
    customer_id: str
    restaurant_id: str
    total: float = Field(gt=0)

    restaurant_lat: float = Field(ge=-90, le=90)
    restaurant_lon: float = Field(ge=-180, le=180)

    customer_lat: float = Field(ge=-90, le=90)
    customer_lon: float = Field(ge=-180, le=180)


class RiderCreate(BaseModel):
    name: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    capacity: int = Field(gt=0)


class LocationUpdate(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class OrderStatusUpdate(BaseModel):
    status: str
