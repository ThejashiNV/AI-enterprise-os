"""Temporal client connection helper."""

from temporalio.client import Client

from src.config import get_settings


async def connect() -> Client:
    s = get_settings()
    return await Client.connect(
        f"{s.temporal_host}:{s.temporal_port}",
        namespace=s.temporal_namespace,
    )
