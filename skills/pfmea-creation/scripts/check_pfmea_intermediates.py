#!/usr/bin/env python3
"""
Check PFMEA intermediate files against pfmea_progress.json before export.

This catches the common failure mode where a batch was confirmed in chat
but never saved into its intermediate JSON file.
"""

import argparse
import json
import re
import sys
from pathlib import Path


STAGE_FILES = {
    "process_steps": "process_steps.json",
    "work_elements": "work_elements.json",
    "functions": "functions.json",
    "failure_modes": "failure_modes.json",
    "failure_analysis": "failure_analysis.json",
    "risk_actions": "risk_actions.json",
}

REQUIRED_FIELDS = {
    "process_steps": ("id",),
    "work_elements": ("id", "parent_id", "step_id"),
    "functions": ("id", "parent_id", "step_id", "work_element_id"),
    "failure_modes": ("id", "parent_id", "step_id", "work_element_id"),
    "failure_analysis": ("id", "parent_id", "step_id", "work_element_id", "fm_id"),
    "risk_actions": ("id", "parent_id", "step_id", "work_element_id", "fm_id"),
}


def load_json(path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def ps_ids_from_range(value):
    if not value:
        return None
    text = str(value).upper().replace("～", "-").replace("~", "-")
    match = re.search(r"PS\s*0*(\d+)\s*-\s*(?:PS)?\s*0*(\d+)", text)
    if match:
        start, end = int(match.group(1)), int(match.group(2))
        return {f"PS{i:02d}" for i in range(start, end + 1)}
    ids = {f"PS{int(num):02d}" for num in re.findall(r"PS\s*0*(\d+)", text)}
    return ids or None


def row_ps_id(row):
    for key in ("step_id", "id", "parent_id", "work_element_id", "fm_id"):
        value = row.get(key)
        if not value:
            continue
        match = re.search(r"PS\s*0*(\d+)", str(value).upper())
        if match:
            return f"PS{int(match.group(1)):02d}"
    return None


def matching_rows(rows, ps_ids):
    if not ps_ids:
        return rows
    return [row for row in rows if row_ps_id(row) in ps_ids]


def index_by(rows, key):
    out = {}
    duplicates = set()
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            continue
        value = row.get(key)
        if not value:
            continue
        if value in out:
            duplicates.add(value)
        out[value] = (i, row)
    return out, duplicates


def check_required(stage, rows, errors, filename):
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            errors.append(f"{filename}[{i}]: row is not an object")
            continue
        missing = [key for key in REQUIRED_FIELDS.get(stage, ()) if row.get(key) in (None, "")]
        if missing:
            item_id = row.get("id") or row.get("fm_id") or row.get("parent_id") or "<unknown>"
            errors.append(f"{filename}[{i}] {item_id}: missing {', '.join(missing)}")


def check_equal(filename, row, row_index, pairs, errors):
    item_id = row.get("id") or row.get("fm_id") or row.get("parent_id") or "<unknown>"
    for left, right in pairs:
        lv = row.get(left)
        rv = row.get(right)
        if lv and rv and lv != rv:
            errors.append(f"{filename}[{row_index}] {item_id}: {left}={lv} does not match {right}={rv}")


def check_links(all_data, errors):
    steps, dup_steps = index_by(all_data.get("process_steps", []), "id")
    work_elements, dup_we = index_by(all_data.get("work_elements", []), "id")
    failure_modes, dup_fm = index_by(all_data.get("failure_modes", []), "id")
    _, dup_fn_we = index_by(all_data.get("functions", []), "work_element_id")
    _, dup_ra_fm = index_by(all_data.get("risk_actions", []), "fm_id")

    for label, duplicates in (
        ("process_steps.id", dup_steps),
        ("work_elements.id", dup_we),
        ("failure_modes.id", dup_fm),
        ("functions.work_element_id", dup_fn_we),
        ("risk_actions.fm_id", dup_ra_fm),
    ):
        for value in sorted(duplicates):
            errors.append(f"duplicate {label}: {value}")

    for i, row in enumerate(all_data.get("work_elements", [])):
        if not isinstance(row, dict):
            continue
        check_equal("work_elements.json", row, i, (("parent_id", "step_id"),), errors)
        if row.get("step_id") and row["step_id"] not in steps:
            errors.append(f"work_elements.json[{i}] {row.get('id')}: missing parent process step {row['step_id']}")

    for i, row in enumerate(all_data.get("functions", [])):
        if not isinstance(row, dict):
            continue
        check_equal("functions.json", row, i, (("parent_id", "work_element_id"),), errors)
        we = work_elements.get(row.get("work_element_id"), (None, None))[1]
        if not we:
            errors.append(f"functions.json[{i}] {row.get('id')}: missing parent work element {row.get('work_element_id')}")
        elif row.get("step_id") != we.get("step_id"):
            errors.append(f"functions.json[{i}] {row.get('id')}: step_id={row.get('step_id')} does not match parent {we.get('step_id')}")

    for i, row in enumerate(all_data.get("failure_modes", [])):
        if not isinstance(row, dict):
            continue
        check_equal("failure_modes.json", row, i, (("parent_id", "work_element_id"),), errors)
        we = work_elements.get(row.get("work_element_id"), (None, None))[1]
        if not we:
            errors.append(f"failure_modes.json[{i}] {row.get('id')}: missing parent work element {row.get('work_element_id')}")
        elif row.get("step_id") != we.get("step_id"):
            errors.append(f"failure_modes.json[{i}] {row.get('id')}: step_id={row.get('step_id')} does not match parent {we.get('step_id')}")

    for stage, filename in (("failure_analysis", "failure_analysis.json"), ("risk_actions", "risk_actions.json")):
        for i, row in enumerate(all_data.get(stage, [])):
            if not isinstance(row, dict):
                continue
            check_equal(filename, row, i, (("parent_id", "fm_id"),), errors)
            fm = failure_modes.get(row.get("fm_id"), (None, None))[1]
            if not fm:
                errors.append(f"{filename}[{i}] {row.get('id')}: missing parent failure mode {row.get('fm_id')}")
                continue
            if row.get("work_element_id") != fm.get("work_element_id"):
                errors.append(f"{filename}[{i}] {row.get('id')}: work_element_id={row.get('work_element_id')} does not match parent {fm.get('work_element_id')}")
            if row.get("step_id") != fm.get("step_id"):
                errors.append(f"{filename}[{i}] {row.get('id')}: step_id={row.get('step_id')} does not match parent {fm.get('step_id')}")


def main():
    parser = argparse.ArgumentParser(description="Check PFMEA intermediate save completeness")
    parser.add_argument("--dir", default=".", help="Directory containing intermediate JSON files")
    parser.add_argument("--progress", default="pfmea_progress.json", help="Progress JSON filename")
    args = parser.parse_args()

    base = Path(args.dir)
    progress_path = base / args.progress
    errors = []

    if not progress_path.exists():
        print(f"[FAIL] Missing {progress_path}. 已确认批次必须记录到 pfmea_progress.json 后才能导出。")
        return 1

    progress = load_json(progress_path)
    batches = progress.get("batches", [])
    if not isinstance(batches, list) or not batches:
        print(f"[FAIL] {progress_path} missing non-empty batches[]")
        return 1

    all_data = {}
    for stage, filename in STAGE_FILES.items():
        path = base / filename
        if not path.exists():
            continue
        data = load_json(path)
        if not isinstance(data, list):
            errors.append(f"{filename} must contain a JSON array")
            continue
        all_data[stage] = data
        check_required(stage, data, errors, filename)

    check_links(all_data, errors)

    for i, batch in enumerate(batches):
        stage = batch.get("stage", "")
        filename = batch.get("file") or STAGE_FILES.get(stage)
        label = batch.get("range") or batch.get("label") or f"batch[{i}]"
        expected = batch.get("expected_count")
        recorded_saved = batch.get("saved_count")
        status = batch.get("status", "")

        if not filename:
            errors.append(f"{label}: missing file for stage={stage}")
            continue

        path = base / filename
        if not path.exists():
            errors.append(f"{label}: missing intermediate file {filename}")
            continue

        data = load_json(path)
        if not isinstance(data, list):
            errors.append(f"{label}: {filename} must contain a JSON array")
            continue

        rows = matching_rows(data, ps_ids_from_range(label))
        actual = len(rows)

        if status and status != "saved_confirmed":
            errors.append(f"{label}: status={status}, expected saved_confirmed")
        if expected is not None and actual != int(expected):
            errors.append(f"{label}: expected_count={expected}, actual_saved={actual} in {filename}")
        if recorded_saved is not None and actual != int(recorded_saved):
            errors.append(f"{label}: saved_count={recorded_saved}, actual_saved={actual} in {filename}")
        if expected is None and recorded_saved is None and actual == 0:
            errors.append(f"{label}: actual_saved=0 in {filename}")

        print(f"[INFO] {label}: {filename} actual_saved={actual} expected={expected} status={status or 'N/A'}")

    if errors:
        for error in errors:
            print(f"[ERROR] {error}", file=sys.stderr)
        print(f"[FAIL] {len(errors)} intermediate save issue(s)")
        return 1

    print(f"[PASS] all {len(batches)} progress batch(es) are saved")
    return 0


if __name__ == "__main__":
    sys.exit(main())
