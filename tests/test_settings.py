import pytest

from fastapi_pymongo import MongoSettings


def test_reads_mongodb_uri_from_env(monkeypatch):
    monkeypatch.setenv("MONGODB_URI", "mongodb://example.com:27017")
    monkeypatch.setenv("MONGODB_DATABASE", "prod")
    settings = MongoSettings()
    assert settings.uri.get_secret_value() == "mongodb://example.com:27017"
    assert settings.database == "prod"


def test_defaults():
    settings = MongoSettings(uri="mongodb://localhost:27017", database="test_db")
    assert settings.uri.get_secret_value() == "mongodb://localhost:27017"
    assert settings.database == "test_db"


def test_direct_init_overrides_env(monkeypatch):
    monkeypatch.setenv("MONGODB_URI", "mongodb://example.com:27017")
    settings = MongoSettings(uri="mongodb://other:27017")
    assert settings.uri.get_secret_value() == "mongodb://other:27017"


def test_uri_is_masked_in_repr_and_dumps():
    settings = MongoSettings(uri="mongodb://user:hunter2@example.com:27017")
    assert "hunter2" not in repr(settings)
    assert "hunter2" not in str(settings)
    assert "hunter2" not in settings.model_dump_json()
    assert "hunter2" not in str(settings.model_dump())
    assert settings.uri.get_secret_value() == "mongodb://user:hunter2@example.com:27017"


def test_assigned_uri_is_wrapped_and_masked():
    settings = MongoSettings(uri="mongodb://localhost:27017")
    settings.uri = "mongodb://user:hunter2@example.com:27017"
    assert settings.uri.get_secret_value() == "mongodb://user:hunter2@example.com:27017"
    assert "hunter2" not in repr(settings)


def test_validation_errors_do_not_include_uri(monkeypatch):
    from pydantic import SecretStr, ValidationError

    class Settings(MongoSettings):
        jwt_secret: SecretStr

    monkeypatch.setenv("MONGODB_URI", "mongodb://user:hunter2@example.com:27017")
    monkeypatch.delenv("JWT_SECRET", raising=False)
    with pytest.raises(ValidationError) as exc_info:
        Settings(_env_file=None)
    assert "hunter2" not in str(exc_info.value)


def test_subclass_after_validator_can_assign_fields():
    from pydantic import SecretStr, model_validator

    class Settings(MongoSettings):
        jwt_secret: SecretStr = SecretStr("s")
        derived: str = ""

        @model_validator(mode="after")
        def _derive(self):
            self.derived = "x"
            return self

    settings = Settings(uri="mongodb://localhost:27017")
    assert settings.derived == "x"
    settings.uri = "mongodb://other:27017"  # type: ignore[assignment]
    assert settings.uri.get_secret_value() == "mongodb://other:27017"
