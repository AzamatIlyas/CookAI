# Figma prototype audit

Reference reviewed: <https://lily-memory-15636851.figma.site/>. The prototype was inspected across the landing, ingredient selection, recommendation, and recipe detail screens.

## What works well

- The core value proposition is immediate: cook with what is already at home and waste less.
- The journey is broken into clear steps: choose ingredients, compare recipes, then cook.
- Ingredient chips, visible selection count, preparation time, match badges, servings, and missing-item actions make the flow scannable.
- Recipe details combine ingredient checklists, step illustrations, and a post-cooking rating.
- The visual system feels warm and approachable: cream background, deep green actions, serif display headings, rounded surfaces, and food imagery.

## Issues to address

| Priority | Observation | Recommendation |
|---|---|---|
| High | The prototype shows `96% pantry match` alongside `9 of 11 ingredients`; 9/11 is about 82%, so those signals conflict. | Calculate each match from the displayed ingredient set and show the numerator with the percentage. The app API already calculates a consistent match value. |
| High | The results banner says three recipes use only available ingredients while the visible cards show lower match values and missing items. | Describe what the cards actually represent and list missing ingredients on each card. |
| High | Selecting **Get started** opens account creation, while **Sign in** from that screen opened ingredient selection during this review. | Keep the MVP journey available without authentication; make account actions distinct and verify their routes before release. |
| Medium | **Fridge photo** is visible but its behavior and permission expectations are unclear. | Treat photo scanning as a future feature or explain the upload/camera action and its limits before requesting access. |
| Medium | A video preview is shown in recipe details although video is described as future/premium functionality. | Mark it as a preview or planned feature so it is not confused with working free MVP functionality. |
| Medium | The page uses social-proof and match claims (for example, a cook count) without visible evidence. | Keep prototype claims clearly illustrative until they are backed by product data. |

## Changes made to Version B

- Reworked the home screen around the reference's editorial layout, warm palette, serif headings, green calls to action, and food imagery.
- Added a dedicated ingredient-entry screen with visible progress, quick ingredient chips, selected-product states, and a prominent search action.
- Styled recommendation results to show match, time, approximate calories, category, and missing ingredients in comparable cards.
- Preserved the existing saved recipes, browse filters, shopping list, step timer, and AI/catalog assistant.
- Kept Version A unchanged.

The Figma page is a visual prototype. Its sign-in, photo, video, social-proof, and ratings flows were not assumed to be production-ready backend behavior.
