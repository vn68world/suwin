"""Read WebP dimensions without requiring an image-processing dependency."""
from functools import lru_cache


@lru_cache(maxsize=None)
def webp_size(path):
    if path.suffix.lower() != ".webp" or not path.is_file():
        return None
    with path.open("rb") as image:
        header = image.read(12)
        if header[:4] != b"RIFF" or header[8:12] != b"WEBP":
            return None
        while True:
            chunk = image.read(8)
            if len(chunk) != 8:
                return None
            kind = chunk[:4]
            length = int.from_bytes(chunk[4:], "little")
            data = image.read(min(length, 10))
            if kind == b"VP8X" and len(data) >= 10:
                return (1 + int.from_bytes(data[4:7], "little"),
                        1 + int.from_bytes(data[7:10], "little"))
            if kind == b"VP8L" and len(data) >= 5 and data[0] == 0x2F:
                bits = int.from_bytes(data[1:5], "little")
                return (1 + (bits & 0x3FFF), 1 + ((bits >> 14) & 0x3FFF))
            if kind == b"VP8 " and len(data) >= 10 and data[3:6] == b"\x9d\x01\x2a":
                return (int.from_bytes(data[6:8], "little") & 0x3FFF,
                        int.from_bytes(data[8:10], "little") & 0x3FFF)
            image.seek(length - len(data) + (length & 1), 1)
