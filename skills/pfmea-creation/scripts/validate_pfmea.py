#!/usr/bin/env python3
"""
PFMEA JSON 数据校验脚本。

用法:
  python validate_pfmea.py data.json

校验项:
  1. JSON 格式合法
  2. 必填字段完整性（step, pwe, f_pwe, fe, s, fm, fc, pc, o, dc, d, ap）
  3. 数值字段类型正确（s/o/d/rev_s/rev_o/rev_d 为 1-10 整数）
  4. AP 字段合法值（H/M/L 或空）
  5. A/D、B/E 行级一致性（pi→f_pi、step→f_ps）
  6. 行级 step 与 --expected-steps 的一致性
"""

import argparse, json, sys

REQUIRED_FIELDS = [
    "step", "pwe", "f_pwe", "fe", "s", "fm", "fc",
    "pc", "o", "dc", "d", "ap"
]
TRACE_REQUIRED_FIELDS = ["step_id", "work_element_id", "fm_id", "fa_id", "ra_id"]
NUMERIC_FIELDS = ["s", "o", "d", "rev_s", "rev_o", "rev_d"]
VALID_AP = {"H", "M", "L", ""}


def validate(filepath, expected_steps=None):
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    if not isinstance(data, list):
        print("[FAIL] JSON 顶层必须是数组")
        return 1
    if not data:
        print("[WARN] JSON 数组为空")
        return 0

    first = data[0]
    if isinstance(first, list):
        print("[INFO] 检测到数组型 JSON（旧格式），跳过字段名校验")
        return validate_array(data)
    elif not isinstance(first, dict):
        print(f"[FAIL] 不支持的格式: {type(first)}")
        return 1

    print(f"[INFO] 对象型 JSON，共 {len(data)} 行")
    errors = 0
    seen_steps = set()
    pi_to_fpi = {}
    step_to_fps = {}

    for i, row in enumerate(data):
        prefix = f"Row {i}"

        # 必填字段
        missing = [k for k in REQUIRED_FIELDS if k not in row or row[k] == ""]
        if missing:
            print(f"[FAIL] {prefix}: 缺字段 {missing}")
            errors += 1

        missing_trace = [k for k in TRACE_REQUIRED_FIELDS if k not in row or row[k] == ""]
        if missing_trace:
            print(f"[FAIL] {prefix}: 缺追溯ID字段 {missing_trace}")
            errors += 1

        fm_id = row.get("fm_id", "")
        if fm_id:
            if row.get("work_element_id") and not str(fm_id).startswith(str(row["work_element_id"]) + "-FM"):
                print(f"[FAIL] {prefix}: fm_id={fm_id} 与 work_element_id={row.get('work_element_id')} 不一致")
                errors += 1
            if row.get("step_id") and not str(fm_id).startswith(str(row["step_id"]) + "-WE"):
                print(f"[FAIL] {prefix}: fm_id={fm_id} 与 step_id={row.get('step_id')} 不一致")
                errors += 1

        # 数值类型与范围
        for k in NUMERIC_FIELDS:
            if k in row and row[k] not in (None, ""):
                try:
                    value = int(row[k])
                except (ValueError, TypeError):
                    print(f"[FAIL] {prefix}: {k}={row[k]} 不是整数")
                    errors += 1
                    continue
                if not 1 <= value <= 10:
                    print(f"[FAIL] {prefix}: {k}={row[k]} 不在 1-10 范围")
                    errors += 1

        # AP 合法值
        for k in ("ap", "rev_ap"):
            if k in row and row[k] not in VALID_AP:
                print(f"[FAIL] {prefix}: {k}={row[k]} 不在 H/M/L")
                errors += 1

        # 收集 step
        if "step" in row:
            seen_steps.add(row["step"])

        # A/D 与 B/E 一致性：同一 pi/step 应对应同一功能描述，不同 step 不应被全局 f_ps 刷成同一值
        pi = row.get("pi", "")
        f_pi = row.get("f_pi", "")
        if pi and f_pi:
            pi_to_fpi.setdefault(pi, set()).add(f_pi)

        step = row.get("step", "")
        f_ps = row.get("f_ps", "")
        if step and f_ps:
            step_to_fps.setdefault(step, set()).add(f_ps)

    for pi, values in pi_to_fpi.items():
        if len(values) > 1:
            print(f"[FAIL] pi={pi} 对应多个 f_pi，D列与A列关系不一致")
            errors += 1

    for step, values in step_to_fps.items():
        if len(values) > 1:
            print(f"[FAIL] step={step} 对应多个 f_ps，E列与B列关系不一致")
            errors += 1

    if len(step_to_fps) > 1:
        all_fps = {next(iter(values)) for values in step_to_fps.values() if values}
        if len(all_fps) == 1:
            print("[FAIL] 存在多个不同 step，但所有 f_ps 完全相同；疑似用全局 --f-ps 错误填充 E 列")
            errors += 1

    # Step 一致性
    if expected_steps:
        missing_steps = set(expected_steps) - seen_steps
        if missing_steps:
            print(f"[WARN] 期望的 step 未出现: {missing_steps}")

    if errors:
        print(f"\n[FAIL] {errors} 个错误")
        return 1
    else:
        print(f"[PASS] 全部 {len(data)} 行校验通过")
        return 0


def validate_array(data):
    """校验数组型（旧格式），仅检查长度"""
    errors = 0
    for i, row in enumerate(data):
        if len(row) < 28:
            print(f"[FAIL] Row {i}: 只有 {len(row)} 个元素，预期 ≥28")
            errors += 1
    if errors:
        print(f"\n[FAIL] {errors} 个错误")
        return 1
    else:
        print(f"[PASS] 全部 {len(data)} 行长度校验通过（数组型）")
        return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PFMEA JSON 校验")
    parser.add_argument("filepath", help="JSON 文件路径")
    parser.add_argument("--expected-steps", nargs="*", help="期望的 step 列表（可选）")
    args = parser.parse_args()
    sys.exit(validate(args.filepath, args.expected_steps))
