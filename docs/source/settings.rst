Settings
========

.. currentmodule:: fastapi_pymongo

.. autoclass:: MongoSettings
   :members:
   :show-inheritance:

Why
---

FastAPI apps read config from the environment. Values differ per
deployment. ``MongoSettings`` applies
`pydantic-settings <https://docs.pydantic.dev/latest/concepts/pydantic_settings/>`_
to the Mongo connection. Connection settings validate and type-check like
the rest of the app's config. No ad-hoc ``os.environ`` reads.

Usage
-----

By default, ``MongoSettings`` reads from the environment (or a ``.env``
file in the current directory):

.. list-table::
   :header-rows: 1

   * - Field
     - Env var
     - Default
   * - ``uri``
     - ``MONGODB_URI``
     - ``mongodb://localhost:27017``
   * - ``database``
     - ``MONGODB_DATABASE``
     - ``app``

.. code-block:: python

   from fastapi_pymongo import MongoSettings

   settings = MongoSettings()

Reading the connection string
-------------------------------

``uri`` is a Pydantic ``SecretStr``. Pydantic masks it (``**********``) in
``repr()``, ``str()`` and ``model_dump_json()``. ``model_dump()`` still returns
the ``SecretStr`` object, which prints masked but holds the real value, so
tools that read the object's secret value, or that capture raw environment
variables or the ``.env`` file, can still see the connection string. Call
``get_secret_value()`` to read the real value::

   settings.uri.get_secret_value()

Assigning a plain string to the field (``settings.uri = "mongodb://..."``)
wraps it in ``SecretStr`` automatically. The text of a validation error omits
input values, but Pydantic's structured error output includes them by default.
Use ``exc.errors(include_input=False)`` or ``exc.json(include_input=False)``
before logging or reporting validation errors.

Use ``SecretStr`` for your own secret fields too, as shown below.

Adding your own settings
--------------------------

Subclass ``MongoSettings`` to add application-specific fields alongside
the Mongo connection settings. They share the same ``.env`` file and
prefix handling:

.. code-block:: python

   from pydantic import SecretStr

   from fastapi_pymongo import MongoSettings

   class Settings(MongoSettings):
       jwt_secret: SecretStr
       debug: bool = False

   settings = Settings()

Overriding for tests
----------------------

Pass fields directly to skip the environment/``.env`` file, e.g. to point
tests at an ephemeral database:

.. code-block:: python

   settings = MongoSettings(uri="mongodb://localhost:27017", database="test_db")
