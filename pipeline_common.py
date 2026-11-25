"""Shared data-processing logic for the Q14 quality dashboard.

Used by both:
- build_data.py (one-off / manual local rebuild from a folder of Excel files)
- app.py (the Streamlit admin-upload + viewer app; parses one uploaded file
  at a time and merges it into the accumulated dataset stored on GitHub)

Keeping this logic in one place means the upload path in the Streamlit app
and the manual rebuild path always agree on how a raw Q14 export is turned
into dashboard data.
"""
import io
import math
from collections import defaultdict

import pandas as pd
import openpyxl

CORE = ['PD', '大類編號', '大類', '次類', '類型編號', '類型', '產品編號', '工單量', '完工量',
        '總不良數', '當月完工量', '當月不良品加總', '當月不良率']


def clean_num(v):
    if v is None:
        return 0
    if isinstance(v, float) and math.isnan(v):
        return 0
    try:
        return float(v)
    except (ValueError, TypeError):
        return 0


def load_xls_html(file_like_or_path):
    """Legacy monthly export: an .xls file that is actually HTML underneath
    (as produced by some report systems). pandas.read_html handles it, but
    the encoding must be forced to utf-8 or Chinese headers become mojibake.
    """
    df = pd.read_html(file_like_or_path, encoding='utf-8')[0]
    df = df[df['PD'].notna()].copy()
    return df


def load_xlsx(file_like_or_path, sheet_name=None):
    """A real .xlsx export. If sheet_name is not given, the first sheet is
    used (uploads won't reliably have the exact sheet name the original
    monthly export used).
    """
    wb = openpyxl.load_workbook(file_like_or_path, data_only=True)
    ws = wb[sheet_name] if sheet_name else wb[wb.sheetnames[0]]
    headers = [ws.cell(row=2, column=c).value for c in range(2, 57)]  # skip col A blank
    rows = []
    for r in range(3, ws.max_row + 1):
        row = [ws.cell(row=r, column=c).value for c in range(2, 57)]
        if row[0] is None:
            continue
        rows.append(row)
    df = pd.DataFrame(rows, columns=headers)
    return df


def load_any(filename, file_bytes):
    """Dispatch on file extension/content: real .xlsx vs HTML-wrapped .xls.

    file_bytes: raw bytes of the uploaded file (e.g. from a Streamlit
    UploadedFile via .getvalue(), or from open(path, 'rb').read()).
    """
    name_lower = (filename or '').lower()
    buf = io.BytesIO(file_bytes)
    if name_lower.endswith('.xlsx') or name_lower.endswith('.xlsm'):
        return load_xlsx(buf)
    if name_lower.endswith('.xls'):
        # Could be a real legacy binary .xls or (more likely, for this
        # report) an HTML file with an .xls extension. Sniff the content:
        # openpyxl can't open true .xls at all, so try HTML first, and if
        # that fails, fall back to xlsx-style loading in case the extension
        # is simply wrong.
        head = file_bytes[:512].lstrip().lower()
        if head.startswith(b'<html') or b'<table' in head or b'<?xml' in head:
            return load_xls_html(buf)
        try:
            return load_xls_html(buf)
        except Exception:
            buf.seek(0)
            return load_xlsx(buf)
    # Unknown extension: try xlsx first, then HTML-table fallback.
    try:
        return load_xlsx(buf)
    except Exception:
        buf.seek(0)
        return load_xls_html(buf)


def df_to_records(df, month_label):
    defect_cols = [c for c in df.columns if c not in CORE and c is not None and str(c) != 'Unnamed: 0']
    records = []
    for _, row in df.iterrows():
        defects = {}
        for c in defect_cols:
            v = clean_num(row.get(c))
            if v and v > 0:
                defects[str(c)] = v
        cat_raw = row.get('大類')
        category = str(cat_raw).strip() if cat_raw is not None and str(cat_raw).strip() not in ('nan', 'None', '') else '未分類'
        if category == 'NA':
            category = '未分類'
        type_raw = row.get('類型')
        rtype = str(type_raw).strip() if type_raw is not None and str(type_raw).strip() not in ('nan', 'None') else '未標示'
        sub_raw = row.get('次類')
        subcategory = str(sub_raw).strip() if sub_raw not in (None, '') else ''
        if subcategory in ('', 'nan', 'None'):
            subcategory = '未標示'
        rec = {
            'month': month_label,
            'pd': str(row.get('PD')),
            'product': str(row.get('產品編號')) if row.get('產品編號') is not None else '',
            'category': category,
            'subcategory': subcategory,
            'type': rtype,
            'order_qty': clean_num(row.get('工單量')),
            'completed_total': clean_num(row.get('完工量')),
            'bad_total': clean_num(row.get('總不良數')),
            'completed': clean_num(row.get('當月完工量')),
            'bad': clean_num(row.get('當月不良品加總')),
            'rate': clean_num(row.get('當月不良率')),
            'defects': defects,
        }
        records.append(rec)
    return records


def load_subcategory_names(file_like_or_path, sheet_name='工作表1'):
    wb = openpyxl.load_workbook(file_like_or_path, data_only=True)
    ws = wb[sheet_name] if sheet_name in wb.sheetnames else wb[wb.sheetnames[0]]
    names = {}
    for r in range(2, ws.max_row + 1):
        code = ws.cell(row=r, column=2).value
        name = ws.cell(row=r, column=3).value
        if code is None:
            continue
        names[str(code).strip()] = name
    return names


def build_dataset(all_records, months, month_display, subcategory_names, generated_note):
    """Turn a flat list of per-order records (across however many months)
    into the full dashboard data dict consumed by dashboard_template.py.

    months: list of 'YYYY-MM' strings, any order (will be sorted here).
    month_display: dict 'YYYY-MM' -> short label, e.g. {'2026-05': '5月'}.
    """
    months = sorted(set(months))

    monthly_summary = []
    for m in months:
        rows = [r for r in all_records if r['month'] == m]
        completed = sum(r['completed'] for r in rows)
        bad = sum(r['bad'] for r in rows)
        rate = round(bad / (completed + bad) * 100, 2) if (completed + bad) else 0  # 與 Excel「當月不良率」同一算法
        monthly_summary.append({
            'month': m,
            'label': month_display.get(m, m),
            'completed': int(completed),
            'bad': int(bad),
            'rate': rate,
            'order_count': len(rows),
        })

    cat_agg = defaultdict(lambda: {'completed': 0, 'bad': 0, 'order_count': 0})
    for r in all_records:
        key = (r['month'], r['category'])
        cat_agg[key]['completed'] += r['completed']
        cat_agg[key]['bad'] += r['bad']
        cat_agg[key]['order_count'] += 1

    category_summary = []
    for (m, cat), v in cat_agg.items():
        rate = round(v['bad'] / (v['completed'] + v['bad']) * 100, 2) if (v['completed'] + v['bad']) else 0
        category_summary.append({
            'month': m,
            'category': cat,
            'completed': int(v['completed']),
            'bad': int(v['bad']),
            'rate': rate,
            'order_count': v['order_count'],
        })

    defect_agg = defaultdict(float)
    for r in all_records:
        for name, cnt in r['defects'].items():
            defect_agg[(r['month'], name)] += cnt

    defect_summary = [{'month': m, 'defect': name, 'count': int(cnt)} for (m, name), cnt in defect_agg.items()]

    work_orders = []
    for r in all_records:
        work_orders.append({
            'month': r['month'],
            'pd': r['pd'],
            'product': r['product'],
            'category': r['category'],
            'subcategory': r['subcategory'],
            'type': r['type'],
            'completed': int(r['completed']),
            'bad': int(r['bad']),
            'rate': r['rate'],
            'defects': r['defects'],
        })

    return {
        'months': months,
        'month_display': month_display,
        'monthly_summary': monthly_summary,
        'category_summary': category_summary,
        'defect_summary': defect_summary,
        'work_orders': work_orders,
        'subcategory_names': subcategory_names,
        'generated_note': generated_note,
    }


def month_label_zh(month_key):
    """'2026-05' -> '5月'"""
    return f"{int(month_key.split('-')[1])}月"


def upsert_month(data, month_key, new_records, subcategory_names=None, note_prefix='資料來源: Q14產品良率V2_總良率細部資料'):
    """Replace (or add) one month's worth of records inside an existing
    dashboard data dict, re-sort months chronologically, and rebuild all
    derived summaries. Returns a new data dict; does not mutate in place.
    """
    # Recover the flat record list for all *other* months from work_orders,
    # since that's the only place per-order detail is kept.
    other_records = [
        {
            'month': w['month'], 'pd': w['pd'], 'product': w['product'],
            'category': w['category'], 'subcategory': w['subcategory'], 'type': w['type'],
            'completed': w['completed'], 'bad': w['bad'], 'rate': w['rate'], 'defects': w['defects'],
        }
        for w in data.get('work_orders', []) if w['month'] != month_key
    ]
    all_records = other_records + new_records

    months = sorted(set(w['month'] for w in all_records))
    month_display = dict(data.get('month_display', {}))
    for m in months:
        month_display.setdefault(m, month_label_zh(m))

    merged_subcat = dict(data.get('subcategory_names', {}))
    if subcategory_names:
        merged_subcat.update(subcategory_names)

    if len(months) == 1:
        note = f"{note_prefix} {month_display[months[0]]}"
    else:
        fy, fm = months[0].split('-')
        ly, lm = months[-1].split('-')
        if fy == ly:
            note = f"{note_prefix} {fy}年{int(fm)}-{int(lm)}月"
        else:
            note = f"{note_prefix} {fy}年{int(fm)}月–{ly}年{int(lm)}月"

    return build_dataset(all_records, months, month_display, merged_subcat, note)
