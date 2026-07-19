"""Pure Python fallback utility helpers."""

from __future__ import annotations

import base64
import lzma


def decompress_base64_data(value: str) -> bytes:
    """Decompress base64 data when possible."""
    data = base64.b64decode(value)
    try:
        return lzma.decompress(data)
    except lzma.LZMAError:
        return data
