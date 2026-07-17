import os
import sys
import json
import time
import subprocess
import re
import argparse
import shutil
from pathlib import Path
from datetime import datetime

# ─── Configuration & Args ───────────────────────────────────────────────────

parser = argparse.ArgumentParser(description="Ralph — Autonomous Spec-Driven Loop")
parser.add_argument("--max-iter", type=int, default=int(os.getenv("RALPH_MAX_ITER", 15)), help="Hard cap on iterations")
parser.add_argument("--worktree", action="store_true", default=bool(os.getenv("RALPH_WORKTREE", False)), help="Run inside a fresh git worktree")
parser.add_argument("--branch", type=str, default=os.getenv("RALPH_BRANCH", ""), help="Branch name for worktree mode")
parser.add_argument("--cleanup", action="store_true", default=bool(os.getenv("RALPH_CLEANUP", False)), help="Remove worktree on success")
args = parser.parse_args()

# Locate main repository root and .env
# We are currently in treatment-repo/ralph/
RALPH_DIR = Path(__file__).parent.resolve()
REPO_ROOT = RALPH_DIR.parent.resolve()

# Load credentials from .env in REPO_ROOT or parent of REPO_ROOT
dotenv_path = REPO_ROOT / ".env"
if not dotenv_path.exists():
    dotenv_path = REPO_ROOT.parent / ".env"

if dotenv_path.exists():
    # Parse env manually to avoid dependency requirement
    for line in dotenv_path.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ[k.strip()] = v.strip().strip('"').strip("'")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
MODEL_NAME = os.getenv("MODEL_NAME", "meta-llama/llama-4-scout-17b-16e-instruct")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"


# ─── Git Worktree Isolation Handler ──────────────────────────────────────────

def setup_worktree() -> tuple[Path, str]:
    """Sets up a fresh git worktree and branch for isolated execution."""
    print("=== [Ralph] Setting up isolated Git Worktree ===")
    
    # Generate branch name
    timestamp = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    branch_name = args.branch if args.branch else f"ralph/run-{timestamp}"
    
    # Generate worktree path (outside the main workspace)
    worktree_parent = REPO_ROOT.parent / "ralph-worktrees"
    worktree_parent.mkdir(exist_ok=True)
    worktree_path = worktree_parent / branch_name.replace("/", "_")
    
    if worktree_path.exists():
        print(f"Error: Worktree path already exists at {worktree_path}")
        sys.exit(1)
        
    print(f"Creating branch: {branch_name}")
    subprocess.run(["git", "branch", branch_name], cwd=str(REPO_ROOT), check=True, capture_output=True)
    
    print(f"Creating worktree at: {worktree_path}")
    subprocess.run(["git", "worktree", "add", "-b", branch_name, str(worktree_path), "origin/main" if not args.branch else branch_name], cwd=str(REPO_ROOT), capture_output=True)
    
    # If the check out is empty or we want to start from the current main branch state:
    subprocess.run(["git", "checkout", "main"], cwd=str(worktree_path), capture_output=True)
    subprocess.run(["git", "checkout", "-b", branch_name], cwd=str(worktree_path), capture_output=True)
    
    # Copy credentials to the worktree
    if dotenv_path.exists():
        shutil.copy2(dotenv_path, worktree_path / ".env")
        
    print(f"✓ Isolated worktree successfully initialized at: {worktree_path}\n")
    return worktree_path, branch_name


# ─── API & Harness Utility Functions ─────────────────────────────────────────

def call_groq_api(prompt: str) -> str:
    """Call the Groq API using requests."""
    import requests
    if not GROQ_API_KEY:
        print("✗ ERROR: GROQ_API_KEY is missing. Verify your .env configuration.")
        sys.exit(1)

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": "You are a skilled software engineer operating inside an autonomous loop. Modify files by outputting complete file contents.",
            },
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.1,
        "max_tokens": 4000,
    }

    try:
        response = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=120)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"✗ Groq API Call Failed: {e}")
        if 'response' in locals():
            print(f"Response: {response.text[:500]}")
        sys.exit(1)


def parse_and_apply_code_blocks(response_text: str, work_dir: Path):
    """Parse output response and write complete files to disk."""
    # Pattern: ### File: `path/to/file.py` followed by code block
    pattern = r"(?:###?\s*(?:File|filename):\s*`?([^`\n]+?)`?\s*\n)```[\w]*\n(.*?)```"
    matches = re.findall(pattern, response_text, re.DOTALL | re.IGNORECASE)

    for filepath, code in matches:
        filepath = filepath.strip().strip("`").strip().replace("\\", "/")
        target = work_dir / filepath
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(code.strip() + "\n", encoding="utf-8")
        print(f"  → Wrote file: {filepath}")


def run_tests(work_dir: Path) -> tuple[bool, str]:
    """Execute pytest validation."""
    venv_python = work_dir / ".venv" / "Scripts" / "python.exe"
    if not venv_python.exists():
        venv_python = work_dir / ".venv" / "bin" / "python"
        
    # If no virtualenv exists in worktree, fallback to system python
    python_cmd = str(venv_python) if venv_python.exists() else sys.executable
    
    cmd = [python_cmd, "-m", "pytest", "-v", "--tb=short"]
    try:
        result = subprocess.run(cmd, cwd=str(work_dir), capture_output=True, text=True, timeout=30)
        return result.returncode == 0, result.stdout + result.stderr
    except Exception as e:
        return False, f"Test execution failed: {e}"


def get_codebase_state(work_dir: Path) -> str:
    """Scan and list current file contents in app/ and tests/."""
    state = []
    for folder in ["app", "tests"]:
        dir_path = work_dir / folder
        if not dir_path.exists():
            continue
        for file_path in dir_path.glob("**/*.py"):
            rel_path = file_path.relative_to(work_dir)
            content = file_path.read_text(encoding="utf-8")
            state.append(f"### File: `{rel_path}`\n```python\n{content}```\n")
    return "\n".join(state)


# ─── Autonomous Loop Execution ────────────────────────────────────────────────

def run_loop(work_dir: Path):
    """Executes the spec-driven autonomous loop inside the target directory."""
    print(f"=== [Ralph] Beginning Autonomous Loop inside: {work_dir} ===")
    
    ralph_dir = work_dir / "ralph"
    ralph_dir.mkdir(exist_ok=True)
    
    prompt_file = ralph_dir / "PROMPT.md"
    done_file = ralph_dir / "DONE.txt"
    fix_plan_file = ralph_dir / "fix_plan.md"
    log_file = ralph_dir / "ralph.log"
    
    if not prompt_file.exists():
        # Copy template spec if missing
        template_spec = RALPH_DIR / "PROMPT.md"
        if template_spec.exists():
            shutil.copy2(template_spec, prompt_file)
        else:
            prompt_file.write_text("# Goal\nImplement backend features.\n\n# Spec\n- Pytest passes.", encoding="utf-8")

    # Initialize log
    log_file.write_text(f"=== [Ralph Log] Started: {datetime.utcnow().isoformat()} ===\n", encoding="utf-8")

    # Main Loop
    for iteration in range(1, args.max_iter + 1):
        print(f"\n--- [Ralph] Iteration {iteration}/{args.max_iter} ---")
        
        # 1. Check DONE sentinel
        if done_file.exists():
            print(f"✓ DONE.txt sentinel detected! Specification satisfied. Exiting at iteration {iteration-1}.")
            return True
            
        # 2. Gather context
        spec_content = prompt_file.read_text(encoding="utf-8")
        fix_plan = fix_plan_file.read_text(encoding="utf-8") if fix_plan_file.exists() else "No iterations logged yet."
        codebase_state = get_codebase_state(work_dir)
        
        # 3. Construct prompt
        system_prompt = f"""You are Ralph, an autonomous coding agent executing inside a tight feedback loop.
Your task is to satisfy the specification defined in `ralph/PROMPT.md`.

## INSTRUCTIONS:
1. Review the specification (`ralph/PROMPT.md`).
2. Review your previous `ralph/fix_plan.md` state.
3. Review the current code blocks.
4. Perform ONE logical unit of work (create a file, implement a function, or write tests).
5. ALWAYS maintain the `ralph/fix_plan.md` file: append a new `## Iteration {iteration}` entry documenting:
   - What you changed
   - Validation result
   - Next steps
6. If and only if ALL acceptance criteria in the spec are satisfied and pytest runs at 100% pass rate, create the `ralph/DONE.txt` file containing the single word 'DONE'.

## OUTPUT FORMAT:
You must provide the COMPLETE file contents for any file you write or update:
### File: `path/to/file.py`
```python
[code]
```

Or for fix plan / done text:
### File: `ralph/fix_plan.md`
```markdown
[content]
```

### File: `ralph/DONE.txt`
```text
DONE
```
"""
        user_prompt = f"""### SPECIFICATION (ralph/PROMPT.md):
{spec_content}

### CURRENT FIX PLAN (ralph/fix_plan.md):
{fix_plan}

### CURRENT CODEBASE STATE:
{codebase_state}
"""
        # 4. Call Groq
        response = call_groq_api(system_prompt + "\n\n" + user_prompt)
        
        # Log Llama output
        with log_file.open("a", encoding="utf-8") as f:
            f.write(f"\n\n=== Iteration {iteration} Response ===\n{response}\n")
            
        # 5. Parse and apply code changes
        parse_and_apply_code_blocks(response, work_dir)
        
        # 6. Run validations
        tests_passed, test_output = run_tests(work_dir)
        print(f"  → Tests: {'PASSED' if tests_passed else 'FAILED'}")
        
        # Log pytest result
        with log_file.open("a", encoding="utf-8") as f:
            f.write(f"\n=== Pytest Output ===\n{test_output}\n")
            
        # 7. Git Commit
        subprocess.run(["git", "add", "-A"], cwd=str(work_dir), capture_output=True)
        commit_msg = f"ralph: iteration {iteration}"
        subprocess.run(["git", "commit", "-m", commit_msg], cwd=str(work_dir), capture_output=True,
                       env={**os.environ, "GIT_AUTHOR_NAME": "ralph", "GIT_COMMITTER_NAME": "ralph",
                            "GIT_AUTHOR_EMAIL": "ralph@agent", "GIT_COMMITTER_EMAIL": "ralph@agent"})
        print(f"  → Committed iteration {iteration} changes to git")

    # Check DONE one final time
    if done_file.exists():
        print(f"✓ DONE.txt sentinel detected at end. Success.")
        return True
        
    print(f"✗ SAFETY CAP REACHED: Loop hit max iterations ({args.max_iter}) without finding DONE.txt sentinel.")
    return False


# ─── Runner Execution Entry ──────────────────────────────────────────────────

def main():
    if args.worktree:
        # Run inside a fresh git worktree
        worktree_path, branch_name = setup_worktree()
        success = run_loop(worktree_path)
        
        print("\n" + "="*70)
        print("  WORKTREE EXECUTION COMPLETE")
        print("="*70)
        print(f"  Branch Name:   {branch_name}")
        print(f"  Worktree Path: {worktree_path}")
        print(f"  Status:        {'SUCCESS' if success else 'FAILED'}")
        print("-"*70)
        print("  Git Review commands:")
        print(f"    git diff main..{branch_name}         # Compare changes")
        print(f"    git checkout {branch_name}           # Inspect codebase")
        
        if success and args.cleanup:
            print(f"\n  Cleaning up worktree at: {worktree_path}")
            subprocess.run(["git", "worktree", "remove", str(worktree_path)], cwd=str(REPO_ROOT), capture_output=True)
            print("  ✓ Worktree folder removed (branch preserved in git)")
    else:
        # Run in-place
        run_loop(REPO_ROOT)


if __name__ == "__main__":
    main()
