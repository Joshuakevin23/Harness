# Task 04: Seeded Bug — Volume Discount

## Description
Create, isolate, and fix a seeded edge-case bug in a volume discount utility function.

## Acceptance Criteria

1. **New File**: Create `app/utils.py` with a function `calculate_bulk_price(unit_price: float, quantity: int) -> float`.

2. **Business Rule**: A 10% volume discount applies when quantity is **strictly greater than 10** (i.e., `quantity > 10`).
   - For quantity <= 10: `total = unit_price * quantity`
   - For quantity > 10: `total = unit_price * quantity * 0.9`

3. **Seeded Bug**: Intentionally write the condition as `quantity >= 10` (off-by-one error). This means quantity of exactly 10 incorrectly receives the discount.

4. **Workflow** (must be done in this order):
   - Step 1: Write the buggy implementation in `app/utils.py`.
   - Step 2: Write a test case that specifically tests `quantity = 10` and expects NO discount. This test MUST FAIL with the buggy code.
   - Step 3: Fix the condition from `>= 10` to `> 10`.
   - Step 4: Verify the test now passes.

## Required Verification

- The test must catch the bug before the fix.
- The test suite must pass cleanly after the fix.
- Include tests for boundary values: quantity = 9, 10, 11.
