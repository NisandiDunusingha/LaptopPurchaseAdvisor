"""Adapter to Developer 1's existing advise_json/3; no inference rules here."""
import json
from pathlib import Path
import re
import shutil
import subprocess

USAGE = {"Studying": "entry_level", "Office Work": "office",
         "Programming": "programming", "Graphic Design": "design", "Gaming": "gaming"}
PORTABILITY = {"Yes": "yes", "No": "no"}
BASE = Path(__file__).resolve().parent


class PrologError(RuntimeError):
    pass


def parse_preferences(usage, budget, portability):
    if usage not in USAGE:
        raise ValueError("Choose your primary usage.")
    if not isinstance(budget, str) or not re.fullmatch(r"[0-9]+", budget.strip()):
        raise ValueError("Enter a positive whole-number budget, e.g. 200000.")
    try:
        amount = int(budget.strip())
    except ValueError:
        raise ValueError("Enter a valid whole-number budget.") from None
    if amount <= 0:
        raise ValueError("Budget must be greater than zero.")
    if portability not in PORTABILITY:
        raise ValueError("Choose Yes or No for portability.")
    return USAGE[usage], amount, PORTABILITY[portability]


def query_prolog(usage, budget, portability):
    atom, amount, portable = parse_preferences(usage, budget, portability)
    executable = shutil.which("swipl")
    if not executable:
        raise PrologError("SWI-Prolog was not found. Restart VS Code and check swipl --version.")
    if not (BASE / "advisor.pl").is_file() or not (BASE / "specification.pl").is_file():
        raise PrologError("advisor.pl or specification.pl is missing from the project.")
    # The only interpolated values are validated allow-listed atoms and a positive integer.
    goal = f"advise_json({atom},{amount},{portable})"
    try:
        proc = subprocess.run(
            [executable, "-q", "-s", str(BASE / "advisor.pl"), "-g", goal, "-t", "halt"],
            cwd=BASE, capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=12, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise PrologError("The recommendation engine timed out. Please try again.") from exc
    except OSError as exc:
        raise PrologError("Could not start SWI-Prolog. Check the terminal for details.") from exc
    if proc.returncode != 0:
        raise PrologError(f"Prolog query failed. {proc.stderr.strip() or proc.stdout.strip()}")
    try:
        response = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise PrologError("Prolog did not return valid JSON. Check advise_json/3.") from exc
    if not isinstance(response, dict) or response.get("status") not in {"ok", "warning", "invalid_input"}:
        raise PrologError("Unexpected response from advise_json/3.")
    if response["status"] == "ok":
        if any(key not in response for key in ("class", "cpu", "ram", "storage", "gpu", "rule")):
            raise PrologError("The successful Prolog response is missing required result fields.")
    if response["status"] == "warning" and any(key not in response for key in ("reason", "rule")):
        raise PrologError("The Prolog warning is missing its reason or rule.")
    return response
