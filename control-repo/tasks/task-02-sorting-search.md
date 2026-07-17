# Task 02: Sorting and Search

## Description
Expand `GET /api/v1/products` to support filtering and ordering.

## Acceptance Criteria

1. **Search Parameter**:
   - Accept an optional `search` query parameter.
   - Perform a case-insensitive fuzzy match on the product `name` field.
   - Return only products whose name contains the search string.

2. **Sort Parameter**:
   - Accept an optional `sort_by` query parameter.
   - Valid values: `"price"` or `"created_at"`.
   - Default: `"created_at"` (ascending).
   - Sort the returned product list accordingly.

3. **Combined Usage**:
   - Both parameters can be used simultaneously (filter first, then sort).

## Required Verification

Implement pytest test cases covering:
1. **Empty search results**: Search for a term that matches no products.
2. **Correct sorting order**: Add multiple products and verify they are returned in the expected order.
3. **Default fallback sorting**: Omit `sort_by` and verify results are sorted by `created_at`.
