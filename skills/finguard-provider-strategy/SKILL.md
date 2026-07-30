---
name: finguard-provider-strategy
description: Apply and extend FinGuard's Strategy/Provider architecture with a factory and dependency injection. Use when adding or changing AI providers, external integrations, provider selection, classifier orchestration, mocks, or tests around interchangeable implementations.
---

# FinGuard Provider Strategy

## Preserve the pattern

Treat these elements as distinct roles:

- `ClassifierProvider`: Strategy contract. Keep it vendor-neutral and limited to
  the operation the application needs.
- Concrete providers: Strategies such as `MockClassifierProvider` and
  `BedrockClassifierProvider`. Encapsulate SDK calls and response parsing here.
- `ClassifierService`: Context. Depend only on `ClassifierProvider`, orchestrate
  the use case, and construct application metadata.
- `build_classifier`: Factory/composition root. Select and inject the concrete
  strategy from `Settings`.
- Route: HTTP adapter. Validate input through schemas and delegate to the service.

Dependency direction:

```text
route -> service -> provider contract
                    ^
factory -> concrete provider
```

## Add or change a provider

1. Confirm whether the provider fits the existing `classify(text)` contract.
2. Extend the abstract contract only when every strategy genuinely needs the new
   capability.
3. Implement vendor-specific request construction, parsing, and safety controls
   in a concrete provider.
4. Validate the external response into `ComplaintAnalysis`; do not return raw SDK
   payloads beyond the provider boundary.
5. Translate SDK errors into stable application errors while retaining the
   original exception as the cause.
6. Add typed settings for provider configuration.
7. Register selection only in `build_classifier`.
8. Keep the mock deterministic and aligned with the same schema.

## Enforce boundaries

- Do not branch on provider names inside routes or `ClassifierService`.
- Do not import a concrete provider from a route.
- Do not expose boto3 or another vendor SDK type in schemas or service APIs.
- Do not duplicate request metadata generation inside providers.
- Do not silently switch to the mock when a real provider fails.
- Do not weaken schema validation to accommodate malformed provider output.

## Test the strategy

- Add a contract-focused unit test for every new provider function.
- Assert the vendor request contains required model, safety, and inference
  configuration.
- Cover valid output, malformed output, vendor failure, and safety intervention.
- Test factory selection when adding a provider option.
- Exercise application-error serialization through the HTTP endpoint.
- Inject mocked SDK clients; never require live cloud calls in the automated
  suite. Run a separately reported smoke test when real credentials are available.

Run:

```bash
PYTHONPATH=api .venv/bin/pytest -q
git diff --check
```
