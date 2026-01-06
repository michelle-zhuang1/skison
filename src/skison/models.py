"""Ski pass models for Ikon Base and Epic Local passes."""

from abc import ABC
from datetime import date
from enum import StrEnum

from pydantic import BaseModel, Field


class Season(StrEnum):
    """Ski season identifier."""

    Y24_25 = "24/25"
    Y25_26 = "25/26"


class PassType(StrEnum):
    """Type of ski pass."""

    IKON_BASE = "ikon_base"
    EPIC_LOCAL = "epic_local"


class Location(BaseModel):
    """Location with city, state/province, and country."""

    city: str
    state: str
    country: str


class TerrainStats(BaseModel):
    """Terrain statistics for a ski resort."""

    vertical_drop_ft: int
    skiable_acres: int
    trail_count: int
    lift_count: int
    beginner_pct: int  # 0-100
    intermediate_pct: int  # 0-100
    advanced_pct: int  # 0-100


class SnowStats(BaseModel):
    """Snow and elevation statistics for a ski resort."""

    avg_annual_snowfall_in: int
    base_elevation_ft: int
    summit_elevation_ft: int
    season_start: date | None = None  # Typical opening date
    season_end: date | None = None  # Typical closing date


class Resort(BaseModel):
    """A ski resort with location and pass access information."""

    name: str
    location: Location
    pass_type: PassType
    max_days: int | None = None
    blackout_dates: list[date] = []
    terrain: TerrainStats | None = None
    snow: SnowStats | None = None
    website: str | None = None

    @property
    def is_unlimited(self) -> bool:
        """Returns True if this resort has unlimited days access."""
        return self.max_days is None


class SkiPass(BaseModel, ABC):
    """Abstract base class for ski passes."""

    season: Season
    pass_type: PassType
    resorts: list[Resort] = []


class IkonBasePass(SkiPass):
    """Ikon Base Pass with access to Ikon partner resorts."""

    pass_type: PassType = Field(default=PassType.IKON_BASE, frozen=True)


class EpicLocalPass(SkiPass):
    """Epic Local Pass with access to Vail Resorts properties."""

    pass_type: PassType = Field(default=PassType.EPIC_LOCAL, frozen=True)
