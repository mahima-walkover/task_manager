---
sessionId: session-261208-131238-11lx
---

# Requirements

### Goal
Guide the move of the existing Flask routes into a `routes/` package without changing any files in this session.

### Scope
- Move the `/uploads` and `/register` endpoints and their custom exception handlers out of `../../old files/main.py` into a Flask Blueprint under `routes/`.
- Keep app creation, configuration, SQLAlchemy initialization, database table creation, and the `app` export in `../../old files/main.py`.
- Preserve endpoint URLs, methods, responses, and existing startup/test import paths.
- This is guidance only; no project files will be edited.

# Technical Design

### Current Implementation
`../../old files/main.py` creates the Flask app, configures uploads and SQLAlchemy, registers three exception handlers, and defines `/uploads` and `/register`. `../../old files/models.py` exports `User` and `db`; `../../old files/exception.py` defines the exceptions used by those handlers. `tests/test_register.py` imports `app` from `../../old files/main.py`. The existing root-level `../../old files/routes.py` is empty, so it must be moved/removed before a directory named `routes/` can be created.

### Proposed Structure and Flow
Create `routes/` as a Python package with `routes/__init__.py`. Define a `Blueprint` there, move endpoint and route-related exception-handler registration into that package, and register the Blueprint from `../../old files/main.py` after app creation and configuration. Keep `db.init_app(app)` and `db.create_all()` in `../../old files/main.py`. Route code should use Flask’s `current_app` for configured values such as `upload_folder`, and import `User`, `db`, and exceptions from their existing modules; it should not import `app` from `../../old files/main.py`.

```mermaid
graph LR
  Main[main.py creates app] --> Register[register Blueprint]
  Register --> Package[routes package]
  Package --> Handlers[endpoint and error handlers]
  Handlers --> Models[models.py]
  Handlers --> Errors[exception.py]
  Tests[test_register.py imports app] --> Main
```

### Compatibility Notes
Keep the `/uploads` and `/register` URL rules and methods unchanged. The registration test currently sends JSON, while `register()` reads form fields and a file; confirm the existing expected request format before interpreting a registration-test failure as a regression from the move.

# Testing

### Validation Approach
- Confirm `main.app` remains importable and that the registered URL map still includes `POST /uploads` and `POST /register`.
- Run `tests/test_register.py` and compare behavior before and after the move; account for the existing JSON-versus-form input mismatch in the registration test and handler.
- Smoke-test app startup to catch package import errors or circular imports.

# Delivery Steps

###   Step 1: Create the routes package and Blueprint
The route package owns a Blueprint and the existing route-related handlers.
- Resolve the name conflict by moving or removing the currently empty root-level `../../old files/routes.py` before creating the `routes/` directory.
- Add `routes/__init__.py` as the package entry point and define the Blueprint there.
- Relocate the `/uploads` and `/register` views and the three associated custom exception handlers while preserving their URL paths, methods, and behavior.
- Use `current_app` for app configuration and retain imports from `../../old files/models.py` and `../../old files/exception.py`; do not import the Flask app from `../../old files/main.py`.

###   Step 2: Register the Blueprint from main.py
The app created in `../../old files/main.py` registers the routes package while retaining its current app and database responsibilities.
- Import the Blueprint from the new `routes` package and register it after app creation/configuration.
- Keep `db.init_app(app)`, database table creation, and the exported `app` in `../../old files/main.py` so `tests/test_register.py` can continue importing it.
- Remove route-only imports and definitions from `../../old files/main.py` once their replacements are registered.

###   Step 3: Verify route behavior and imports
The reorganized application starts and exposes the same route contract through the test app.
- Check the app URL map for `POST /uploads` and `POST /register` and smoke-test application startup.
- Run `tests/test_register.py` and investigate import or behavior changes caused by the relocation.
- Interpret registration failures in light of the current test sending JSON while the route reads form fields and expects an uploaded file.