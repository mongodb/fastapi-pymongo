"""Client lifecycle wired to FastAPI's lifespan, exposed via dependency injection."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from importlib.metadata import version
from typing import TYPE_CHECKING, Any

from fastapi import FastAPI, Request
from pymongo import AsyncMongoClient
from pymongo.driver_info import DriverInfo

from fastapi_pymongo.settings import MongoSettings

if TYPE_CHECKING:
    from pymongo.asynchronous.database import AsyncDatabase

_STATE_KEY = "fastapi_pymongo_client"

# Internal: tags clients this package creates, for server-side logs and
# $currentOp.clientMetadata.driver.name. Not exposed to library consumers.
# Set via the `driver` argument at construction (see beanie.py for why:
# metadata set after construction, e.g. via append_metadata, doesn't
# reliably reach the server).
_DRIVER_METADATA = DriverInfo(name="fastapi-pymongo", version=version("fastapi-pymongo"))


def mongo_lifespan(
    settings: MongoSettings,
) -> Callable[[FastAPI], AbstractAsyncContextManager[None]]:
    """Build a FastAPI ``lifespan`` that opens the client on startup and closes it on shutdown.

    :param settings: Connection settings for the client.

    Usage::

        settings = MongoSettings()
        app = FastAPI(lifespan=mongo_lifespan(settings))
    """

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        client: AsyncMongoClient[dict[str, Any]] = AsyncMongoClient(
            settings.uri.get_secret_value(), driver=_DRIVER_METADATA
        )
        setattr(app.state, _STATE_KEY, client)
        try:
            yield
        finally:
            await client.close()

    return lifespan


def get_client(request: Request) -> AsyncMongoClient[dict[str, Any]]:
    """FastAPI dependency returning the client opened by :func:`mongo_lifespan`.

    :param request: The incoming request, used to read the client off ``app.state``.
    :raises RuntimeError: If no client is on ``app.state``, i.e. the app was not
        created with ``lifespan=mongo_lifespan(settings)``.

    Usage::

        @app.get("/items")
        async def list_items(client: AsyncMongoClient = Depends(get_client)):
            ...
    """
    client: AsyncMongoClient[dict[str, Any]] | None = getattr(request.app.state, _STATE_KEY, None)
    if client is None:
        raise RuntimeError(
            "No MongoDB client on app.state. Did you set lifespan=mongo_lifespan(settings)?"
        )
    return client


def get_database(settings: MongoSettings) -> Callable[[Request], AsyncDatabase[dict[str, Any]]]:
    """FastAPI dependency returning the configured database on the shared client.

    :param settings: Connection settings supplying the database name.
    """

    def _get_database(request: Request) -> AsyncDatabase[dict[str, Any]]:
        return get_client(request)[settings.database]

    return _get_database
