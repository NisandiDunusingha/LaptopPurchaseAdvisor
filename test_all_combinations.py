"""Live SWI-Prolog regression tests for Laptop Purchase Advisor.

Run from your project with: python test_all_combinations.py
Expected values are based on the agreed R1-R17 rules, not on engine output.
"""
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys

BASE = Path(__file__).resolve().parent
BUDGETS = [("Low", 100000), ("Medium", 200000), ("High", 350000)]
# In each row: low/no, low/yes, medium/no, medium/yes, high/no, high/yes.
EXPECTED = {
    "entry_level": [("basic", "r1"), ("basic", "r1"), ("balanced", "r2"),
                    ("portable", "r3"), ("balanced", "r4"), ("portable", "r5")],
    "office": [("basic", "r6"), ("basic", "r6"), ("balanced", "r7"),
               ("portable", "r8"), ("business", "r9"), ("portable", "r10")],
    "programming": [("budget_too_low", "r11"), ("budget_too_low", "r11"),
                    ("balanced", "r12"), ("portable", "r13"),
                    ("balanced", "r12"), ("portable", "r13")],
    "design": [("budget_too_low", "r14"), ("budget_too_low", "r14"),
               ("creator", "r15"), ("creator", "r15"), ("creator", "r15"), ("creator", "r15")],
    "gaming": [("budget_too_low", "r16"), ("budget_too_low", "r16"),
               ("gaming", "r17"), ("gaming", "r17"), ("gaming", "r17"), ("gaming", "r17")],
}
SPECS = {
    "basic": ("Entry-level CPU", "8 GB", "256 GB SSD", "Integrated graphics"),
    "balanced": ("Mid-range CPU", "16 GB", "512 GB SSD", "Integrated graphics for general use"),
    "portable": ("Energy-efficient CPU", "8-16 GB", "256-512 GB SSD", "Integrated graphics for general use"),
    "business": ("Mid-range or higher CPU", "16 GB", "512 GB SSD", "Integrated graphics for office use"),
    "creator": ("Performance-oriented CPU", "16-32 GB", "512 GB SSD or more", "Dedicated GPU for demanding creative workloads"),
    "gaming": ("Gaming-oriented performance CPU", "16 GB or more", "512 GB SSD or more", "Dedicated gaming GPU"),
}
USAGE_NAMES = {"entry_level": "Studying", "office": "Office", "programming": "Programming",
               "design": "Design", "gaming": "Gaming"}
FIELDS = ["Test ID", "Usage", "Budget amount", "Budget category", "Portability",
          "Expected status", "Expected result", "Expected rule", "Actual status",
          "Actual result", "Actual rule", "Hardware match", "Outcome", "Details"]


def cases():
    result = []
    for usage, expectations in EXPECTED.items():
        index = 0
        for band, amount in BUDGETS:
            for portable in ("no", "yes"):
                category, rule = expectations[index]
                index += 1
                result.append((f"TC{len(result)+1:02d}", usage, amount, band, portable, category, rule))
    return result


def additional_cases():
    return [
        ("BC01", "entry_level", 1, "Low", "no", "basic", "r1"),
        ("BC02", "entry_level", 149999, "Low", "no", "basic", "r1"),
        ("BC03", "entry_level", 150000, "Medium", "no", "balanced", "r2"),
        ("BC04", "entry_level", 299999, "Medium", "no", "balanced", "r2"),
        ("BC05", "office", 300000, "High", "no", "business", "r9"),
        ("IC01", "entry_level", 0, "Invalid", "no", "invalid_input", ""),
        ("IC02", "entry_level", -1, "Invalid", "no", "invalid_input", ""),
        ("IC03", "entry_level", 150000.5, "Invalid", "no", "invalid_input", ""),
        ("IC04", "unknown", 200000, "Medium", "no", "invalid_input", ""),
        ("IC05", "office", 200000, "Medium", "maybe", "invalid_input", ""),
    ]


def get_response(executable, usage, amount, portable):
    # All query inputs are fixed test literals defined above.
    goal = f"advise_json({usage},{amount},{portable})"
    process = subprocess.run(
        [executable, "-q", "-s", str(BASE / "advisor.pl"), "-g", goal, "-t", "halt"],
        cwd=BASE, capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=15, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if process.returncode != 0:
        raise RuntimeError(process.stderr.strip() or process.stdout.strip() or "Prolog command failed")
    data = json.loads(process.stdout)
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")
    return data


def evaluate(case, executable):
    tid, usage, amount, band, portable, expected, expected_rule = case
    expected_status = {"budget_too_low": "warning", "invalid_input": "invalid_input"}.get(expected, "ok")
    row = dict(zip(FIELDS[:8], (tid, USAGE_NAMES.get(usage, usage), amount, band, portable,
                                expected_status, expected, expected_rule)))
    try:
        response = get_response(executable, usage, amount, portable)
        status = response.get("status", "")
        actual = response.get("class", "") if status == "ok" else (
            response.get("reason", "") if status == "warning" else status)
        rule = response.get("rule", "")
        hardware_ok = (tuple(response.get(key) for key in ("cpu", "ram", "storage", "gpu"))
                       == SPECS[expected]) if expected_status == "ok" else None
        passed = status == expected_status and actual == expected and rule == expected_rule and hardware_ok is not False
        row.update({"Actual status": status, "Actual result": actual, "Actual rule": rule,
                    "Hardware match": "Yes" if hardware_ok is True else "No" if hardware_ok is False else "N/A",
                    "Outcome": "PASS" if passed else "FAIL",
                    "Details": "" if passed else json.dumps(response, ensure_ascii=False)})
    except (OSError, subprocess.TimeoutExpired, ValueError, RuntimeError) as exc:
        row.update({"Actual status": "error", "Actual result": "", "Actual rule": "",
                    "Hardware match": "N/A", "Outcome": "ERROR", "Details": str(exc)})
    return row


def run_group(executable, group, filename):
    rows = []
    for case in group:
        row = evaluate(case, executable)
        rows.append(row)
        print(f"{row['Test ID']}  {row['Outcome']:5}  {row['Usage']:12} "
              f"{row['Budget amount']:>10}  {row['Portability']:5}  {row['Actual result']}")
    output = BASE / "documentation" / filename
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    passed = sum(row["Outcome"] == "PASS" for row in rows)
    failed = sum(row["Outcome"] == "FAIL" for row in rows)
    errors = sum(row["Outcome"] == "ERROR" for row in rows)
    print(f"Summary: {passed}/{len(rows)} passed; {failed} failed; {errors} errors")
    print(f"Table saved: {output}")
    return passed == len(rows)


def main():
    executable = shutil.which("swipl")
    if not executable:
        print("SWI-Prolog not found. Run swipl --version in the VS Code terminal.")
        return 2
    if not (BASE / "advisor.pl").is_file():
        print("advisor.pl is missing. Copy this script into the project root, next to advisor.pl.")
        return 2
    combinations_ok = run_group(executable, cases(), "30_combination_test_results.csv")
    extra_ok = run_group(executable, additional_cases(), "boundary_invalid_test_results.csv")
    return 0 if combinations_ok and extra_ok else 1


if __name__ == "__main__":
    sys.exit(main())
