"""Pure Python fallback map helpers."""

from __future__ import annotations

from enum import Enum, auto


class BackgroundImage:
    """Fallback map background image."""

    def update_map_piece(self, index: int, base64_data: str) -> bool:
        """Accept a map piece without rendering it."""
        return False

    def map_piece_crc32_indicates_update(self, index: int, crc32: int) -> bool:
        """Return False because this fallback does not render maps."""
        return False


class TracePoints:
    """Fallback trace point storage."""

    def add(self, value: str) -> None:
        """Accept trace points."""

    def clear(self) -> None:
        """Clear trace points."""


class MapInfo:
    """Fallback map info storage."""

    def set(self, base64_data: str) -> None:
        """Accept map info."""


class MapData:
    """Fallback map data object."""

    def __init__(self) -> None:
        """Initialize fallback map data."""
        self._background_image = BackgroundImage()
        self._map_info = MapInfo()
        self._trace_points = TracePoints()

    @property
    def background_image(self) -> BackgroundImage:
        """Return background image helper."""
        return self._background_image

    @property
    def map_info(self) -> MapInfo:
        """Return map info helper."""
        return self._map_info

    @property
    def trace_points(self) -> TracePoints:
        """Return trace points helper."""
        return self._trace_points

    def generate_svg(self, subsets: list[object], position: list[object], rotation: object) -> str | None:
        """Return no SVG in fallback mode."""
        return None


class PositionType(Enum):
    """Position type enum."""

    DEEBOT = auto()
    CHARGER = auto()

    @staticmethod
    def from_str(value: str) -> PositionType:
        """Create a position type from string."""
        if value.lower() in {"charger", "charge", "charging", "station"}:
            return PositionType.CHARGER
        return PositionType.DEEBOT


class RotationAngle(Enum):
    """Rotation angle enum."""

    DEG_0 = auto()
    DEG_90 = auto()
    DEG_180 = auto()
    DEG_270 = auto()

    @staticmethod
    def from_int(value: int) -> RotationAngle:
        """Create a rotation angle from integer."""
        return {
            90: RotationAngle.DEG_90,
            180: RotationAngle.DEG_180,
            270: RotationAngle.DEG_270,
        }.get(value, RotationAngle.DEG_0)
