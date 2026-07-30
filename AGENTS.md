# FinGuard repository rules

## Mandatory tests for new functions

- Every new function, method, constructor, hook, callback, or React component
  must be exercised by an automated test in the same change.
- A test may exercise a private helper indirectly through its public contract,
  but the new behavior must be observable and asserted.
- Every behavior change to an existing function must include a regression test.
- Cover the success path and each meaningful validation, error, or boundary path.
- Mock only external boundaries such as AWS SDK calls, network requests, time, or
  browser APIs. Do not mock the behavior being tested.
- Use `pytest`/`pytest-asyncio` for the API and Vitest/Testing Library for the web
  application, following the existing test layout and naming.
- Run the affected tests before completion. For cross-layer changes, run both
  complete suites plus TypeScript type checking.
- Do not declare work complete while a new function lacks automated coverage. If
  a test cannot be added or run, stop and report the concrete blocker.
