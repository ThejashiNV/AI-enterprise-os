"""Time-ordered UUID generation (UUIDv7).

Uses the stdlib `uuid.uuid7()` when available (Python 3.14+) and falls
back to an RFC 9562-compliant implementation otherwise, so the same id
strategy holds across interpreter versions and deployment images.
"""

import os
import time
import uuid


def new_id() -> uuid.UUID:
    generator = getattr(uuid, "uuid7", None)
    if generator is not None:
        return generator()

    unix_ms = int(time.time() * 1000)
    rand = os.urandom(10)
    raw = bytearray(unix_ms.to_bytes(6, "big") + rand)
    raw[6] = (raw[6] & 0x0F) | 0x70  # version 7
    raw[8] = (raw[8] & 0x3F) | 0x80  # RFC 4122 variant
    return uuid.UUID(bytes=bytes(raw))
