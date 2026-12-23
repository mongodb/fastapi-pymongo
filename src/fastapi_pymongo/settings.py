from __future__ import annotations

from typing import Any

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class MongoSettings(BaseSettings):
    """MongoDB connection settings, loadable from the environment or a ``.env`` file.

    Subclass to add application-specific settings alongside these::

        class Settings(MongoSettings):
            jwt_secret: SecretStr
    """

    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore", populate_by_name=True, hide_input_in_errors=True
    )

    uri: SecretStr = Field(
        default=SecretStr("mongodb://localhost:27017"), validation_alias="MONGODB_URI"
    )
    database: str = Field(default="app", validation_alias="MONGODB_DATABASE")

    def __setattr__(self, name: str, value: Any) -> None:
        # Wrap only ``uri``, so a plain string assigned later is still masked.
        # Model-wide ``validate_assignment`` would also re-run validators on
        # subclass fields, which can recurse in ``after`` model validators.
        if name == "uri" and isinstance(value, str):
            value = SecretStr(value)
        super().__setattr__(name, value)
