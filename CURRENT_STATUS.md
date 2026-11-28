# Current Status — V0.3 work in progress

Last observed: 2026-11-28. V0.3 baseline HEAD: `78b5d6fbccbf69c7870d51ab7b1cdd20e5d1a359`. This document supersedes older contradictory status paragraphs; evidence is in `reports/v03/` and `TEST_REPORT.md`.

## Platform

| Component | Current state | Evidence / caveat |
|---|---|---|
| Docker Compose stack (nginx, Portal, PostgreSQL, JupyterHub) | Running; JH/Portal/Postgres healthy | `docker compose ps` |
| LAN | `http://172.22.22.131/healthz` returned 200 | Health endpoint only, not full browser session |
| Public | `https://858144.xyz/healthz` returned 200 | Health endpoint only |
| Existing Notebook | Active student server(s) left running | No current student containers were stopped by this work |
| JupyterHub health | `/hub/health` Docker healthcheck enabled | Container healthy after latest rebuild |
| New Notebook admission | **Currently blocked at root disk critical threshold** | user-available disk 23.6GB; root usage including reserved blocks 95.38%; configured critical 95% |
| Student session data | Existing student work dirs not migrated or deleted | No UUID/identity migration performed |

## Host resources (current snapshot)

- Root volume: 457G; available to user about 23G; usage 95.38% including reserved blocks. Do not build large images, prune, or delete unknown data.
- Memory: about 60GB MemAvailable; host memory threshold is not currently the bottleneck.
- RTX 3080: current `nvidia-smi` snapshot ~11.9GiB free, 0% utilization. A disposable GPU telemetry probe has successfully returned model/VRAM/utilization/temperature.
- Docker build cache ~13GB; not assumed safe to delete. Old images/other projects were not removed.
- Migration plan exists at `docs/disk_migration_plan.md`; no migration executed.

## Teaching delivery

| Resource | State |
|---|---|
| Module 1 Day01–Day09 | Previously published and reported PASS; not all re-run in this V0.3 turn |
| Module 3 Day10–Day13 OpenCV | Published; each course full gate report 9/9 PASS |
| Module 2 Day14–Day19 PyTorch | Published; each course full gate report 9/9 PASS, CPU-compatible |
| Student-group Module 2 sample `sample-student-m2-v1` | Published; synthetic four-class dataset, full CNN notebook, actual CUDA training, state_dict save/load and CPU clean-kernel run verified |
| Online practice bank | 285 questions loaded: NumPy25/Pandas80/Matplotlib20/Seaborn20/sklearn20/OpenCV50/PyTorch70; full image execution 0 failures |
| Module 3 existing sample | Original 8-blank sample remains; Day13 adds a separate end-to-end synthetic template-matching project |
| 300-question target | 285/300. Worker NLTK 15 not started |
| Complete exam | Not implemented; no formal exam security claim |

## Stability, admission, and regression

- During startup a new user server can briefly return proxy 503 while the Jupyter Server port is not ready. Nginx now returns a Chinese retry page for `/user/` 502/503/504. JH healthcheck is enabled. Historical logs also contain a 120s API readiness timeout that could not be reproduced in the most recent successful 40-test run; this remains PARTIAL, not declared fully fixed.
- `tests.integration.test_course_day` (6) passed after making the login-delivery assertion tolerate the documented startup 503 page. The new server readiness path is separately polled by the spawn helper.
- One mixed integration run: 40 tests PASS before the host disk entered critical state. A later `test_unified_env` run was refused by resource admission when available root space measured 95.38% critical; no GPU fault was implicated.
- Resource gate denies **new** CPU/GPU notebook starts at critical disk or below the configured minimum memory. Existing servers are not killed. A controlled test confirmed Chinese error response and teacher-visible snapshot.
- Seeder descriptor leak regression is retained; Hub fd count stayed low in sampled runs.

## Unresolved admin/security items

- GitHub repository is still public and teacher answers remain in Git history. `teacher_resources/` is ignored for new commits, but no history rewrite/repo privatization was performed.
- Credential rotation is still an administrator action; no real student credentials were changed.
- Username-based historical identity remains; UUID migration not started.
- Hub API token/active server revocation on account disable, strict container network partitioning, exams, NLTK, and spaced-repetition learning state are not complete.
