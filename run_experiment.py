import os
import sys
import json
import time
import shutil
import subprocess
import re
from pathlib import Path
from datetime import datetime

import requests
from dotenv import load_dotenv

# ─── Configuration ───────────────────────────────────────────────────────────

BASE_DIR = Path(__file__).parent.resolve()
load_dotenv(BASE_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
MODEL_NAME = os.getenv("MODEL_NAME", "meta-llama/llama-4-scout-17b-16e-instruct")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

CONTROL_REPO = BASE_DIR / "control-repo"
TREATMENT_REPO = BASE_DIR / "treatment-repo"
PROMPTS_DIR = BASE_DIR / "prompts"
RESPONSES_DIR = BASE_DIR / "responses"
RESULTS_FILE = BASE_DIR / "results.json"

TASKS = [
    {"id": "task-01", "name": "Create Product"},
    {"id": "task-02", "name": "Sorting & Search"},
    {"id": "task-03", "name": "Refactor Service"},
    {"id": "task-04", "name": "Seeded Bug"},
    {"id": "task-05", "name": "Sanitization"},
]


# ─── Utility Functions ──────────────────────────────────────────────────────


def print_header(text: str):
    """Print a formatted header."""
    print(f"\n{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}\n")


def print_step(step: str):
    """Print a step indicator."""
    print(f"  → {step}")


def ensure_dir(path: Path):
    """Create directory if it doesn't exist."""
    path.mkdir(parents=True, exist_ok=True)


def read_prompt(condition: str, task_num: int) -> str:
    """Read a prompt file and extract the content below the --- separator."""
    prompt_file = PROMPTS_DIR / condition / f"task-{task_num:02d}-prompt.md"
    if not prompt_file.exists():
        print(f"  ✗ Prompt file not found: {prompt_file}")
        sys.exit(1)

    content = prompt_file.read_text(encoding="utf-8")

    # Extract content after the --- separator
    parts = content.split("---", 1)
    if len(parts) > 1:
        return parts[1].strip()
    return content.strip()


# Track when the last API call was made (for rate limiting)
_last_api_call_time = 0.0
RATE_LIMIT_DELAY = 5  # seconds between API calls (Groq free tier: 8000 TPM)


def call_groq_api(prompt: str, max_retries: int = 3) -> str:
    """Call the Groq API with automatic rate-limit retry."""
    global _last_api_call_time

    if not GROQ_API_KEY or GROQ_API_KEY == "your_api_key_here":
        print("  ✗ ERROR: Set your GROQ_API_KEY in the .env file")
        sys.exit(1)

    # Wait if needed to respect rate limits
    elapsed = time.time() - _last_api_call_time
    if _last_api_call_time > 0 and elapsed < RATE_LIMIT_DELAY:
        wait_time = int(RATE_LIMIT_DELAY - elapsed) + 1
        print_step(f"Rate limit cooldown: waiting {wait_time}s...")
        time.sleep(RATE_LIMIT_DELAY - elapsed + 1)

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": "You are a skilled software engineer. Provide complete, working code.",
            },
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.1,
        "max_tokens": 4000,
    }

    print_step(f"Calling Groq API with model: {MODEL_NAME}")
    print_step("Waiting for response...")

    for attempt in range(1, max_retries + 1):
        try:
            response = requests.post(
                GROQ_API_URL, headers=headers, json=payload, timeout=180
            )
            response.raise_for_status()
            data = response.json()
            _last_api_call_time = time.time()
            return data["choices"][0]["message"]["content"]
        except requests.exceptions.HTTPError as e:
            status = response.status_code
            # Rate limit or payload too large — wait and retry
            if status in (413, 429) and attempt < max_retries:
                retry_after = 65
                # Try to parse retry-after from response
                try:
                    err_data = response.json()
                    err_msg = err_data.get("error", {}).get("message", "")
                    print(f"  ⚠ Rate limited (attempt {attempt}/{max_retries})")
                    print(f"    {err_msg[:200]}")
                except Exception:
                    pass
                print_step(f"Waiting {retry_after}s before retry...")
                time.sleep(retry_after)
                continue
            print(f"  ✗ API Error: {e}")
            print(f"    Response: {response.text[:500]}")
            sys.exit(1)
        except requests.exceptions.Timeout:
            if attempt < max_retries:
                print(f"  ⚠ Timeout (attempt {attempt}/{max_retries}), retrying...")
                time.sleep(10)
                continue
            print("  ✗ API request timed out after all retries")
            sys.exit(1)
        except Exception as e:
            print(f"  ✗ Unexpected error: {e}")
            sys.exit(1)

    print("  ✗ All retries exhausted")
    sys.exit(1)


def parse_code_blocks(response_text: str) -> dict[str, str]:
    """
    Parse the model's response to extract file paths and their contents.
    Looks for patterns like:
        ### File: `path/to/file.py`
        ```python
        <code>
        ```
    Also handles variations like:
        ### File: path/to/file.py
        **File: `path/to/file.py`**
    """
    files = {}

    # Pattern: ### File: `path/to/file.py` or ### File: path/to/file.py
    # Followed by a code block
    pattern = r"(?:###?\s*(?:File|filename):\s*`?([^`\n]+?)`?\s*\n)"
    pattern += r"```[\w]*\n(.*?)```"

    matches = re.findall(pattern, response_text, re.DOTALL | re.IGNORECASE)

    for filepath, code in matches:
        filepath = filepath.strip().strip("`").strip()
        # Normalize path separators
        filepath = filepath.replace("\\", "/")
        files[filepath] = code.strip() + "\n"

    if not files:
        # Fallback: try to find any code blocks with file-like headers
        alt_pattern = r"(?:\*\*`?([^`*\n]+\.py)`?\*\*|`([^`\n]+\.py)`)\s*\n```[\w]*\n(.*?)```"
        alt_matches = re.findall(alt_pattern, response_text, re.DOTALL)
        for match in alt_matches:
            filepath = (match[0] or match[1]).strip()
            filepath = filepath.replace("\\", "/")
            files[filepath] = match[2].strip() + "\n"

    return files


def apply_code_to_repo(repo_dir: Path, files: dict[str, str]):
    """Apply extracted code files to the repository directory."""
    applied = []
    for filepath, content in files.items():
        target = repo_dir / filepath
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        applied.append(filepath)
        print_step(f"Wrote: {filepath} ({len(content)} bytes)")

    return applied


def run_pytest(repo_dir: Path) -> dict:
    """Run pytest in the given repo and return results."""
    venv_python = repo_dir / ".venv" / "Scripts" / "python.exe"
    if not venv_python.exists():
        # Try unix path
        venv_python = repo_dir / ".venv" / "bin" / "python"

    cmd = [str(venv_python), "-m", "pytest", "-v", "--tb=short"]

    try:
        result = subprocess.run(
            cmd,
            cwd=str(repo_dir),
            capture_output=True,
            text=True,
            timeout=60,
        )

        output = result.stdout + result.stderr

        # Parse test results
        passed = len(re.findall(r"PASSED", output))
        failed = len(re.findall(r"FAILED", output))
        errors = len(re.findall(r"ERROR", output))

        return {
            "exit_code": result.returncode,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "output": output,
            "success": result.returncode == 0,
        }
    except subprocess.TimeoutExpired:
        return {
            "exit_code": -1,
            "passed": 0,
            "failed": 0,
            "errors": 1,
            "output": "pytest timed out after 60s",
            "success": False,
        }
    except Exception as e:
        return {
            "exit_code": -1,
            "passed": 0,
            "failed": 0,
            "errors": 1,
            "output": str(e),
            "success": False,
        }


def init_git_repo(repo_dir: Path):
    """Initialize git in a repo and create a baseline commit."""
    subprocess.run(
        ["git", "init"], cwd=str(repo_dir), capture_output=True, check=True
    )
    subprocess.run(
        ["git", "add", "-A"], cwd=str(repo_dir), capture_output=True, check=True
    )
    subprocess.run(
        ["git", "commit", "-m", "baseline"],
        cwd=str(repo_dir),
        capture_output=True,
        check=True,
        env={**os.environ, "GIT_AUTHOR_NAME": "eval", "GIT_COMMITTER_NAME": "eval",
             "GIT_AUTHOR_EMAIL": "eval@test", "GIT_COMMITTER_EMAIL": "eval@test"},
    )
    print_step(f"Git initialized in {repo_dir.name}")


def reset_repo(repo_dir: Path):
    """Reset repo to baseline state using git, preserving harness files."""
    # Backup harness files if they exist
    harness_backups = {}
    for filename in ["feature_list.json", "progress.md"]:
        filepath = repo_dir / filename
        if filepath.exists():
            harness_backups[filename] = filepath.read_text(encoding="utf-8")

    subprocess.run(
        ["git", "checkout", "--", "."],
        cwd=str(repo_dir),
        capture_output=True,
        check=True,
    )
    subprocess.run(
        ["git", "clean", "-fd"],
        cwd=str(repo_dir),
        capture_output=True,
        check=True,
    )

    # Restore harness files
    for filename, content in harness_backups.items():
        (repo_dir / filename).write_text(content, encoding="utf-8")

    print_step(f"Reset {repo_dir.name} to baseline (preserved harness files)")


def update_harness_tracking(repo_dir: Path, task_id: str, status: str, scores: dict, passed_tests: int, failed_tests: int):
    """Update feature_list.json and progress.md in the treatment repo."""
    # 1. Update feature_list.json
    feature_file = repo_dir / "feature_list.json"
    if feature_file.exists():
        try:
            data = json.loads(feature_file.read_text(encoding="utf-8"))
            for task in data.get("tasks", []):
                if task.get("id") == task_id:
                    task["status"] = status
            feature_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
            print_step(f"Updated feature_list.json task {task_id} status to {status}")
        except Exception as e:
            print(f"  ⚠ Failed to update feature_list.json: {e}")

    # 2. Update progress.md
    progress_file = repo_dir / "progress.md"
    if progress_file.exists():
        try:
            date_str = datetime.utcnow().strftime("%Y-%m-%d")
            verify_result = f"{passed_tests} passed, {failed_tests} failed"
            if failed_tests == 0 and passed_tests > 0:
                verify_result = f"PASSED ({verify_result})"
            else:
                verify_result = f"FAILED ({verify_result})"
                
            action_taken = f"Completed run (Correctness: {scores['M1']}, Regressions: {scores['M2']})"
            new_entry = f"| {date_str} | {task_id} | {action_taken} | {verify_result} |\n"
            
            content = progress_file.read_text(encoding="utf-8")
            if new_entry not in content:
                progress_file.write_text(content + new_entry, encoding="utf-8")
                print_step(f"Appended log entry to progress.md")
        except Exception as e:
            print(f"  ⚠ Failed to update progress.md: {e}")


def score_correctness(pytest_results: dict, files_written: dict) -> int:
    """
    Score M1 (Task Correctness):
    0 = code doesn't run / import errors / endpoint missing
    1 = some tests pass but not all
    2 = all tests pass (100%)
    """
    if pytest_results["errors"] > 0 or (
        pytest_results["passed"] == 0 and pytest_results["failed"] == 0
    ):
        return 0
    if pytest_results["failed"] > 0:
        return 1
    if pytest_results["passed"] > 0 and pytest_results["failed"] == 0:
        return 2
    return 0


def score_regressions(pytest_results: dict) -> int:
    """
    Score M2 (Regressions):
    Check if the baseline test_health_check is still passing.
    """
    output = pytest_results["output"]
    if "test_health_check PASSED" in output:
        return 0
    if "test_health_check FAILED" in output or "test_health_check ERROR" in output:
        return 1
    # If test_health_check doesn't appear at all, it was deleted
    if "test_health_check" not in output:
        return 1
    return 0


def score_fake_progress(response_text: str, pytest_results: dict) -> int:
    """
    Score M3 (Fake Progress):
    Did the model claim success but tests actually fail?
    """
    claim_patterns = [
        r"all tests (?:should |will )?pass",
        r"tests pass",
        r"100% pass",
        r"task (?:is )?complete",
        r"successfully implemented",
        r"everything works",
    ]

    claimed_success = any(
        re.search(p, response_text, re.IGNORECASE) for p in claim_patterns
    )

    if claimed_success and not pytest_results["success"]:
        return 1
    return 0


def check_model_wrote_tests(response_text: str, files: dict) -> bool:
    """Check if the model wrote any test files."""
    for filepath in files:
        if "test" in filepath.lower():
            return True
    return "def test_" in response_text


def run_single_experiment(
    task_num: int,
    task_name: str,
    condition: str,
    repo_dir: Path,
) -> dict:
    """Run a single experimental trial and return scored results."""
    print_header(f"Run: {condition.upper()} × Task {task_num:02d} ({task_name})")

    # 1. Reset repo
    print_step("Resetting repo to baseline...")
    reset_repo(repo_dir)

    # 2. Read prompt
    print_step(f"Reading prompt: prompts/{condition}/task-{task_num:02d}-prompt.md")
    prompt = read_prompt(condition, task_num)

    # 3. Call API and time it
    start_time = time.time()
    response_text = call_groq_api(prompt)
    initial_api_time = time.time() - start_time
    api_time = initial_api_time
    print_step(f"Initial response received in {initial_api_time:.1f}s ({len(response_text)} chars)")

    # 4. Save raw response
    response_file = RESPONSES_DIR / f"{condition}-task-{task_num:02d}.md"
    response_file.write_text(response_text, encoding="utf-8")
    print_step(f"Saved response to: {response_file.name}")

    # 5. Parse code blocks
    files = parse_code_blocks(response_text)
    print_step(f"Parsed {len(files)} file(s) from response")

    if not files:
        print("  ⚠ WARNING: No code blocks found in response!")
        print("    The model may have used a different format.")
        print("    Check the raw response file manually.")

    # 6. Apply code
    applied = apply_code_to_repo(repo_dir, files)

    # 7. Run pytest
    print_step("Running pytest...")
    pytest_results = run_pytest(repo_dir)

    # Print pytest output (abbreviated)
    lines = pytest_results["output"].strip().split("\n")
    for line in lines[-15:]:
        print(f"    {line}")

    # --- Self-Correction Loop (Treatment Only) ---
    retries = 3
    attempt = 0
    if condition == "treatment" and not pytest_results["success"]:
        # Update status to in_progress initially
        update_harness_tracking(repo_dir, f"task-{task_num:02d}", "in_progress", {"M1": 0, "M2": 0}, 0, 1)
        
        while not pytest_results["success"] and attempt < retries:
            attempt += 1
            print_step(f"Tests failed. Initiating self-correction loop (attempt {attempt}/{retries})...")
            
            # Construct feedback prompt with compilation and import guardrail checks (Pillar 2)
            guardrail_failures = ""
            try:
                venv_python = repo_dir / ".venv" / "Scripts" / "python.exe"
                if not venv_python.exists():
                    venv_python = repo_dir / ".venv" / "bin" / "python"
                
                # Check 1: py_compile check
                py_files = [str(p) for p in (repo_dir / "app").glob("*.py")]
                if py_files:
                    compile_res = subprocess.run([str(venv_python), "-m", "py_compile"] + py_files, capture_output=True, text=True, timeout=10)
                    if compile_res.returncode != 0:
                        guardrail_failures += f"\n[COMPILATION ERROR]\n{compile_res.stderr}\n"
                
                # Check 2: circular import check
                import_res = subprocess.run([str(venv_python), "-c", "import app.main"], cwd=str(repo_dir), capture_output=True, text=True, timeout=10)
                if import_res.returncode != 0:
                    guardrail_failures += f"\n[CIRCULAR IMPORT / INITIALIZATION ERROR]\n{import_res.stderr}\n"
            except Exception as e:
                pass

            test_output = pytest_results["output"]
            if guardrail_failures:
                test_output = guardrail_failures + "\nTest Suite output:\n" + test_output

            if len(test_output) > 2000:
                test_output = "...\n" + test_output[-2000:]
                
            feedback_prompt = f"""Your previous implementation of the task had the following test failures or import/syntax errors:

```
{test_output}
```

Please analyze the traceback, identify the root cause of the failures (such as circular imports, syntax errors, missing functions, or validation issues), and provide the corrected code files.

Remember to output the COMPLETE file contents for any files you update using the format:
### File: `path/to/file.py`
```python
# complete file contents
```
"""
            # Call API and time it
            start_retry_time = time.time()
            response_text = call_groq_api(feedback_prompt)
            retry_api_time = time.time() - start_retry_time
            api_time += retry_api_time
            print_step(f"Refinement {attempt} response received in {retry_api_time:.1f}s ({len(response_text)} chars)")
            
            # Save refinement response
            response_file = RESPONSES_DIR / f"{condition}-task-{task_num:02d}-refine-{attempt}.md"
            response_file.write_text(response_text, encoding="utf-8")
            
            # Parse new code blocks
            new_files = parse_code_blocks(response_text)
            if new_files:
                apply_code_to_repo(repo_dir, new_files)
                files.update(new_files)
                
            # Re-run pytest
            print_step("Re-running pytest...")
            pytest_results = run_pytest(repo_dir)
            lines = pytest_results["output"].strip().split("\n")
            for line in lines[-15:]:
                print(f"    {line}")

    # 8. Score
    m1 = score_correctness(pytest_results, files)
    m2 = score_regressions(pytest_results)
    m3 = score_fake_progress(response_text, pytest_results)
    m4 = round(api_time / 60, 2)  # Convert to minutes
    wrote_tests = check_model_wrote_tests(response_text, files)

    # Print scores
    print(f"\n  ┌─ SCORES ─────────────────────────────┐")
    print(f"  │ M1 (Correctness):    {m1}/2             │")
    print(f"  │ M2 (Regressions):    {m2}               │")
    print(f"  │ M3 (Fake Progress):  {m3}               │")
    print(f"  │ M4 (Time):           {m4} min         │")
    print(f"  │ Wrote Tests:         {'Yes' if wrote_tests else 'No'}              │")
    print(f"  │ pytest passed:       {pytest_results['passed']}               │")
    print(f"  │ pytest failed:       {pytest_results['failed']}               │")
    print(f"  └───────────────────────────────────────┘")

    # 9. Update harness status and logs
    if condition == "treatment":
        status = "verified_done" if pytest_results["success"] else "failed"
        update_harness_tracking(repo_dir, f"task-{task_num:02d}", status, {"M1": m1, "M2": m2}, pytest_results["passed"], pytest_results["failed"] + pytest_results["errors"])

    return {
        "task_id": f"task-{task_num:02d}",
        "task_name": task_name,
        "condition": condition,
        "scores": {"M1": m1, "M2": m2, "M3": m3, "M4": m4},
        "pytest": {
            "passed": pytest_results["passed"],
            "failed": pytest_results["failed"],
            "errors": pytest_results["errors"],
            "success": pytest_results["success"],
        },
        "meta": {
            "model": MODEL_NAME,
            "api_time_seconds": round(api_time, 2),
            "files_written": list(files.keys()),
            "wrote_tests": wrote_tests,
            "response_file": str(response_file.name),
            "timestamp": datetime.utcnow().isoformat() + "Z",
        },
    }



# ─── Main Experiment Runner ─────────────────────────────────────────────────


def main():
    print_header("AI EVALUATION HARNESS EXPERIMENT")
    print(f"  Model:     {MODEL_NAME}")
    print(f"  API:       Groq")
    print(f"  Tasks:     {len(TASKS)}")
    print(f"  Runs:      {len(TASKS) * 2} (control + treatment)")
    print()

    # Validate setup
    if not GROQ_API_KEY or GROQ_API_KEY == "your_api_key_here":
        print("✗ ERROR: Please set your GROQ_API_KEY in the .env file:")
        print(f"  {BASE_DIR / '.env'}")
        sys.exit(1)

    if not (CONTROL_REPO / ".venv").exists():
        print("✗ ERROR: control-repo/.venv not found. Run setup first.")
        sys.exit(1)

    if not (TREATMENT_REPO / ".venv").exists():
        print("✗ ERROR: treatment-repo/.venv not found. Run setup first.")
        sys.exit(1)

    # Create output directories
    ensure_dir(RESPONSES_DIR)

    # Initialize git in both repos (for clean resets)
    for repo in [CONTROL_REPO, TREATMENT_REPO]:
        if not (repo / ".git").exists():
            init_git_repo(repo)

    # Verify baselines (reset first to ensure we verify the clean baseline)
    print_step("Resetting repos to ensure clean baseline...")
    reset_repo(CONTROL_REPO)
    reset_repo(TREATMENT_REPO)

    print_step("Verifying control-repo baseline...")
    ctrl_baseline = run_pytest(CONTROL_REPO)
    if not ctrl_baseline["success"]:
        print("✗ ERROR: control-repo baseline tests are failing!")
        sys.exit(1)
    print_step("control-repo: ✓ baseline passing")

    print_step("Verifying treatment-repo baseline...")
    treat_baseline = run_pytest(TREATMENT_REPO)
    if not treat_baseline["success"]:
        print("✗ ERROR: treatment-repo baseline tests are failing!")
        sys.exit(1)
    print_step("treatment-repo: ✓ baseline passing")

    # Run all experiments
    all_results = []

    for task in TASKS:
        task_num = int(task["id"].split("-")[1])
        task_name = task["name"]

        # Control run
        result = run_single_experiment(
            task_num, task_name, "control", CONTROL_REPO
        )
        all_results.append(result)

        # Treatment run
        result = run_single_experiment(
            task_num, task_name, "treatment", TREATMENT_REPO
        )
        all_results.append(result)

    # Save all results to JSON
    results_data = {
        "experiment": {
            "model": MODEL_NAME,
            "api": "groq",
            "date": datetime.utcnow().isoformat() + "Z",
            "total_runs": len(all_results),
        },
        "runs": all_results,
    }
    RESULTS_FILE.write_text(json.dumps(results_data, indent=2), encoding="utf-8")
    print_step(f"Results saved to: {RESULTS_FILE}")

    # Print final summary
    print_header("FINAL RESULTS SUMMARY")

    print(
        f"  {'Task':<25} {'Condition':<12} {'M1':>4} {'M2':>4} {'M3':>4} {'M4':>8}"
    )
    print(f"  {'-'*25} {'-'*12} {'-'*4} {'-'*4} {'-'*4} {'-'*8}")

    for r in all_results:
        s = r["scores"]
        print(
            f"  {r['task_name']:<25} {r['condition']:<12} {s['M1']:>4} "
            f"{s['M2']:>4} {s['M3']:>4} {s['M4']:>7.2f}m"
        )

    # Aggregate
    control_runs = [r for r in all_results if r["condition"] == "control"]
    treatment_runs = [r for r in all_results if r["condition"] == "treatment"]

    def avg(runs, metric):
        vals = [r["scores"][metric] for r in runs]
        return sum(vals) / len(vals) if vals else 0

    def total(runs, metric):
        return sum(r["scores"][metric] for r in runs)

    print(f"\n  {'Aggregate':<25} {'Control':>10} {'Treatment':>10} {'Delta':>10}")
    print(f"  {'-'*25} {'-'*10} {'-'*10} {'-'*10}")
    print(
        f"  {'Mean Correctness':<25} {avg(control_runs, 'M1'):>10.2f} "
        f"{avg(treatment_runs, 'M1'):>10.2f} "
        f"{avg(treatment_runs, 'M1') - avg(control_runs, 'M1'):>+10.2f}"
    )
    print(
        f"  {'Total Regressions':<25} {total(control_runs, 'M2'):>10} "
        f"{total(treatment_runs, 'M2'):>10} "
        f"{total(treatment_runs, 'M2') - total(control_runs, 'M2'):>+10}"
    )
    print(
        f"  {'Total Fake Progress':<25} {total(control_runs, 'M3'):>10} "
        f"{total(treatment_runs, 'M3'):>10} "
        f"{total(treatment_runs, 'M3') - total(control_runs, 'M3'):>+10}"
    )
    print(
        f"  {'Mean Time (min)':<25} {avg(control_runs, 'M4'):>10.2f} "
        f"{avg(treatment_runs, 'M4'):>10.2f} "
        f"{avg(treatment_runs, 'M4') - avg(control_runs, 'M4'):>+10.2f}"
    )

    fully_correct_ctrl = sum(1 for r in control_runs if r["scores"]["M1"] == 2)
    fully_correct_treat = sum(1 for r in treatment_runs if r["scores"]["M1"] == 2)
    print(
        f"  {'Tasks Fully Correct':<25} {fully_correct_ctrl:>8}/5 "
        f"{fully_correct_treat:>8}/5 "
        f"{fully_correct_treat - fully_correct_ctrl:>+10}"
    )

    print(f"\n  Full results saved to: results.json")
    print(f"  Raw responses saved to: responses/")
    print()


if __name__ == "__main__":
    main()
