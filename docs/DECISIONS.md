# Design Decisions

## 1. Deterministic scoring instead of ML

**Decision:** Use a transparent, rule-based score.

**Why:** Portfolio projects need to be easy to explain in interviews. A black-box model would hide the reasoning. Every point on the 0–100 scale maps directly to an input.

## 2. Three equal-ish components (40 / 30 / 30)

**Decision:** Resource quality carries the highest weight; cost and grid proximity share the rest.

**Why:** Resource quality is the primary driver of project viability. Grid distance and land cost are secondary but still material constraints.

## 3. No database / no auth

**Decision:** Keep the service fully stateless.

**Why:** The current scope is a scoring prototype. Adding persistence or authentication would increase surface area without improving the core demonstration.

## 4. FastAPI + Pydantic for the API

**Decision:** Use FastAPI with strict Pydantic models.

**Why:** Automatic validation and interactive docs reduce the amount of boilerplate needed for a clean public contract.

## 5. Separate service layer

**Decision:** Keep scoring logic in `services/optimizer.py` with no FastAPI imports.

**Why:** Makes unit testing trivial and keeps the HTTP layer thin.

## 6. Frontend form values as strings

**Decision:** Keep form state as strings until submission.

**Why:** Allows proper "required field" validation instead of silently coercing empty inputs to `0`.
