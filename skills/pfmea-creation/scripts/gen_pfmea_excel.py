#!/usr/bin/env python3
"""
通用 PFMEA Excel 生成脚本 — 读 JSON → 输出 29 列 Excel。

用法:
  python gen_pfmea_excel.py -i data.json -o output.xlsx \\
      --pi "MSP PVD Array Glass Metal Sputter" \\
      --f-pi "在 Array Glass 表面通过 PVD 溅射沉积 Gate/S-D Metal 膜层" \\
      --f-ps "主溅射成膜: ..."

大文件建议使用快速模式，显著减少逐单元格样式带来的生成和打开耗时:
  python gen_pfmea_excel.py -i data.json -o output.xlsx --fast \\
      --pi "..." --f-pi "..." --f-ps "..."

JSON 格式（对象型，推荐）:
[
  {
    "step": "Step 6 Pre-Sputter",
    "pwe": "人-操作员 Recipe选择确认",
    "f_pwe": "Recipe选择确认、预溅射过程监控",
    "fe": "Pre-Sputter参数错误→...",  "s": 7,
    "fm": "操作员未执行Recipe选择确认...", "fc": "操作员疏忽/未按SOP执行",
    "pc": "SOP要求逐项确认后签名/扫码",   "o": 4,
    "dc": "无自动强制确认机制（候选）",   "d": 7,
    "ap": "M", "sc": "",
    "pa": "系统强制逐项确认后才能启动",
    "da": "系统逐项确认checklist电子化",
    "resp": "MFG/EE", "due": "TBD",
    "status": "待评审", "action_taken": "", "completion_date": "",
    "rev_s": 7, "rev_o": 2, "rev_d": 3, "rev_ap": "M", "rev_sc": "",
    "rem": "候选，需现场确认"
  }
]

也兼容旧版数组型 JSON（位置参数，28 元素/行）。
"""

import argparse, json, sys
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Border, Side, Alignment
from openpyxl.utils import get_column_letter

# ── 列定义 ──────────────────────────────────────────────
COLUMNS = [
    "过程项","过程步骤","过程工作要素/4M类型",
    "过程项功能","过程步骤功能和产品特性","过程工作要素功能和过程特性",
    "失效影响 FE","严重度 S","失效模式 FM","失效起因 FC",
    "当前预防控制 PC","发生度 O","当前探测控制 DC","探测度 D",
    "PFMEA AP","特性类别",
    "预防措施","探测措施","负责人","目标完成日期",
    "状态","采取措施及证据","完成日期",
    "优化后严重度 S","优化后发生度 O","优化后探测度 D",
    "优化后 PFMEA AP","优化后特性类别","备注"
]
N = len(COLUMNS)

# ── 样式 ────────────────────────────────────────────────
HDR_BG, BLUE_LIGHT, GREY_LIGHT, WHITE = "333333", "E6F0FA", "F5F5F5", "FFFFFF"
BORDER_COLOR = "D0D0D0"
thin = Border(left=Side('thin',BORDER_COLOR),right=Side('thin',BORDER_COLOR),
              top=Side('thin',BORDER_COLOR),bottom=Side('thin',BORDER_COLOR))
hdr_fill = PatternFill(start_color=HDR_BG,end_color=HDR_BG,fill_type="solid")
hdr_font = Font(color="FFFFFF",bold=True,size=10)
wrap_top = Alignment(wrap_text=True,vertical='top')
wrap_center = Alignment(horizontal='center',vertical='top',wrap_text=True)
merge_center = Alignment(vertical='center',wrap_text=True)
grey_f = PatternFill(start_color=GREY_LIGHT,end_color=GREY_LIGHT,fill_type="solid")
score_red_f = PatternFill(start_color="F4CCCC",end_color="F4CCCC",fill_type="solid")
score_orange_f = PatternFill(start_color="FCE5CD",end_color="FCE5CD",fill_type="solid")
score_yellow_f = PatternFill(start_color="FFF2CC",end_color="FFF2CC",fill_type="solid")
ap_h_f = PatternFill(start_color="F4CCCC",end_color="F4CCCC",fill_type="solid")
ap_m_f = PatternFill(start_color="FFF2CC",end_color="FFF2CC",fill_type="solid")
ap_l_f = PatternFill(start_color="D9EAD3",end_color="D9EAD3",fill_type="solid")

COL_WIDTHS = {
    1:18,2:18,3:24,4:28,5:38,6:38,7:42,8:6,9:38,10:32,
    11:32,12:6,13:32,14:6,15:6,16:8,17:36,18:36,19:10,
    20:10,21:8,22:22,23:10,24:6,25:6,26:6,27:6,28:8,29:28
}
CENTER_COLS = {8,12,14,24,25,26}       # S/O/D 评分列
AP_COLS = {15,27}                       # AP 列
MERGE_COLS = {1,2,3,4,5,6,7,9}          # A/B/C/D/E/F/G/I
TRACE_COLUMNS = [
    "excel_row", "id", "parent_id", "step_id", "work_element_id", "fm_id",
    "fa_id", "ra_id", "step", "pwe", "fm", "rem"
]


def load_json(path):
    """加载 JSON，自动识别对象型 / 数组型"""
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("JSON 顶层必须是数组")
    if not data:
        raise ValueError("JSON 数组为空")
    first = data[0]
    if isinstance(first, dict):
        return data, "object"
    elif isinstance(first, list):
        return data, "array"
    else:
        raise ValueError(f"不支持的 JSON 行格式: {type(first)}")


def row_from_object(r, pi, f_pi, f_ps):
    """对象型 JSON → 29 列 list"""
    return [
        r.get("pi", pi),
        r.get("step", ""),
        r.get("pwe", ""),
        r.get("f_pi", ""),
        r.get("f_ps", ""),
        r.get("f_pwe", ""),
        r.get("fe", ""),        r.get("s", ""),
        r.get("fm", ""),        r.get("fc", ""),
        r.get("pc", ""),        r.get("o", ""),
        r.get("dc", ""),        r.get("d", ""),
        r.get("ap", ""),        r.get("sc", ""),
        r.get("pa", ""),        r.get("da", ""),
        r.get("resp", ""),      r.get("due", ""),
        r.get("status", "待评审"),
        r.get("action_taken", ""),
        r.get("completion_date", ""),
        r.get("rev_s", r.get("s","")),
        r.get("rev_o", r.get("o","")),
        r.get("rev_d", r.get("d","")),
        r.get("rev_ap", r.get("ap","")),
        r.get("rev_sc", r.get("sc","")),
        r.get("rem", ""),
    ]


def row_from_array(r, pi, f_pi, f_ps):
    """数组型 JSON（28 元素）→ 补全为 29 列"""
    # 旧格式: [PS, PWE, F_PI, F_PS, F_PWE, FE, S, FM, FC, PC, O, DC, D, AP, SC,
    #           PA, DA, Resp, Due, Status, Action, CompDate,
    #           RevS, RevO, RevD, RevAP, RevSC, Rem]
    if len(r) < 28:
        raise ValueError(f"数组型行元素不足 28: 只有 {len(r)}")
    return [
        pi,                          # 1. PI
        r[0], r[1],                  # 2-3
        f_pi, r[3], r[4],            # 4-6  (F_PI from global, F_PS from row, F_PWE from row)
        r[5],  r[6],  r[7],  r[8],   # 7-10
        r[9],  r[10], r[11], r[12],  # 11-14
        r[13], r[14],                # 15-16
        r[15], r[16], r[17], r[18],  # 17-20
        r[19], r[20], r[21],         # 21-23
        r[22], r[23], r[24],         # 24-26
        r[25], r[26], r[27],         # 27-29
    ]


def as_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def apply_score_style(cell, value):
    """S/O/D 自动标色"""
    score = as_int(value)
    if score is None:
        return
    if score >= 9:
        cell.fill = score_red_f
        cell.font = Font(bold=True, color="990000")
    elif score >= 7:
        cell.fill = score_orange_f
        cell.font = Font(bold=True, color="B45F06")
    elif score >= 5:
        cell.fill = score_yellow_f


def apply_ap_style(cell, value):
    """AP 自动标色"""
    if value == "H":
        cell.fill = ap_h_f
        cell.font = Font(bold=True, color="990000")
    elif value == "M":
        cell.fill = ap_m_f
        cell.font = Font(bold=True, color="7F6000")
    elif value == "L":
        cell.fill = ap_l_f
        cell.font = Font(color="274E13")


def merge_repeated_cells(ws, cols, start_row, end_row):
    """合并指定列中连续相同的非空值。"""
    if end_row <= start_row:
        return
    for col in cols:
        run_start = start_row
        prev = ws.cell(row=start_row, column=col).value
        for row in range(start_row + 1, end_row + 2):
            current = ws.cell(row=row, column=col).value if row <= end_row else None
            if current != prev:
                if prev not in (None, "") and row - run_start > 1:
                    ws.merge_cells(start_row=run_start, start_column=col,
                                   end_row=row - 1, end_column=col)
                    ws.cell(row=run_start, column=col).alignment = merge_center
                run_start = row
                prev = current


def build_trace_sheet(wb, raw_data):
    """生成 Trace_Map sheet，保存层级 ID 与 Excel 行号追溯。"""
    if not raw_data or not isinstance(raw_data[0], dict):
        return

    ws = wb.create_sheet("Trace_Map")
    ws.sheet_view.showGridLines = False
    for ci, h in enumerate(TRACE_COLUMNS, 1):
        c = ws.cell(row=1, column=ci, value=h)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = wrap_center
        c.border = thin

    for idx, row in enumerate(raw_data, 2):
        item_id = row.get("id", "")
        values = {
            "excel_row": idx,
            "id": item_id,
            "parent_id": row.get("parent_id", ""),
            "step_id": row.get("step_id", ""),
            "work_element_id": row.get("work_element_id", ""),
            "fm_id": row.get("fm_id", ""),
            "fa_id": item_id if str(item_id).endswith("-FA01") else row.get("fa_id", ""),
            "ra_id": item_id if str(item_id).endswith("-RA01") else row.get("ra_id", ""),
            "step": row.get("step", ""),
            "pwe": row.get("pwe", ""),
            "fm": row.get("fm", ""),
            "rem": row.get("rem", ""),
        }
        for ci, h in enumerate(TRACE_COLUMNS, 1):
            c = ws.cell(row=idx, column=ci, value=values[h] if values[h] != "" else None)
            c.alignment = wrap_top
            c.border = thin

    widths = [10, 28, 28, 14, 24, 24, 28, 28, 28, 28, 42, 42]
    for ci, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(ci)].width = width
    ws.freeze_panes = 'A2'


def build_cover_sheet(ws, cover_info):
    """填充封面 sheet 内容"""
    ws.sheet_view.showGridLines = False

    # 标题
    title_cell = ws.cell(row=1, column=1, value="PFMEA 过程失效模式与影响分析")
    title_cell.font = Font(bold=True, size=16)
    title_cell.alignment = Alignment(horizontal='center', vertical='center')
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=4)
    ws.row_dimensions[1].height = 50

    # 封面字段
    fields = [
        ("项目名称", cover_info.get("project", "")),
        ("PFMEA编号", cover_info.get("pfmea_no", "")),
        ("过程项", cover_info.get("pi", "")),
        ("过程项功能", cover_info.get("f_pi", "")),
        ("分析范围", cover_info.get("scope", "")),
        ("产品/半成品对象", cover_info.get("product", "")),
        ("设备类型", cover_info.get("equipment", "")),
        ("编制部门", cover_info.get("dept", "")),
        ("编制人", cover_info.get("author", "")),
        ("编制日期", cover_info.get("date", "")),
        ("版本", cover_info.get("version", "V1.0")),
    ]

    label_font = Font(bold=True, size=11)
    label_fill = PatternFill(start_color="E6F0FA", end_color="E6F0FA", fill_type="solid")
    val_font = Font(size=11)

    for i, (label, value) in enumerate(fields, 3):
        lc = ws.cell(row=i, column=1, value=label)
        lc.font = label_font
        lc.fill = label_fill
        lc.border = thin
        lc.alignment = Alignment(vertical='center')

        vc = ws.cell(row=i, column=2, value=value)
        vc.font = val_font
        vc.border = thin
        vc.alignment = Alignment(vertical='center', wrap_text=True)
        ws.merge_cells(start_row=i, start_column=2, end_row=i, end_column=4)

        ws.row_dimensions[i].height = 28

    ws.column_dimensions['A'].width = 18
    ws.column_dimensions['B'].width = 30
    ws.column_dimensions['C'].width = 25
    ws.column_dimensions['D'].width = 25


def build_workbook(rows_data, title="PFMEA", cover_info=None, fast=False, raw_data=None):
    """构建带格式的 Excel Workbook，可选封面 sheet"""
    wb = Workbook()

    # 数据 sheet（先用默认位置，有封面时再调整顺序）
    ws = wb.active
    ws.title = title[:31]
    ws.sheet_view.showGridLines = False

    if cover_info:
        # 封面插入到位置 0（最前面）
        cover_ws = wb.create_sheet("封面", 0)
        build_cover_sheet(cover_ws, cover_info)

    # 表头
    for ci, h in enumerate(COLUMNS, 1):
        c = ws.cell(row=1, column=ci, value=h)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = wrap_center
        c.border = thin
    ws.row_dimensions[1].height = 40

    # 数据行
    for ri, row in enumerate(rows_data, 2):
        for ci, val in enumerate(row, 1):
            c = ws.cell(row=ri, column=ci, value=val if val != "" else None)
            if not fast:
                c.alignment = wrap_top
                c.border = thin
            if ci in CENTER_COLS and val != "":
                c.alignment = wrap_center
                apply_score_style(c, val)
            if ci in AP_COLS:
                c.alignment = wrap_center
                apply_ap_style(c, val)

        # 隔行灰色
        if not fast and ri % 2 == 0:
            for ci in range(1, N + 1):
                ws.cell(row=ri, column=ci).fill = grey_f

        if not fast:
            ws.row_dimensions[ri].height = 60

    # 列宽
    for ci, w in COL_WIDTHS.items():
        ws.column_dimensions[get_column_letter(ci)].width = w

    merge_repeated_cells(ws, MERGE_COLS, 2, len(rows_data) + 1)
    ws.freeze_panes = 'A2'
    build_trace_sheet(wb, raw_data)
    return wb


def main():
    parser = argparse.ArgumentParser(description="PFMEA JSON → Excel 29列")
    parser.add_argument("-i", "--input", required=True, help="输入 JSON 文件")
    parser.add_argument("-o", "--output", required=True, help="输出 Excel 文件")
    parser.add_argument("--pi", default="", help="过程项 (Process Item)")
    parser.add_argument("--f-pi", default="", help="封面/旧数组格式: 过程项功能；对象型 JSON 应提供行级 f_pi")
    parser.add_argument("--f-ps", default="", help="旧数组格式: 过程步骤功能；对象型 JSON 应提供行级 f_ps")
    parser.add_argument("--title", default="PFMEA", help="Sheet 名称")
    parser.add_argument("--cover-project", default="", help="封面: 项目名称")
    parser.add_argument("--cover-pfmea-no", default="", help="封面: PFMEA编号")
    parser.add_argument("--cover-scope", default="", help="封面: 分析范围")
    parser.add_argument("--cover-product", default="", help="封面: 产品/半成品对象")
    parser.add_argument("--cover-equipment", default="", help="封面: 设备类型")
    parser.add_argument("--cover-dept", default="", help="封面: 编制部门")
    parser.add_argument("--cover-author", default="", help="封面: 编制人")
    parser.add_argument("--cover-date", default="", help="封面: 编制日期")
    parser.add_argument("--cover-version", default="V1.0", help="封面: 版本")
    parser.add_argument("--fast", action="store_true",
                        help="快速模式: 仅保留表头、列宽、冻结窗格和必要评分/AP格式，跳过逐格边框、隔行底色和固定行高")
    args = parser.parse_args()

    data, fmt = load_json(args.input)
    pi = args.pi
    f_pi = getattr(args, 'f_pi')

    rows = []
    for i, r in enumerate(data):
        try:
            if fmt == "object":
                row = row_from_object(r, pi, f_pi, args.f_ps)
            else:
                row = row_from_array(r, pi, f_pi, args.f_ps)
            rows.append(row)
        except Exception as e:
            print(f"[ERROR] Row {i}: {e}", file=sys.stderr)
            sys.exit(1)

    print(f"Loaded {len(rows)} rows ({fmt} format)")

    # 封面信息（任一 cover 参数非空即生成封面）
    cover_info = None
    if any([args.cover_project, args.cover_pfmea_no, args.cover_scope,
            args.cover_product, args.cover_equipment, args.cover_dept,
            args.cover_author, args.cover_date]):
        cover_info = {
            "project": args.cover_project,
            "pfmea_no": args.cover_pfmea_no,
            "pi": args.pi,
            "f_pi": getattr(args, 'f_pi', ""),
            "scope": args.cover_scope,
            "product": args.cover_product,
            "equipment": args.cover_equipment,
            "dept": args.cover_dept,
            "author": args.cover_author,
            "date": args.cover_date,
            "version": args.cover_version,
        }

    wb = build_workbook(rows, args.title, cover_info, fast=args.fast,
                        raw_data=data if fmt == "object" else None)
    wb.save(args.output)
    print(f"Saved → {args.output}")


if __name__ == "__main__":
    main()
