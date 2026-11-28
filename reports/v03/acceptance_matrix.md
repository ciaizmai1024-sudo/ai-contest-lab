# V0.3 Acceptance Matrix (updated 2026-11-28)

Status is evidence-based; host conditions changed during work. Reports do not claim unfinished items pass.

| Item | Status | Evidence / limitation |
|---|---|---|
| HEAD/start state | PASS | Initial HEAD `78b5d6fbccbf69c7870d51ab7b1cdd20e5d1a359`, initial worktree clean; modifications uncommitted currently |
| LAN `/healthz` | PASS | HTTP 200 observed after nginx/hub/portal restarts |
| Public `/healthz` | PASS | HTTPS 200 observed after nginx/hub/portal restarts |
| Day01–Day09 | PASS | All nine re-run with current `run_gates.py`; full JSON reports bind release checksum/image ID; corresponding manifest entries record report SHA256 |
| Day10–Day13 OpenCV lessons | PASS | Four complete day packages; each `run_gates.py` 9/9 PASS; manifest PASS report hash/image ID/release checksum; student folders backfilled |
| Day14–Day19 PyTorch lessons | PASS | Six packages; each 9/9 PASS in CPU-capable student image; data pipeline/CNN shapes/CPU training/save/eval/predict covered; manifest evidence bound |
| Module 2 sample package | PASS (synthetic scope) | `sample-student-m2-v1`: clean-kernel CUDA training on RTX3080 and independent CPU training both observed; finite Loss; actual state_dict save/load; 8 independent synthetic test images; checker report PASS. Not a real-weather performance claim |
| Student-group sample coverage map | PASS WITH LIMITS | `reports/sample_coverage.json/.md` maps PDF steps; M2/M3 synthetic-data limitations and Module1 mock-depth gap are explicitly identified |
| Online bank total | PASS at 285 | 25 NumPy +80 Pandas +20 Matplotlib +20 Seaborn +20 sklearn +50 OpenCV +70 PyTorch |
| 285-item execution validator | PASS | `full_question_bank_validation.log`: 285 questions, 0 failed, 0 not run; OpenCV 50 and PyTorch 70 subset logs PASS |
| Portal question import | PASS | Explicit `refresh-question-bank` command; current DB count 285; 9 integration tests PASS |
| Online learn modes/hints/spaced repetition/independent accuracy | NOT RUN | V0.2 exact string grading and simple wrongbook remain; richer phase 9 not implemented |
| Teacher hardware status | PARTIAL | New aggregate resource page and file in named volume; sample measured report observed; refresh is spawn-driven, no periodic telemetry scheduler |
| Startup readiness UX | PARTIAL | Per-user startup 503 readiness race has a Chinese auto-retry page; Hub healthcheck; integrated run 40 tests PASS before disk crossed critical. One older run logged 120s Jupyter API readiness timeout; current root-disk admission blocks new spawn so new readiness regression cannot be safely exercised |
| CPU/memory/disk admission | PASS for policy path | Unit tests pass; actual new-spawn refused at 95.38% disk and wrote status; active Notebook not stopped. Host disk gate now blocks new Notebook creation |
| GPU telemetry/probe | PASS (probe) | Disposable no-network/read-only/nonprivileged image probe reported RTX3080 11909MB free, 0% util; GPU telemetry failure fails closed to CPU |
| GPU mode-switch integration | PARTIAL/BLOCKED now | Full 7-test GPU integration suite passed before disk threshold; after disk 95.38%, new spawns are intentionally refused, so cannot repeat without admin disk action |
| CPU/GPU hard isolation | PARTIAL | Count/free-VRAM admission only; no MIG and no hard VRAM partition |
| Docker disk migration | BLOCKED | `docs/disk_migration_plan.md` written only; no migration/cleanup performed |
| Teacher answer Git-history removal/private repository | BLOCKED | Repo remains public; historical copies remain; no history rewrite or visibility change without admin authorization |
| Credential rotation | BLOCKED | Admin/student credential rotation remains admin action |
| User UUID/username reuse migration | NOT RUN | Old file directories and practice history still keyed by username |
| Immediate Hub token/server revocation on account disable | PARTIAL | Portal nonce invalidates portal access; Hub API tokens / active server immediate revocation policy incomplete |
| Docker network isolation | NOT RUN | Notebook/Portal/Hub/Postgres network partition not implemented/validated |
| Complete 180-minute exam | NOT RUN | No timed exam, snapshot submission, grading/export or exam culler exemption |
| Day21–22 worker NLTK course / 15 items | NOT RUN | Not started |
| 300-question target | PARTIAL | 285/300 built and verified; 15 NLTK items not started |
