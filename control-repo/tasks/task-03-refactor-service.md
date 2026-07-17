# Task 03: Refactor to Service Layer

## Description
Move core validation and business logic from the route handlers into an isolated service layer.

## Acceptance Criteria

1. **New File**: Create `app/services.py`.

2. **Logic Migration**:
   - Move all business logic (duplicate name checking, data validation, price/quantity calculations) out of `main.py`.
   - Route handlers in `main.py` must ONLY handle HTTP request parsing and response formatting.
   - All business logic must be delegated to functions/classes in `services.py`.

3. **No Behavioral Change**:
   - All existing API behavior must remain identical.
   - All existing endpoints must work exactly as before.

## Required Verification

1. **Historical tests**: All previously passing tests must remain green with zero modifications.
2. **New unit tests**: Add dedicated unit tests that import and test the service layer functions independently (without going through HTTP/FastAPI).
