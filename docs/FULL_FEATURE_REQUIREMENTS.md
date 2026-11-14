# CookAI — Full Feature Requirements

## Product overview

**Product:** CookAI, an AI-powered personalized cooking assistant.

**Description:** CookAI helps people discover recipes based on ingredients they already have. Its product goal is to simplify everyday cooking decisions, reduce food waste and unnecessary shopping, and save time through understandable recommendations and instructions.

**Target audience:** Students and young adults aged 18–27, initially in Almaty, Kazakhstan. The product is designed for people with limited cooking experience, time, or ingredients, and for anyone unsure what to cook.

**Core journey:** Open CookAI → enter ingredients → compare three recommendations and their matches → choose a recipe → follow step-by-step instructions → report the cooking outcome.

## Functional requirements

### FR-01 — Ingredient Input System

Users can enter multiple ingredients, remove an incorrect item, and revise the list before searching. The submitted list is the primary input to recipe recommendations. The interface has a clear input field, an add action, and a visible search action such as **Find Recipes**. Common ingredients include chicken, rice, potatoes, tomatoes, eggs, cheese, milk, and vegetables.

**Acceptance criteria:** A user can add at least three ingredients, review the list, remove an ingredient, and submit it. An empty submission produces a clear validation message.

### FR-02 — Personalized Recipe Recommendation System

The system returns three suitable recipes based on the submitted ingredients. Each recommendation displays its name, representative image, estimated preparation time, match percentage, and missing ingredients. Results prioritize recipes that use more of the user's ingredients and are presented in a comparable format.

**Acceptance criteria:** After submission, the user sees three recommendations with name, preparation time, match percentage, and missing ingredients, and can open any recommendation.

### FR-03 — Ingredient Match Percentage

The system calculates the share of required recipe ingredients the user has:

`Ingredient Match (%) = available required ingredients / total required ingredients × 100`

For example, four of five required ingredients gives 80%. Matching uses a consistent ingredient list and normalizes common naming variations where possible.

**Acceptance criteria:** Every recommendation shows a percentage consistent with its required ingredients and clearly distinguishes available from missing ingredients.

### FR-04 — Missing Ingredients Identification

For a selected recipe, the system lists required ingredients absent from the user's list separately from those already available. This helps users tell whether they can cook now or need to shop.

**Acceptance criteria:** Available and missing ingredients are easy to distinguish; recipes with fewer missing ingredients are easy to compare.

### FR-05 — Step-by-Step Cooking Instructions

Each recipe has chronological instructions, beginning with preparation and ending with the finished dish. Steps use short, beginner-friendly descriptions and can include an image, time hint, or temperature. Users can move between steps without losing their current progress.

**Acceptance criteria:** A user can open a recipe, review ingredients, follow ordered steps, and navigate the instructions without needing extra explanation.

### FR-06 — Visual Cooking Guidance

Recipe and important cooking steps can include photographs or illustrations that support users with limited experience. Video instructions are a potential premium feature and are outside the MVP.

**Acceptance criteria:** The prototype shows local visual guidance alongside cooking instructions, and the image has a clear relationship to the step.

### FR-07 — Cooking Completion and Feedback System

After a cooking attempt, users can choose **I Cooked It** or **It Didn't Work**. The system saves the outcome and confirms that it was recorded. Duplicate submissions for one attempt are prevented.

**Acceptance criteria:** Both outcomes can be selected; the user sees confirmation; repeating a submission for the same attempt does not create another record.

### FR-08 — Friendly AI Cooking Assistant

The interface uses welcoming, simple language, such as **Hi! What are we cooking today?**, and guides users toward entering ingredients and choosing a recipe. A chatbot is not required for the initial MVP.

**Acceptance criteria:** The home screen explains the product through a friendly greeting and clearly directs the user to ingredient input.

### FR-09 — Cooking Equipment Preferences

Users can optionally filter recommendations to equipment they have: stove, oven, microwave, air fryer, pot, or frying pan. Recipes are tagged with the equipment they need, and incompatible recipes are excluded.

**Acceptance criteria:** Version B lets users choose available equipment, and recommendation results respect the choice. The current recipe catalog supports stove, oven, microwave, air fryer, pot, and frying pan.

### FR-10 — Cooking Time Preferences

Users may set a maximum meal preparation time of 15, 30, or 45 minutes, or choose no preference. Recommendations exclude recipes over the selected limit.

**Acceptance criteria:** Version B exposes the duration choices and filters the recommendation results. If no recipe fits combined constraints, the UI asks the user to broaden them.

### FR-11 — Nutritional Information and Calories

Recipe details show estimated calories per serving. Values are approximate, based on seeded ingredient quantities and two servings; they are not verified nutrition facts. Protein, carbohydrates, and fat remain future enhancements.

**Acceptance criteria:** Calories are labeled as approximate and shown with the serving count. No unverified value is presented as precise.

### FR-12 — Recipe Reliability and Quality

Recipes should have coherent ingredient lists and practical, understandable instructions. Ingredients referenced by steps should be included in the recipe's ingredient list. Future development may use verified sources and recorded feedback to improve quality.

**Acceptance criteria:** Each prototype recipe has a coherent ingredient list and ordered instructions; recipe ingredients and step references agree.

### FR-13 — Responsive and User-Friendly Interface

The interface is mobile-first, with readable typography, clear navigation, appropriately sized controls, consistent spacing, and distinguishable actions. Users can move between ingredient input, recommendations, recipe details, cooking steps, and feedback.

**Acceptance criteria:** The core journey works on the selected mobile screen format, important actions are visible, and navigation is consistent.

### FR-14 — Free and Premium Feature Structure

**MVP:** Ingredient input, recipe recommendations, match percentages, missing ingredients, and text cooking instructions with images are free. Video tutorials and additional personalized guidance are possible future premium features. Premium UI and payments are not part of this MVP.

**Acceptance criteria:** Documentation distinguishes MVP functionality from potential future premium features; the core journey does not depend on paid functionality.

### FR-15 — Recipe Feedback Data Collection

Feedback records can include the recipe, outcome, optional difficulty, and optional comment. This data may support future recipe quality improvements. Detailed analytics are planned for later development.

**Acceptance criteria:** The MVP implements the basic outcomes in FR-07 and stores the feedback record. Analytics are not required.

## MVP scope

The initial MVP is limited to these five capabilities:

1. Ingredient input and removal.
2. Three recipe recommendations with match percentage and missing ingredients.
3. Step-by-step cooking instructions with images.
4. Cooking outcome choices: **I Cooked It** and **It Didn't Work**.
5. Feedback recording.

Equipment preferences, cooking-time preferences, nutrition, video, chat, payments, and premium UI remain outside the MVP.

## Version A and Version B

- **Version A:** frozen baseline prototype. Files under `frontend/src/versions/a/` are preserved after the `version-a-frozen` tag.
- **Version B:** separate prototype for usability improvements. The current independent candidates are B1 button prominence, B2 match explanation, and B3 Start Cooking prominence; their switches live in `frontend/src/versions/b/changes.ts`.

The supplied assignment says to choose at least two changes based on actual findings from five teams. No team observations or Feedback IDs were included with the requirements. Until those findings are provided, the three changes remain candidates and the change log must keep Feedback ID and Observed Problem as `TO BE FILLED AFTER TESTING`.

For each confirmed change, record:

`Feedback ID → Observed Problem → Implemented Change → Expected Benefit → Validation Method`

## Screenshot and future A/B test requirements

Capture the same journey stages for A and B at a 390 × 844 viewport. For a future A/B test, randomly assign participants to A or B, give both groups the same task, and measure Independent Task Completion Rate as the primary metric. Track error count, help requests, and task time as secondary metrics. B should improve independent completion without significant degradation in secondary metrics. Fix the exact improvement threshold before testing begins.

No participant findings, feedback IDs, quotations, or outcomes are asserted in this document. The supplied product brief mentions prior interviews, but interview evidence was not provided here.
