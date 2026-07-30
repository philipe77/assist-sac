---
name: finguard-code-conventions
description: Implement and review code using the established FinGuard conventions for its FastAPI/Pydantic backend and React/TypeScript frontend. Use when creating features, functions, endpoints, providers, schemas, hooks, components, error handling, configuration, or tests in the FinGuard repository.
---

# FinGuard Code Conventions

## Follow the repository structure

1. Inspect the closest implementation and its tests before editing.
2. Place backend code in the existing layers:
   - `api/routes`: translate HTTP requests and responses only.
   - `services`: orchestrate use cases and metadata.
   - `providers`: isolate external or replaceable implementations.
   - `schemas`: define validated public contracts with Pydantic.
   - `core`: hold settings and application-wide errors.
3. Place frontend code by feature under `features/<feature>`; move only truly
   generic components, API infrastructure, and utilities to `shared`.
4. Preserve public JSON contracts unless the request explicitly changes them.

## Generate backend code

- Add complete type annotations to functions and return values.
- Use `async def` for HTTP routes and I/O workflows. Move blocking SDK calls to
  `asyncio.to_thread`.
- Read deploy-specific values through `Settings`; never embed credentials.
- Validate provider output with Pydantic before returning it.
- Translate domain and integration failures into `AppError` subclasses with
  stable codes, safe Portuguese messages, and intentional HTTP status codes.
- Keep provider failures explicit. Never silently fall back to the mock.
- Prefer small helpers with one responsibility over large branching functions.

## Generate frontend code

- Use typed function components and explicit props interfaces.
- Keep server state and async transitions in feature hooks; keep rendering in
  components.
- Validate API responses with Zod at the HTTP boundary.
- Convert network and API failures to `ApiError` and show safe user messages.
- Reuse shared `Button`, `Card`, `Badge`, `Spinner`, and error components before
  creating equivalents.
- Preserve the emerald/slate visual language, responsive Tailwind layout, focus
  styles, semantic elements, and accessible labels/live regions.

## Add tests with every function

- Do not deliver a new function, method, hook, or component unless an automated
  test exercises its behavior directly or through its public contract.
- Add a regression test when changing the behavior of an existing function.
- For Python, use `pytest`, `pytest-asyncio`, controlled settings, and mocks only
  at external boundaries.
- For React, use Vitest and Testing Library; assert what the user observes rather
  than component internals.
- Cover success, validation, and expected failure paths in proportion to risk.

## Validate before completing

Run the affected checks, then run the complete suite when practical:

```bash
PYTHONPATH=api .venv/bin/pytest -q
npm --prefix apps/web test -- --run
npm --prefix apps/web run typecheck
npm --prefix apps/web run build
git diff --check
```

Report which checks ran and any check that could not run.
