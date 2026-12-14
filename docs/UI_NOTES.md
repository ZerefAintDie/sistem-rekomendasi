# UI notes (Phase 8)

Direction: `DESIGN.md` (from Pino, 2026-12-14). Dark only, purple accent, Inter, motion "secukupnya", track fingerprints,
a mix of academic tool and music app. Dials: **ENERGY 2 / RHYTHM 2 / MOTION 2**.

Design Read: an explainer for students and lecturers that walks one REACTA recommendation step by step, in a
"music player for a model" visual language, dial ENERGY 2 / RHYTHM 2 / MOTION 2.

## Reasons for each decision (R-31)

| Decision | Reason |
|---|---|
| Dark theme only, no toggle | Pino's choice (DESIGN.md). Music apps are dark by convention, and the fingerprints read best on a dark ground. |
| Neutral grey base `#141416`, surfaces `#1d1d21` / `#26262b` | DESIGN.md asks for dark grey, not purple-tinted black, so the accent stays the only purple. |
| Purple accent `#6a4bd8` (fills) / `#b9a2ff` (text, focus) | Pino's choice. Used only for the current step, the primary action, selected tabs/rows, and focus (R-01 purple-on-dark kept by Pino with this limit). |
| BL blue, SPR orange, P green | Data colours for the three ACT-R terms, the same in formulas, meters, score bars and BL̂/SPR̂. They are a chart encoding, not UI decoration. |
| Inter, self-hosted woff2 (OFL) | Pino's choice. Tabular figures keep columns of numbers aligned; self-hosting avoids a call to a font CDN when the app opens. |
| Serif math font for formulas | Formulas look like the paper's equations; the Eq. number sits in each formula card (academic motif). |
| Sidebar with the 7 steps + bottom player bar | Music-app motif that maps onto the model: the steps are the "playlist", the bar moves to the previous/next step and shows progress. |
| Track fingerprint (4 × 4 cells) next to every track ID | Pino's choice. Drawn from the real SVD embedding m_v (hue = angle in the catalogue's 2D PCA plane, cells = z-scores of 16 dim groups), labelled "bukan cover album". Replaces album art without inventing any. Toy tracks show their letter. |
| Session mosaic in step 2 | One column per session, one fingerprint per track: the whole input of the model on one screen, and similar tracks visibly cluster. |
| Vectors drawn as waveforms | Second music motif: up = positive, down = negative. All numbers stay one click away ("Lihat angka"). |
| One sentence per step, explanation in "Cara hitung" | Pino found the old UI too wordy. The academic detail is still there, folded. |
| Tracklists instead of tables | Same data as before in a music-app row form; on phones each row re-flows instead of scrolling sideways. |
| Cards with radius 14 px, rows 10 px, tags 6 px, step numbers round | Radius marks hierarchy: containers > rows > labels. No pills. |
| One shadow (player bar) | The bar is the only element that floats above the page. |
| Motion: panel fade-in (0.22 s), meters grow (0.5 s), switch and disclosure transitions | MOTION 2: shows that a step changed and draws the eye to the values. Off under `prefers-reduced-motion`. |
| Dashed border for the target session | Marks "the answer the model does not see" without adding a colour. |
| ✓ mark plus bold ID for hits | Hit status is text, not colour only. |
| Arrows only in the player (⏮ ⏭) and in flow diagrams | They show direction of travel or data flow; no decorative arrows on buttons. |

## States

- Loading: status notice with spinner, polls `/api/status` and reloads itself. Trace URLs answer 503 with the same notice.
- Model not trained / data missing: home shows which script to run; the hand example still opens.
- Error: unknown user (404), non-numeric ID (422), session that is not a target (404), trace failure (500 page with the exception).
- Empty: no history (BL/SPR undefined), no new tracks, filter with no rows, undefined metric ("tidak ada").

## Verification (2026-12-14)

Click-through with Playwright on Chrome at 1440 × 900 and 390 × 844: every control listed in the delivery report,
0 failures, no JavaScript errors, no horizontal overflow on any step. Contrast pairs checked with the antislop
contrast script (lowest text pair: muted `#a8a8b3` on `#2e2e35`, 5.72:1; white on purple fill 5.82:1;
control borders `#73737f` 3.59:1 to 4.12:1 against every surface they sit on).
