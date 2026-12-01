# V0.7.6 Module1 plot assertion order fix

## Fixes

- Day06 Matplotlib: `plt.gca().patches` assertion now runs before `plt.show()`; PNG-file assertions run after `savefig()` and before `show()`. The limit-test cells save/check images before display.
- Day09: the comprehensive test's churn-rate assertion runs before its final `plt.show()`. In the clean engineering lesson, all dataset/model assertions are completed before figures are emitted; separate figures are preserved.
- Updated Day06/Day09 course generators and local hidden teacher-answer notebooks to prevent/regress the old order.
- Preserve-release policy: published V2 directories and existing personal files are not rewritten/deleted. New add-only Day06/Day09 V3 inline releases are active; V2 releases are unpublished in the current catalog but remain archived. `quality_gates`: Day06 V3 PASS based on bound full gates; Day09 V3 remains UNVERIFIED.

## Verification

- PASS: full Day06 V3 course gates (exercise/answer pairs, bugfix, runnable notebooks, leak check) all PASS.
- PASS: Day09 V3 clean engineering Notebook executes with zero errors and 10 PNG MIME outputs; temporary answer-filled limit test has 9 cells, zero errors.
- PASS: static unit test scans every currently published Module1 notebook code cell and finds no `assert` statement after `plt.show()`; host unit 162 tests, 157 PASS, 5 SKIP (host lacks SQLAlchemy).
- PASS: `tools/publish_course.py --check` 36 published releases.
- PASS: 7 active student accounts received the two V3 inline releases by add-only Seeder; 0 new deliveries, 14 already up-to-date (the files arrived during normal login/spawn). No files were overwritten/deleted. Existing Notebook containers were not restarted.
- NOT RUN: browser-level student confirmation that PNG nodes display; MIME/Notebook execution is not a substitute for real browser verification.

Portal remains v0.7.5 healthy; course publication is manifest-only and does not require Hub/Portal restart. The static regression covers all currently published Module1 Notebook files; retired releases and personal copies are preserved unchanged.
