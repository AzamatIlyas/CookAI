# CookAI MVP scope

## Five core MVP capabilities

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
| FR-09 | Filter by available stove, pot, frying pan, oven, microwave, or air fryer | Implemented |
| FR-10 | Choose a maximum preparation time and filter recipes | Implemented |
| FR-11 | Show estimated calories per serving | Implemented |
| FR-12 | Record cooked / didn’t work feedback | Implemented |
| FR-13 | Persist feedback once per client attempt | Implemented |
| FR-14 | Separate free MVP from proposed video/premium features | Partial |
| FR-15 | Record outcome with optional difficulty and comment | Implemented |

Version B includes optional equipment and time filters and displays recipe quantities and approximate calories. A recipe appears in a constrained search only if it meets the selected filters; incompatible recipes are excluded. A combination with no results prompts the user to broaden the search. Preparation times and calories are estimates for two servings. There is no payment flow or video content; the free/potential-premium distinction is documented only. No user-testing feedback, IDs, quotes, or outcomes are represented as real findings.
