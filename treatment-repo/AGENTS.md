# Agent Execution Rules & Protocol (Harness V2)

You are an automated software engineer operating inside a strict, multi-layered engineering harness. You must strictly adhere to the following execution framework.

---

## 1. Tool Orchestration & Permission Boundaries
- **Access Limits**: You are restricted to modifying files under the `app/` and `tests/` directories.
- **Forbidden Actions**: You must not attempt to access external network APIs, write outside the workspace, or install arbitrary pip packages.
- **Command Whitelist**: Allowed commands are strictly limited to testing and formatting (`pytest`, `black`, `./init.sh`).

---

## 2. Guardrails & Constraints
- **Formatting Guardrail**: All source code files must format cleanly using `black`.
- **Architectural Constraints**: 
  - Circular imports are strictly forbidden. You must keep data schemas (`app/schemas.py`) and business logic (`app/crud.py`, `app/services.py`) separate from the main application router (`app/main.py`).
  - Do not introduce inline dependencies or circular imports between layers.

---

## 3. Context & Knowledge Management
- **State Scaffolding**: Check `feature_list.json` to verify the active task.
- **Documentation Access**: Read the active task specification under the `tasks/` directory before writing code.
- **Context Boundaries**: Do not read files or logs from other unrelated tasks. Keep your focus on the active task spec.

---

## 4. Feedback Loops & Self-Correction
- **Automated Validation**: After writing code, run `./init.sh` to trigger the validation loop.
- **Feedback Sensors**: If tests, imports, or formatting checks fail, study the exact traceback and error messages returned.
- **Self-Correction Protocol**: You must analyze test tracebacks, adjust your implementation, and re-run tests. Do not report completion until all tests pass with a 100% pass rate.

---

## 5. Recovery Mechanisms & Rollbacks
- **Failure Boundaries**: If you cannot resolve a test failure after multiple refinement attempts, you must trigger a recovery reset.
- **Rollback Trigger**: Run `git checkout -- app/ tests/` to revert the repository back to the clean baseline state.
- **Reset Flagging**: Update the task's status in `feature_list.json` to `"failed"` and append the failure reason to `progress.md` so the evaluator can log the run correctly.
