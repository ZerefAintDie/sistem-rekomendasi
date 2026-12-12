# UI notes (Phase 8)

Status: **draft without direction**. `DESIGN.md` does not exist yet because Pino has not chosen the identity, palette,
typography, mood, or light/dark direction (CLAUDE.md Sec. 8, antislop R-37). Dials: **ENERGY 1 / RHYTHM 1 / MOTION 1**.
The UI shows a visible "Draft tanpa arah desain" label until `DESIGN.md` exists.

Design Read: an explainer tool for students and lecturers checking a replication, in a "worksheet of calculations"
visual language, dials ENERGY 1 / RHYTHM 1 / MOTION 1.

## Reasons for each decision (R-31)

| Decision | Reason |
|---|---|
| Warm paper background `#f7f6f2`, white surfaces | Supports the worksheet motif. Neutral, so it does not pre-empt Pino's palette. |
| One accent (teal `#0b6461`) | Marks only "where you are" (current step) and the main action (Lanjut, Hitung trace). |
| BL blue, SPR orange, P olive | Each ACT-R component keeps the same color in every step (formulas, tables, score bars), so it can be followed across steps. |
| System font stack | Draft: no typeface picked without Pino's direction, and no web font to load. |
| Monospace only for track/user IDs | IDs are codes. Aligned digits make it easier to compare the same ID across steps. |
| Serif math font in formula lines | Formulas look like the paper's equations, with the Eq. number on the right (identity motif). |
| Identity motif: formula line, then this user's numbers | Every step opens with the paper's equation and then the same quantity filled in for this user. That is the core of "non-blackbox". |
| Stepper with 7 numbered steps, one step visible at a time | Follows the model's order (CLAUDE.md Sec. 8). Each step is a real anchor, so the page also works without JS (all steps stacked). |
| `<details>` for full numbers | Shows the numbers in short form first and opens every term on request. Native control, so it works with the keyboard. |
| SVG charts drawn in templates | Vector strip, attention bars, heatmap, and score composition bar need no chart library. Each SVG has an `aria-label`, and the numbers are also shown as text. |
| Light/dark toggle plus `prefers-color-scheme` | R-21: no strong reason for a fixed theme, so both themes are built and checked. |
| Radius 4px everywhere, round only for step numbers | No pill shapes. The circle marks a step number, not decoration. |
| No shadows, glow, gradients, or icons | Nothing on the page needs elevation, and no icon adds information beyond the text. |
| Motion: CSS spinner in the loading state only | MOTION 1. The spinner signals a real wait (data/model loading, trace being computed) and slows down under `prefers-reduced-motion`. |
| Score table becomes one block per track below 40rem | On a phone a 9-column table would hide r(v) and the bar behind a horizontal scroll. |

## States

- Loading: the app loads data and the checkpoint in a background thread. The page shows a status notice and reloads by itself (polls `/api/status`).
- Model not trained: no checkpoint means the home page shows which script to run. The hand-computed example still works.
- Data missing: shows that `02_extract_sample.py` and `03_preprocess.py` need to run first.
- Error: shows the exception when loading or tracing fails. An unknown user or session returns a 404 with an explanation, and a non-numeric ID returns a 422.
- Empty: users with no matches in the search, no new tracks, no history (BL/SPR undefined), an undefined metric (for example, no new tracks in the ground truth).
