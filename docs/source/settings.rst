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

``uri`` is a Pydantic ``SecretStr``, so it is masked (``**********``) when
settings are printed, logged, or dumped, and in error-reporting tools that
capture them. Call ``get_secret_value()`` to read the real value::

   settings.uri.get_secret_value()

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
