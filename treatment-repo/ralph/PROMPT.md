# Goal
Implement the core API endpoints for product management in the FastAPI application.

# Spec Items
- [ ] Implement `POST /api/v1/products` taking name, price, quantity.
- [ ] Generate string UUID `id` and ISO 8601 UTC `created_at` timestamp.
- [ ] Return 409 Conflict if duplicate product name exists.
- [ ] Write 3 unit tests in `tests/test_main.py` covering positive creation, duplicate conflict, and validation failures.
- [ ] Verify that all validation, linter (`black`), and compilation guardrails pass.

# Work Pattern
1. Perform ONE logical unit of work per iteration.
2. Maintain progress in `ralph/fix_plan.md`.
3. Do not create `ralph/DONE.txt` until ALL spec items pass and pytest runs at 100%.

# Fix Plan File
In `ralph/fix_plan.md`, append iteration logs:
- What changed
- Validation output
- Next steps
