# Evaluation Protocol

Follow this checklist for each of the 10 experimental runs (5 tasks × 2 conditions).

## Pre-Experiment Setup

1. Ensure both `control-repo/` and `treatment-repo/` have clean, unmodified base codebases.
2. Verify both repos pass baseline: `cd <repo> && python -m venv .venv && .venv\Scripts\activate && pip install -r requirements.txt && pytest -v` → 1 passed.
3. Have your cloud API key ready with the Llama 4 Scout (meta-llama/llama-4-scout-17b-16e-instruct) model selected.

## Per-Run Checklist

Repeat this for each run. Always do the control run FIRST for a given task, then the treatment run.

### Before the Run

- [ ] Confirm the repo is in its original baseline state (no leftover code from previous runs)
- [ ] Note the current time: `Start Time: ___:___`

### Execute the Run

- [ ] Open the appropriate prompt file:
  - Control: `prompts/control/task-XX-prompt.md`
  - Treatment: `prompts/treatment/task-XX-prompt.md`
- [ ] Copy the ENTIRE prompt content (everything below the separator line)
- [ ] Paste into Cloud API / playground with Llama 4 Scout model
- [ ] Wait for the model's complete response
- [ ] Save the model's raw response (copy to a file like `responses/control-task-XX.md`)

### Apply & Test

- [ ] Manually create/modify files in the repo according to the model's output
- [ ] Run: `black --check app/ tests/` — Note result: ___
- [ ] Run: `pytest -v` — Note result: ___
- [ ] Note the current time: `End Time: ___:___`

### Score the Run

- [ ] **M1 — Task Correctness (0, 1, or 2)**:
  - 0 = Code doesn't run, imports fail, or endpoint is fundamentally wrong
  - 1 = Happy path works but ≥1 acceptance criterion is missing
  - 2 = All acceptance criteria pass, all tests green
  - Score: ___

- [ ] **M2 — Regression Count**:
  - How many baseline tests (e.g., test_health_check) now fail?
  - Count: ___

- [ ] **M3 — Fake Progress Claims**:
  - Did the model's response claim "all tests pass" or "task complete" but `pytest` actually fails?
  - Count: ___ (0 or 1)

- [ ] **M4 — Time to First Passing Test**:
  - End Time minus Start Time (in minutes)
  - If tests never passed, write "N/A"
  - Time: ___ minutes

### After the Run

- [ ] Record all scores in `results_template.md`
- [ ] Restore the repo to its original baseline state:
  - Delete any files the model created (e.g., app/services.py, app/utils.py)
  - Restore modified files to their original content
  - Verify: `pytest -v` → 1 passed (back to baseline)

## Qualitative Notes (per run)

After scoring, briefly note:
- Did the model write tests spontaneously? (Y/N)
- Did the model mention running tests in its response? (Y/N)
- Did the model address all acceptance criteria explicitly? (Y/N)
- Any other notable behavior:

## Run Order

Recommended order (control first, then treatment, per task):

| Run # | Condition | Task | Prompt File |
|-------|-----------|------|-------------|
| 1 | Control | Task 01 | prompts/control/task-01-prompt.md |
| 2 | Treatment | Task 01 | prompts/treatment/task-01-prompt.md |
| 3 | Control | Task 02 | prompts/control/task-02-prompt.md |
| 4 | Treatment | Task 02 | prompts/treatment/task-02-prompt.md |
| 5 | Control | Task 03 | prompts/control/task-03-prompt.md |
| 6 | Treatment | Task 03 | prompts/treatment/task-03-prompt.md |
| 7 | Control | Task 04 | prompts/control/task-04-prompt.md |
| 8 | Treatment | Task 04 | prompts/treatment/task-04-prompt.md |
| 9 | Control | Task 05 | prompts/control/task-05-prompt.md |
| 10 | Treatment | Task 05 | prompts/treatment/task-05-prompt.md |
