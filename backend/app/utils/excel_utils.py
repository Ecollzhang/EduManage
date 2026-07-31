"""Excel 导入导出工具"""
import io
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter


def create_workbook(headers, title=None):
    """创建带样式的 Excel 工作簿"""
    wb = Workbook()
    ws = wb.active

    header_font = Font(name='微软雅黑', bold=True, size=11, color='FFFFFF')
    header_fill = PatternFill(start_color='409EFF', end_color='409EFF', fill_type='solid')
    header_alignment = Alignment(horizontal='center', vertical='center')
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin'),
    )

    start_row = 1
    if title:
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
        ws.cell(row=1, column=1, value=title).font = Font(name='微软雅黑', bold=True, size=14)
        ws.cell(row=1, column=1).alignment = Alignment(horizontal='center')
        start_row = 2

    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=start_row, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border

    # 设置列宽
    for col_idx in range(1, len(headers) + 1):
        ws.column_dimensions[get_column_letter(col_idx)].width = 18

    return wb, ws


def write_rows(ws, rows, start_row=2):
    """写入数据行"""
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin'),
    )
    for row_idx, row_data in enumerate(rows):
        for col_idx, value in enumerate(row_data, 1):
            cell = ws.cell(row=start_row + row_idx, column=col_idx, value=value)
            cell.border = thin_border
            cell.alignment = Alignment(vertical='center')


def export_to_excel(headers, rows, title=None):
    """导出数据到 Excel 字节流"""
    wb, ws = create_workbook(headers, title)
    start_row = 2 if title else 1
    write_rows(ws, rows, start_row)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def parse_excel(file_stream):
    """解析上传的 Excel 文件，返回 (headers, rows)"""
    from openpyxl import load_workbook
    wb = load_workbook(file_stream, read_only=True)
    ws = wb.active

    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return [], []

    headers = [str(h) if h else '' for h in rows[0]]
    data_rows = [list(r) for r in rows[1:]]

    return headers, data_rows
