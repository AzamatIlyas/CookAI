# CookAI MVP scope

## Five MVP capabilities

1. Enter and remove ingredients.
2. See exactly three ranked recipe recommendations with match percentage and missing ingredients.
3. Follow ordered cooking steps with local illustrations, optional time, and temperature.
4. Record “I Cooked It” or “It Didn’t Work” feedback.
5. Save feedback idempotently by client attempt ID.

## Functional requirements

| ID | Requirement | Status |
|---|---|---|
| FR-01 | Add ingredients to a cooking search | Implemented |
| FR-02 | Remove ingredients before searching | Implemented |
| FR-03 | Validate that at least one ingredient is entered | Implemented |
| FR-04 | Return exactly three recipe recommendations | Implemented |
| FR-05 | Show recipe match percentage | Implemented |
| FR-06 | Show available and missing ingredients | Implemented |
| FR-07 | Normalize English and listed Russian ingredient names | Implemented |
| FR-08 | Show ordered beginner-friendly recipe steps with illustrations | Implemented |
| FR-09 | Equipment recommendations or equipment filters | Planned |
| FR-10 | Recipe-level cooking-time filters or planning | Planned |
| FR-11 | Nutrition information | Planned |
| FR-12 | Record cooked / didn’t work feedback | Implemented |
| FR-13 | Persist feedback once per client attempt | Implemented |
| FR-14 | Premium features or paid tier | Planned |
| FR-15 | A/B variants and independent display toggles | Implemented |

Step-level time hints are displayed when provided; FR-10 cooking-time planning or filtering is not included. No user-testing feedback, IDs, quotes, or outcomes are represented as real findings.
