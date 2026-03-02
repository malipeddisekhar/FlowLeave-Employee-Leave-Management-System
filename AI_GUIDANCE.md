# AI_GUIDANCE.md — FlowLeave

## Prompts Used to Generate Code

The following types of prompts were used during development:

1. **Architecture prompt**: "Generate a Flask REST API with strict layering: routes → services → models. All domain logic must live exclusively in the service layer. Routes must only handle request/response marshalling."

2. **Domain rule prompt**: "Implement leave state transitions with these exact constraints: only PENDING→APPROVED and PENDING→REJECTED are valid; reject all other transitions; balance must never go negative."

3. **Validation prompt**: "Write Marshmallow schemas that validate all inputs. Never trust client data. Reject any payload that doesn't conform to the expected shape."

4. **Test prompt**: "Write pytest tests that prove: past-date rejection, balance enforcement, invalid state transitions, unauthorized access, and correct balance deduction on approval."

5. **Frontend prompt**: "Build a React app with functional components and hooks. Validate inputs client-side before API calls. Never expose status manipulation to the user."

## Explicit Constraints Given to AI

- No business logic in routes (routes must be ≤15 lines per handler)
- State transitions enforced exclusively in service layer
- All inputs validated through schemas before reaching services
- Tests must be generated alongside each feature — no skipping
- Enums used for roles and statuses to prevent invalid string values
- No hidden coupling between layers

## Rules Enforced During Generation

| Rule | Enforcement |
|------|-------------|
| No business logic in routes | Routes only call schema.load() + service function |
| Strict state transition control | `leave.status != PENDING` check in approve/reject |
| All inputs validated | Marshmallow schemas raise ValidationError on bad input |
| Tests generated | Tests cover every domain rule listed in the spec |
| No skipping validation | Schemas required before any service call |

## Manual Review Process

1. Every generated function was reviewed line-by-line before acceptance
2. Domain rules verified against the specification document
3. Service layer isolated — confirmed no DB calls exist in routes
4. All tests run and verified green before committing
5. Error paths verified — no silent failures

## Risks of AI-Generated Code

- **Hallucinated imports**: AI may import nonexistent modules — verified all imports manually
- **Logic shortcuts**: AI may simplify state machine logic in unsafe ways — reviewed transitions carefully
- **Missing edge cases**: AI may miss edge cases like concurrent balance reduction — noted as known limitation
- **Overly permissive validation**: AI may generate loose validation — tightened all schemas
- **Hidden coupling**: AI may inject DB logic into routes — audited all route files

## How Correctness Was Verified

- Automated tests run via `pytest` covering all domain rules
- Manual testing of each endpoint via curl/HTTP client
- Code review of service layer against spec requirements
- Verified that balance never goes negative through test assertions

## How System Integrity Was Protected from AI Hallucinations

- Layered architecture enforced: each layer reviewed independently
- Enum types used instead of raw strings for roles and statuses
- All tests written independently to validate generated logic
- No generated code accepted without passing its associated tests
