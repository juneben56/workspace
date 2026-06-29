#!/usr/bin/env python3
"""
Merge PFMEA intermediate JSON files into the 29-column generator input.

Expected files in --dir:
  process_steps.json
  work_elements.json
  functions.json
  failure_modes.json
  failure_analysis.json
  risk_actions.json

The merge key is fm_id / PSxx-WExx-FMxx.
"""

import argparse
import json
import sys
from pathlib import Path


FILES = {
    "steps": "process_steps.json",
    "work_elements": "work_elements.json",
    "functions": "functions.json",
    "failure_modes": "failure_modes.json",
    "failure_analysis": "failure_analysis.json",
    "risk_actions": "risk_actions.json",
}

REQUIRED_FIELDS = {
    "steps": ("id",),
    "work_elements": ("id", "parent_id", "step_id"),
    "functions": ("id", "parent_id", "step_id", "work_element_id"),
    "failure_modes": ("id", "parent_id", "step_id", "work_element_id"),
    "failure_analysis": ("id", "parent_id", "step_id", "work_element_id", "fm_id"),
    "risk_actions": ("id", "parent_id", "step_id", "work_element_id", "fm_id"),
}


def load_list(path, required=True):
    if not path.exists():
        if required:
            raise FileNotFoundError(f"Missing {path}")
        return []
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError(f"{path} must contain a JSON array")
    return data


def check_required(rows, label, errors):
    required = REQUIRED_FIELDS[label]
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            errors.append(f"{label}[{i}] is not an object")
            continue
        missing = [key for key in required if row.get(key) in (None, "")]
        if missing:
            item_id = row.get("id") or row.get("fm_id") or row.get("parent_id") or "<unknown>"
            errors.append(f"{label}[{i}] {item_id} missing required field(s): {', '.join(missing)}")


def index_by(rows, key, label, errors):
    out = {}
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            errors.append(f"{label}[{i}] is not an object")
            continue
        value = row.get(key)
        if not value:
            errors.append(f"{label}[{i}] missing {key}")
            continue
        if value in out:
            errors.append(f"{label} duplicate {key}: {value}")
            continue
        out[value] = row
    return out


def require_equal(label, row, pairs, errors):
    item = row.get("id") or row.get("fm_id") or row.get("parent_id") or label
    for left, right in pairs:
        lv = row.get(left)
        rv = row.get(right)
        if lv and rv and lv != rv:
            errors.append(f"{label} {item}: {left}={lv} does not match {right}={rv}")


def first_text(row, *keys):
    for key in keys:
        value = row.get(key)
        if value not in (None, ""):
            return value
    return ""


def main():
    parser = argparse.ArgumentParser(description="Merge PFMEA intermediate JSON files")
    parser.add_argument("--dir", default=".", help="Directory containing intermediate JSON files")
    parser.add_argument("-o", "--output", required=True, help="Output data.json path")
    parser.add_argument("--strict", action="store_true", help="Fail when a risk/action row is missing")
    args = parser.parse_args()

    base = Path(args.dir)
    errors = []

    data = {name: load_list(base / filename) for name, filename in FILES.items()}
    for label, rows in data.items():
        check_required(rows, label, errors)

    steps = index_by(data["steps"], "id", "process_steps", errors)
    work_elements = index_by(data["work_elements"], "id", "work_elements", errors)
    functions = index_by(data["functions"], "work_element_id", "functions", errors)
    failure_modes = index_by(data["failure_modes"], "id", "failure_modes", errors)
    risk_actions = index_by(data["risk_actions"], "fm_id", "risk_actions", errors)

    for we in data["work_elements"]:
        if isinstance(we, dict):
            require_equal("work_elements", we, (("parent_id", "step_id"),), errors)
    for fn in data["functions"]:
        if isinstance(fn, dict):
            require_equal("functions", fn, (("parent_id", "work_element_id"),), errors)
    for fm_row in data["failure_modes"]:
        if isinstance(fm_row, dict):
            require_equal("failure_modes", fm_row, (("parent_id", "work_element_id"),), errors)
    for fa_row in data["failure_analysis"]:
        if isinstance(fa_row, dict):
            require_equal("failure_analysis", fa_row, (("parent_id", "fm_id"),), errors)
    for ra_row in data["risk_actions"]:
        if isinstance(ra_row, dict):
            require_equal("risk_actions", ra_row, (("parent_id", "fm_id"),), errors)

    output_rows = []
    for i, fa in enumerate(data["failure_analysis"]):
        fm_id = fa.get("fm_id")
        if not fm_id:
            errors.append(f"failure_analysis[{i}] missing fm_id")
            continue

        fm = failure_modes.get(fm_id)
        if not fm:
            errors.append(f"failure_analysis[{i}] references missing failure mode {fm_id}")
            continue

        if fa.get("work_element_id") != fm.get("work_element_id"):
            errors.append(f"{fm_id}: failure_analysis.work_element_id={fa.get('work_element_id')} does not match failure_modes.work_element_id={fm.get('work_element_id')}")
            continue
        if fa.get("step_id") != fm.get("step_id"):
            errors.append(f"{fm_id}: failure_analysis.step_id={fa.get('step_id')} does not match failure_modes.step_id={fm.get('step_id')}")
            continue

        we_id = fm.get("work_element_id")
        we = work_elements.get(we_id)
        if not we:
            errors.append(f"{fm_id} references missing work element {we_id}")
            continue

        step_id = we.get("step_id")
        if fm.get("step_id") != step_id:
            errors.append(f"{fm_id}: failure_modes.step_id={fm.get('step_id')} does not match work_elements.step_id={step_id}")
            continue
        step = steps.get(step_id)
        if not step:
            errors.append(f"{fm_id} references missing process step {step_id}")
            continue

        fn = functions.get(we_id, {})
        ra = risk_actions.get(fm_id, {})
        if args.strict and not ra:
            errors.append(f"{fm_id} missing risk/action row")
            continue
        if ra:
            if ra.get("work_element_id") != we_id:
                errors.append(f"{fm_id}: risk_actions.work_element_id={ra.get('work_element_id')} does not match {we_id}")
                continue
            if ra.get("step_id") != step_id:
                errors.append(f"{fm_id}: risk_actions.step_id={ra.get('step_id')} does not match {step_id}")
                continue

        rem_parts = [first_text(fa, "rem", "remark"), first_text(ra, "rem", "remark")]
        trace = f"trace: step_id={step_id}; work_element_id={we_id}; fm_id={fm_id}"
        rem = " | ".join([part for part in rem_parts if part] + [trace])

        output_rows.append({
            "id": fa.get("id"),
            "parent_id": fa.get("parent_id"),
            "step_id": step_id,
            "work_element_id": we_id,
            "fm_id": fm_id,
            "fa_id": fa.get("id", ""),
            "ra_id": ra.get("id", ""),
            "pi": first_text(step, "pi", "process_item"),
            "f_pi": first_text(step, "f_pi", "process_item_function", "f_process_item"),
            "step": first_text(step, "step", "name", "process_step", "atomic_action"),
            "pwe": first_text(we, "pwe", "name", "work_element", "process_work_element"),
            "f_ps": first_text(step, "f_ps", "function", "process_step_function"),
            "f_pwe": first_text(fn, "f_pwe", "function", "work_element_function"),
            "fe": first_text(fa, "fe", "failure_effect"),
            "s": fa.get("s", ""),
            "fm": first_text(fa, "fm") or first_text(fm, "fm", "failure_mode"),
            "fc": first_text(fa, "fc", "failure_cause"),
            "pc": first_text(ra, "pc", "prevention_control"),
            "o": ra.get("o", ""),
            "dc": first_text(ra, "dc", "detection_control"),
            "d": ra.get("d", ""),
            "ap": first_text(ra, "ap"),
            "sc": first_text(ra, "sc", "special_characteristics"),
            "pa": first_text(ra, "pa", "preventive_action"),
            "da": first_text(ra, "da", "detection_action"),
            "resp": first_text(ra, "resp", "responsible"),
            "due": first_text(ra, "due", "target_date"),
            "status": first_text(ra, "status") or "待评审",
            "action_taken": first_text(ra, "action_taken"),
            "completion_date": first_text(ra, "completion_date"),
            "rev_s": ra.get("rev_s", fa.get("s", "")),
            "rev_o": ra.get("rev_o", ra.get("o", "")),
            "rev_d": ra.get("rev_d", ra.get("d", "")),
            "rev_ap": first_text(ra, "rev_ap") or first_text(ra, "ap"),
            "rev_sc": first_text(ra, "rev_sc"),
            "rem": rem,
        })

    if errors:
        for error in errors:
            print(f"[ERROR] {error}", file=sys.stderr)
        return 1

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(output_rows, f, ensure_ascii=False, indent=2)

    print(f"[PASS] merged {len(output_rows)} rows -> {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
