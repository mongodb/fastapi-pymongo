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
