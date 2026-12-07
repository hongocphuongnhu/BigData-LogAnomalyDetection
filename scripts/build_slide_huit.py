"""Dung slide bao ve tren mau nhan dien HUIT (vie_16x9_slide-nhan-dien-huit.pptx).

14 slide theo dung thu tu va noi dung cua doc/kich-ban-demo-cua-nhu.md: Nhu noi slide 1 den 7 va
12, 13; Dinh noi slide 8 den 11; slide 14 ket luan chung. Noi dung viet ngay trong file nay (khong
doc doc/slide-*.json) de khong dung toi bo slide cu trong doc/.

Quy uoc trinh bay:
- Toan bo chu dung Times New Roman (ca font chu de cua theme, de chu ke thua cung doi theo).
- Dau dong la gach ngang.
- Chu tren slide chi dung dau phay va dau cham, tru dong log NASA minh hoa (du lieu nguyen van).
- Khong de mot chu le roi xuong dong cuoi: kiem lai bang scripts/check_slide_orphans.ps1.

    python scripts/build_slide_huit.py
    python scripts/build_slide_huit.py --out duong/dan/Slide_Nhom.pptx

Can python-pptx va Pillow tren host.
"""
from __future__ import annotations

import argparse
import math
import random
import re
from pathlib import Path

from lxml import etree
from PIL import ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "doc"
FIG = ROOT / "data" / "reports" / "figures"
SUBMIT = DOC / "HoNgocPhuongNhu_NguyenXuanDinh"

FONT = "Times New Roman"
BLUE = RGBColor(0x20, 0x72, 0xB7)
NAVY = RGBColor(0x04, 0x4F, 0x9E)
RED = RGBColor(0xE8, 0x1F, 0x26)
ORANGE = RGBColor(0xE0, 0x7B, 0x00)
GREEN = RGBColor(0x1E, 0x8E, 0x4E)
CYAN = RGBColor(0x0E, 0x8F, 0xB8)
TEXT = RGBColor(0x35, 0x42, 0x53)
MUTED = RGBColor(0x6B, 0x77, 0x85)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TINT = RGBColor(0xE6, 0xF0, 0xF9)
LINE = RGBColor(0xB7, 0xCD, 0xE3)
OWNERS = {"nhu": "PHẦN NHƯ", "dinh": "PHẦN ĐỊNH", "nhom": "NHƯ VÀ ĐỊNH"}

# Vung noi dung nam giua tieu de cua layout Title Only va chan trang cua mau.
LEFT, RIGHT = 0.92, 12.42
TOP, BOTTOM = 2.0, 7.05
WIDTH = RIGHT - LEFT


# ---------------------------------------------------------------------------
# Chu va font
# ---------------------------------------------------------------------------

def keep_together(text: str) -> str:
    # Dau cach khong ngat quanh dau bang: "k = 2", "θ = 7,49" luon nam tron mot dong.
    return text.replace(" = ", "\u00a0=\u00a0")


def style_run(run, size, bold=False, color=TEXT, italic=False) -> None:
    run.font.size, run.font.bold, run.font.italic = Pt(size), bold, italic
    run.font.name = FONT
    run.font.color.rgb = color
    # Dat ca ea va cs de PowerPoint khong lay font khac cho chu co dau.
    r_pr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        if r_pr.find(qn(tag)) is None:
            etree.SubElement(r_pr, qn(tag)).set("typeface", FONT)


def set_dash_bullet(paragraph, size: float) -> None:
    # Dau dong gach ngang, thut treo de dong thu hai thang chu.
    p_pr = paragraph._p.get_or_add_pPr()
    p_pr.set("marL", str(Emu(Inches(0.3))))
    p_pr.set("indent", str(-Emu(Inches(0.3))))
    for tag in ("a:buClr", "a:buFont", "a:buChar", "a:buNone"):
        for old in p_pr.findall(qn(tag)):
            p_pr.remove(old)
    bu_clr = etree.SubElement(p_pr, qn("a:buClr"))
    etree.SubElement(bu_clr, qn("a:srgbClr")).set("val", "2072B7")
    etree.SubElement(p_pr, qn("a:buFont")).set("typeface", FONT)
    etree.SubElement(p_pr, qn("a:buChar")).set("char", "-")


def fill_frame(frame, lines, size, color=TEXT, bold=False, align=PP_ALIGN.LEFT, bullets=False,
               space=0.45, anchor=MSO_ANCHOR.TOP, margin=0.05) -> None:
    """lines: chuoi hoac list cac doan; moi doan la chuoi hoac list run (text, size, bold, color)."""
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = frame.margin_right = Inches(margin)
    frame.margin_top = frame.margin_bottom = Inches(0.03)
    if isinstance(lines, str):
        lines = [lines]
    for index, line in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        runs = line if isinstance(line, list) else [(line, size, bold, color)]
        for text, r_size, r_bold, r_color in runs:
            style_run(paragraph.add_run(), r_size, r_bold, r_color)
            paragraph.runs[-1].text = keep_together(text)
        if bullets:
            set_dash_bullet(paragraph, size)
        if index < len(lines) - 1:
            paragraph.space_after = Pt(size * space)


def add_text(slide, x, y, w, h, lines, size, color=TEXT, bold=False, bullets=False, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, space=0.45):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    fill_frame(box.text_frame, lines, size, color, bold, align, bullets, space, anchor)
    return box


def text_width(text: str, size: float, bold=False) -> float:
    """Do rong chu (inch) bang chinh file font Times New Roman cua Windows."""
    font = ImageFont.truetype("C:/Windows/Fonts/timesbd.ttf" if bold else "C:/Windows/Fonts/times.ttf",
                              int(size * 10))
    return font.getlength(text) / 10 / 72


# ---------------------------------------------------------------------------
# Hinh khoi
# ---------------------------------------------------------------------------

def box(slide, x, y, w, h, lines=None, size=18, fill=TINT, line=None, color=TEXT, bold=False,
        align=PP_ALIGN.CENTER, shape=MSO_SHAPE.ROUNDED_RECTANGLE, dash=False, anchor=MSO_ANCHOR.MIDDLE,
        space=0.2, radius=0.12):
    item = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        item.adjustments[0] = min(0.5, radius / min(w, h))
    if fill is None:
        item.fill.background()
    else:
        item.fill.solid()
        item.fill.fore_color.rgb = fill
    if line is None:
        item.line.fill.background()
    else:
        item.line.color.rgb = line
        item.line.width = Pt(1.5)
        if dash:
            item.line.dash_style = MSO_LINE.DASH
    item.shadow.inherit = False
    if lines:
        fill_frame(item.text_frame, lines, size, color, bold, align, anchor=anchor, space=space, margin=0.08)
    return item


def arrow(slide, x1, y1, x2, y2, color=BLUE, width=2.25, dash=False, head=True):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = color
    conn.line.width = Pt(width)
    if dash:
        conn.line.dash_style = MSO_LINE.DASH
    if head:
        # tailEnd phai dung sau solidFill va prstDash trong a:ln, nen them cuoi cung.
        end = etree.SubElement(conn.line._get_or_add_ln(), qn("a:tailEnd"))
        end.set("type", "triangle")
        end.set("w", "med")
        end.set("len", "med")
    return conn


def dot(slide, cx, cy, r, color):
    item = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - r), Inches(cy - r), Inches(2 * r), Inches(2 * r))
    item.fill.solid()
    item.fill.fore_color.rgb = color
    item.line.fill.background()
    item.shadow.inherit = False
    return item


def stat(slide, x, y, w, h, number, label, color=BLUE, num_size=34, label_size=17, fill=TINT,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    """O so lieu: so lon o tren, nhan nho o duoi."""
    box(slide, x, y, w, h, [[(number, num_size, True, color)], [(label, label_size, False, TEXT)]],
        fill=fill, space=0.1, shape=shape)


def add_picture(slide, path: Path, x, y, w, h) -> None:
    picture = slide.shapes.add_picture(str(path), Inches(x), Inches(y))
    ratio = min(Inches(w) / picture.width, Inches(h) / picture.height)
    picture.width, picture.height = int(picture.width * ratio), int(picture.height * ratio)
    picture.left = int(Inches(x) + (Inches(w) - picture.width) / 2)
    picture.top = int(Inches(y) + (Inches(h) - picture.height) / 2)


def add_table(slide, header, rows, x, y, w, h, size, widths=None, first_bold=True, header_size=None):
    count = len(rows) + 1
    shape = slide.shapes.add_table(count, len(header), Inches(x), Inches(y), Inches(w), Inches(h))
    grid = shape.table
    # Tat style mac dinh cua PowerPoint de mau bang theo bang mau HUIT.
    tbl_pr = shape._element.graphic.graphicData.tbl.tblPr
    for attr in ("bandRow", "firstRow"):
        tbl_pr.set(attr, "0")
    weights = widths or [1] * len(header)
    for c, weight in enumerate(weights):
        grid.columns[c].width = int(Inches(w) * weight / sum(weights))
    header_h = min(0.6, h / count)
    grid.rows[0].height = Inches(header_h)
    for r in range(1, count):
        grid.rows[r].height = Inches((h - header_h) / (count - 1))

    def fill(cell, text, header_row, tint, bold):
        cell.fill.solid()
        cell.fill.fore_color.rgb = BLUE if header_row else (TINT if tint else WHITE)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = cell.margin_right = Inches(0.1)
        cell.margin_top = cell.margin_bottom = Inches(0.04)
        frame = cell.text_frame
        frame.word_wrap = True
        # "\n" trong o la ngat dong chu dong de cac dong can nhau, khong de chu le roi xuong.
        for index, part in enumerate(text.split("\n")):
            paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
            run = paragraph.add_run()
            run.text = keep_together(part)
            style_run(run, header_size or size if header_row else size, header_row or bold,
                      WHITE if header_row else (NAVY if bold else TEXT))

    for c, text in enumerate(header):
        fill(grid.cell(0, c), text, True, False, True)
    for r, row in enumerate(rows, start=1):
        for c, text in enumerate(row):
            fill(grid.cell(r, c), text, False, r % 2 == 0, first_bold and c == 0)
    return shape


# ---------------------------------------------------------------------------
# Khung slide
# ---------------------------------------------------------------------------

def new_slide(prs, layouts, title: str, owner: str, notes: str):
    slide = prs.slides.add_slide(layouts["Title Only"])
    frame = slide.shapes.title.text_frame
    frame.text = ""
    style_run(frame.paragraphs[0].add_run(), 32, True, BLUE)
    frame.paragraphs[0].runs[0].text = title
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    add_text(slide, 9.3, 0.18, 3.8, 0.42, [OWNERS[owner]], 14, WHITE, bold=True, align=PP_ALIGN.RIGHT)
    slide.notes_slide.notes_text_frame.text = notes
    return slide


def fill_cover(slide) -> None:
    # Trang bia giu anh truong va dai xanh cua mau, chi thay 4 o chu H1 den H4.
    boxes = [s for s in slide.shapes if s.has_text_frame]
    spec = [  # (cac dong, co chu, mau, dam, y, cao)
        (["ĐỒ ÁN NHẬP MÔN BIG DATA, ĐỀ TÀI SỐ 13"], 30, RED, True, 1.05, 0.6),
        # Ngat dong tay de ten de tai chia deu hai dong, khong de mot chu roi xuong dong.
        (["Phân tích dữ liệu nhật ký hệ thống", "để phát hiện bất thường"], 36, NAVY, True, 1.7, 1.25),
        (["Giảng viên hướng dẫn, Ngô Dương Hà"], 22, TEXT, True, 3.05, 0.45),
        (["Nguyễn Xuân Định, 2001230178", "Hồ Ngọc Phương Như, 2001230629", "Lớp 14DHTH04, tháng 12 năm 2026"],
         18, TEXT, False, 3.55, 1.25),
    ]
    for item, (lines, size, color, bold, y, h) in zip(boxes, spec):
        item.left, item.top, item.width, item.height = Inches(1.0), Inches(y), Inches(11.33), Inches(h)
        frame = item.text_frame
        for extra in frame.paragraphs[1:]:
            extra._p.getparent().remove(extra._p)
        for run in frame.paragraphs[0].runs:
            run._r.getparent().remove(run._r)
        fill_frame(frame, lines, size, color, bold, PP_ALIGN.CENTER, space=0.1)
    slide.notes_slide.notes_text_frame.text = (
        "Em chào thầy. Nhóm em gồm Như và Định, đề tài là phân tích log truy cập web để phát hiện bất thường. "
        "Ở buổi trước nhóm đã trình bày lý thuyết Apache Spark, nên hôm nay em không nói lại Spark. "
        "Em sẽ trình bày bài toán, kiến trúc và lý thuyết của các công nghệ còn lại, sau đó demo hệ thống chạy thật.")


# ---------------------------------------------------------------------------
# 13 slide noi dung
# ---------------------------------------------------------------------------

def slide_bai_toan(prs, layouts):
    s = new_slide(prs, layouts, "Bài toán, mỗi request là một dòng log", "nhu", (
        "Mỗi lần có người mở một trang web, máy chủ ghi lại một dòng log như thế này. Đây là dòng đầu tiên "
        "trong log của NASA. IP 199.72.81.55 xin trang lịch sử Apollo, mã 200 là thành công, nhận về 6.245 byte. "
        "Mã 404 là không tìm thấy, mã 5xx là máy chủ lỗi.\n"
        "Kẻ tấn công cũng chỉ là một người gửi request, nên tấn công nào cũng để lại dấu vết trong log. Nhưng log "
        "có hàng triệu dòng, người quản trị không thể đọc bằng mắt. Bài toán của nhóm là cho máy tự tìm những IP "
        "hành xử khác thường, đưa lên dashboard và báo động."))
    add_text(s, LEFT, TOP, WIDTH, 0.45, "Dòng đầu tiên trong log máy chủ web của NASA, tháng 7 năm 1995", 18,
             MUTED, align=PP_ALIGN.CENTER)
    # Dong log nguyen van, moi truong mot o de mui ten chi dung truong.
    parts = [("199.72.81.55", "IP", NAVY), ("- -", None, MUTED),
             ("[01/Jul/1995:00:00:01 -0400]", "Thời điểm", CYAN),
             ('"GET /history/apollo/ HTTP/1.0"', "Đường dẫn", GREEN),
             ("200", "Mã trạng thái", ORANGE), ("6245", "Số byte", RED)]
    size, pad, gap = 22, 0.24, 0.1
    widths = [text_width(t, size) + pad for t, _, _ in parts]
    x = LEFT + (WIDTH - sum(widths) - gap * (len(parts) - 1)) / 2
    chip_y, chip_h = 2.6, 0.62
    for (text, label, color), w in zip(parts, widths):
        chip = box(s, x, chip_y, w, chip_h, [[(text, size, False, TEXT)]], fill=WHITE if label else None,
                   line=color if label else None)
        chip.text_frame.margin_left = chip.text_frame.margin_right = Inches(0.02)
        if label:
            cx = x + w / 2
            # Nhan "So byte" ha thap mot bac de khong de len nhan "Ma trang thai" ngay ben canh.
            label_y = 3.85 if label == "Số byte" else 3.45
            arrow(s, cx, label_y, cx, chip_y + chip_h + 0.04, color, 2)
            label_w = text_width(label, 19, True) + 0.3
            # Nhan "Ma trang thai" rong hon o "200" nen can phai vao mui ten, chua cho mui ten cua "6245".
            label_x = cx - label_w + 0.45 if label == "Mã trạng thái" else cx - label_w / 2
            add_text(s, label_x, label_y, label_w, 0.42, label, 19, color, bold=True,
                     align=PP_ALIGN.RIGHT if label == "Mã trạng thái" else PP_ALIGN.CENTER)
        x += w + gap
    add_text(s, LEFT, 4.5, WIDTH, 0.45, "Mã 200 là thành công, 404 là không tìm thấy, 5xx là máy chủ lỗi", 19,
             TEXT, align=PP_ALIGN.CENTER)
    box(s, 1.6, 5.25, 10.13, 1.45,
        [[("Từ hàng triệu dòng log, tìm IP có hành vi lệch khỏi số đông,", 25, True, WHITE)],
         [("đưa lên dashboard và bắn cảnh báo.", 25, True, WHITE)]], fill=BLUE, space=0.1)


def slide_tan_cong(prs, layouts):
    s = new_slide(prs, layouts, "Bốn kiểu tấn công web", "nhu", (
        "Nhóm tập trung vào 4 kiểu tấn công web phổ biến. Dò quét, một IP thử hàng loạt đường dẫn nhạy cảm, nên ra "
        "rất nhiều lỗi 404. Chèn SQL, nhét câu lệnh SQL vào ô tìm kiếm. Dò mật khẩu, đăng nhập sai liên tục. "
        "DDoS phá cache, vài chục IP cùng mở những bài viết hiếm. Bài hiếm không có trong bộ nhớ đệm nên mọi request "
        "đều phải xuống cơ sở dữ liệu, làm máy chủ quá tải và trả lỗi 5xx."))
    add_table(s, ["Kiểu tấn công", "Hiểu đơn giản", "Dấu vết trong log"], [
        ["Dò quét", "Một IP gõ cửa hàng loạt đường dẫn\nnhạy cảm như /.env, /wp-admin",
         "Rất nhiều lỗi 404,\nnhiều đường dẫn khác nhau"],
        ["Chèn SQL", "Nhét câu lệnh SQL vào ô tìm kiếm\nđể đọc trộm cơ sở dữ liệu",
         "Đường dẫn chứa\nUNION SELECT, OR 1=1"],
        ["Dò mật khẩu", "Thử đăng nhập trang quản trị\nhàng chục lần liên tiếp",
         "Nhiều POST vào trang đăng nhập,\nnhiều lỗi 401, 403"],
        ["DDoS phá cache", "Vài chục IP cùng mở bài viết hiếm\nđể né bộ nhớ đệm,\ndồn tải vào cơ sở dữ liệu",
         "Cache MISS cao,\nmáy chủ trả lỗi 5xx,\ntốc độ request cao"],
    ], LEFT, TOP + 0.1, WIDTH, 4.85, 20, widths=[2.35, 4.75, 4.4], header_size=21)


def slide_nguon(prs, layouts):
    s = new_slide(prs, layouts, "Hai nguồn dữ liệu", "nhu", (
        "Nhóm dùng hai nguồn dữ liệu. Nguồn thứ nhất là log thật của máy chủ web NASA tháng 7 năm 1995, bộ dữ liệu "
        "công khai, gần 1,9 triệu dòng. Log thật nhưng không có nhãn, tức không ai đánh dấu dòng nào là tấn công, "
        "nên không đo được mô hình đúng hay sai.\n"
        "Vì vậy nhóm tự viết bộ sinh log mô phỏng một trang báo điện tử, có người đọc bình thường và chèn 4 kiểu "
        "tấn công. Bộ này có 1.065.283 dòng, mỗi dòng có nhãn, nên nhóm tính được mô hình bắt đúng bao nhiêu. "
        "Mô hình không được nhìn nhãn, nhãn chỉ dùng để chấm điểm."))
    add_table(s, ["", "Log NASA", "Log mô phỏng"], [
        ["Nguồn", "Máy chủ web thật của NASA,\ntháng 7 năm 1995, công khai",
         "Bộ sinh log nhóm tự viết,\ngiả làm trang báo điện tử"],
        ["Số dòng", "1.891.715", "1.065.283\ntrong đó 2,72% là tấn công"],
        ["Nhãn tấn công", "Không có", "Có cho từng dòng"],
        ["Dùng để", "Chứng minh chạy được\ntrên log thật", "Đo độ chính xác,\ndemo thời gian thực"],
    ], LEFT, TOP + 0.1, WIDTH, 4.6, 22, widths=[2.3, 4.6, 4.6], header_size=23)


def flow_panel(s, x, title, steps, color, last_color):
    w = 5.5
    box(s, x, TOP + 0.05, w, 0.7, [[(title, 26, True, WHITE)]], fill=color, shape=MSO_SHAPE.RECTANGLE)
    box(s, x, TOP + 0.75, w, 4.1, fill=TINT, shape=MSO_SHAPE.RECTANGLE)
    y = TOP + 1.05
    for index, step in enumerate(steps):
        last = index == len(steps) - 1
        box(s, x + 0.45, y, w - 0.9, 0.85, [[(step, 22, last, WHITE if last else TEXT)]],
            fill=last_color if last else WHITE, line=None if last else LINE)
        if not last:
            arrow(s, x + w / 2, y + 0.87, x + w / 2, y + 1.28, color, 2.5)
        y += 1.3


def slide_lo_va_thuc(prs, layouts):
    s = new_slide(prs, layouts, "Theo lô và thời gian thực", "nhu", (
        "Hệ thống chạy theo hai cách. Cách thứ nhất là theo lô, dữ liệu có sẵn được xử lý một lần từ đầu đến cuối. "
        "Log NASA là file cũ nên chỉ xử lý theo lô.\n"
        "Cách thứ hai là thời gian thực. Nhóm không có máy chủ web thật đang bị tấn công, nên viết một bộ phát log "
        "ghi log liên tục vào một thư mục, giống máy chủ đang hoạt động. Spark Streaming cứ 10 giây đọc phần log mới, "
        "tự chấm điểm và tự bắn cảnh báo, không cần ai can thiệp. Muốn nối với máy chủ thật thì chỉ cần thay thư mục "
        "bằng một hàng đợi như Kafka. Phần demo em sẽ cho chạy một cuộc tấn công giả để thầy xem."))
    flow_panel(s, LEFT + 0.05, "Theo lô",
               ["Dữ liệu có sẵn", "Xử lý một lần, 9 bước", "Log NASA và bộ mô phỏng chính"], NAVY, NAVY)
    flow_panel(s, RIGHT - 5.55, "Thời gian thực",
               ["Bộ phát log giả lập", "Spark Streaming, 10 giây một lô", "Cảnh báo tự động"], BLUE, RED)


def slide_kien_truc(prs, layouts):
    s = new_slide(prs, layouts, "Kiến trúc tổng thể", "nhu", (
        "Đây là kiến trúc tổng thể. Log được lưu trên HDFS. Spark đọc từ HDFS để làm sạch và tính đặc trưng hành vi "
        "của từng IP. Thuật toán phân cụm KMeans chấm điểm mức bất thường. Kết quả được đẩy sang Elasticsearch để tìm "
        "kiếm nhanh, Kibana vẽ dashboard và chạy luật cảnh báo. Nhánh thời gian thực dùng chung hàm đặc trưng và chung "
        "mô hình với nhánh lô.\n"
        "Năm khối này đúng với năm yêu cầu của đề bài. Toàn bộ chạy trên laptop của em bằng Docker, gồm 6 container, "
        "Spark master và worker, NameNode và DataNode của HDFS, Elasticsearch và Kibana."))
    add_picture(s, DOC / "images" / "kien_truc_2026-12-05.png", LEFT, TOP, 7.85, BOTTOM - TOP - 0.05)
    x, w = 9.15, RIGHT - 9.15
    add_text(s, x, TOP, w, 0.95, ["Chạy trên 1 laptop", "bằng Docker, 6 container"], 21, NAVY, bold=True,
             align=PP_ALIGN.CENTER, space=0.05)
    names = ["Spark master", "Spark worker", "HDFS NameNode", "HDFS DataNode", "Elasticsearch", "Kibana"]
    y = TOP + 1.05
    for name in names:
        box(s, x + 0.15, y, w - 0.3, 0.46, [[(name, 18, False, TEXT)]], fill=TINT, line=LINE)
        y += 0.56
    box(s, x, y + 0.12, w, 0.62, [[("Spark 1 worker, 2 lõi, 2 GB", 18, True, WHITE)]], fill=BLUE)


def slide_hdfs(prs, layouts):
    s = new_slide(prs, layouts, "Lưu trữ, HDFS, bốn tầng dữ liệu, Parquet", "nhu", (
        "Về lưu trữ, nhóm dùng HDFS, hệ thống file phân tán của Hadoop, dành cho file lớn ghi một lần đọc nhiều lần. "
        "NameNode giữ danh mục file, DataNode lưu dữ liệu thật. File được chia thành các block, mỗi block có thể nhân "
        "bản sang nhiều máy để hỏng một máy không mất dữ liệu. Trên laptop nhóm chỉ có một DataNode, hệ số nhân bản "
        "là 1, kiểm tra bằng fsck cho kết quả HEALTHY.\n"
        "Dữ liệu chia bốn tầng, mỗi tầng sạch hơn tầng trước. Raw và bronze giữ log gốc để chạy lại được khi code sai. "
        "Silver là log đã làm sạch. Gold là đặc trưng, điểm bất thường, cảnh báo và thống kê.\n"
        "Silver lưu dạng Parquet, lưu theo cột và có nén, nên Spark chỉ đọc cột cần dùng. Dữ liệu còn chia thư mục "
        "theo ngày và giờ. Đo trên cùng truy vấn, Parquet nhanh hơn JSONL 5,10 lần, nhỏ hơn 6,85 lần. Cả pipeline "
        "theo lô đọc và ghi thẳng trên HDFS, 9 bước hết khoảng 440 giây. Tiếp theo bạn Định trình bày phần làm sạch "
        "và mô hình."))
    tiers = [("raw", "file log tải về", RGBColor(0x5B, 0x6B, 0x7C)),
             ("bronze", "log gốc, chạy lại được", RGBColor(0xA0, 0x52, 0x2D)),
             ("silver", "đã làm sạch, Parquet", RGBColor(0x6E, 0x7F, 0x90)),
             ("gold", "đặc trưng, điểm,\ncảnh báo, thống kê", RGBColor(0xB8, 0x86, 0x0B))]
    w, gap = 2.5, (WIDTH - 4 * 2.5) / 3
    for index, (name, sub, color) in enumerate(tiers):
        x = LEFT + index * (w + gap)
        box(s, x, TOP, w, 1.2, [[(name, 24, True, WHITE)]] + [[(part, 16, False, WHITE)] for part in sub.split("\n")],
            fill=color, space=0.02)
        if index < 3:
            arrow(s, x + w + 0.08, TOP + 0.6, x + w + gap - 0.08, TOP + 0.6, TEXT, 2.5)
    # Ben trai: so do NameNode va DataNode.
    x0, y0 = LEFT, 3.55
    box(s, x0, y0, 5.2, 3.45, fill=None, line=LINE, dash=True, shape=MSO_SHAPE.RECTANGLE)
    add_text(s, x0 + 0.15, y0 + 0.08, 2.0, 0.4, "HDFS", 18, MUTED, bold=True)
    box(s, x0 + 0.9, y0 + 0.4, 3.4, 0.8, [[("NameNode", 20, True, WHITE)], [("giữ danh mục file", 15, False, WHITE)]],
        fill=NAVY, space=0.02)
    arrow(s, x0 + 2.6, y0 + 1.22, x0 + 2.6, y0 + 1.58, NAVY, 2.25)
    dn = box(s, x0 + 0.45, y0 + 1.6, 4.3, 1.3, fill=TINT, line=BLUE)
    dn.text_frame.text = ""
    add_text(s, x0 + 0.55, y0 + 1.65, 4.1, 0.45, [[("DataNode", 20, True, NAVY), ("  lưu block dữ liệu", 15, False, TEXT)]],
             20, align=PP_ALIGN.CENTER)
    for k in range(5):
        box(s, x0 + 0.85 + k * 0.72, y0 + 2.2, 0.55, 0.5, [[("block", 11, False, WHITE)]], fill=BLUE,
            shape=MSO_SHAPE.RECTANGLE)
    add_text(s, x0, y0 + 2.95, 5.2, 0.45, "replication 1, fsck HEALTHY", 17, GREEN, bold=True, align=PP_ALIGN.CENTER)
    # Ben phai: so do Parquet va pipeline.
    x1 = LEFT + 5.55
    rows = [("5,10 lần", "Parquet nhanh hơn JSONL, cùng một truy vấn"),
            ("6,85 lần", "Parquet nhỏ hơn JSONL, lưu theo cột và nén"),
            ("440 giây", "9 bước pipeline theo lô, đọc ghi thẳng trên HDFS")]
    y = 3.55
    for number, label in rows:
        box(s, x1, y, RIGHT - x1, 1.05, fill=TINT, shape=MSO_SHAPE.RECTANGLE)
        add_text(s, x1 + 0.1, y, 2.0, 1.05, number, 30, BLUE, bold=True, align=PP_ALIGN.CENTER,
                 anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, x1 + 2.15, y, RIGHT - x1 - 2.3, 1.05, label, 18, TEXT, anchor=MSO_ANCHOR.MIDDLE)
        y += 1.2


def slide_lam_sach(prs, layouts):
    s = new_slide(prs, layouts, "Làm sạch dữ liệu có kiểm chứng", "dinh", (
        "Làm sạch nghĩa là kiểm tra từng dòng, thiếu trường, sai định dạng thời gian, giá trị lạ, mã trạng thái ngoài "
        "khoảng, nhãn mâu thuẫn, dòng trùng. Dòng lỗi không bị xóa mà ghi vào khu cách ly _rejected kèm lý do, để còn "
        "truy vết. Log NASA có 1.891.715 dòng, 6 dòng hỏng bị tách ra, 1.891.709 dòng vào silver.\n"
        "Bộ mô phỏng chính sạch hoàn toàn nên chưa chứng minh được bước làm sạch chạy đúng. Em làm thêm một bộ log bẩn "
        "có đáp án, cố ý chèn lỗi và ghi lại đã chèn bao nhiêu dòng mỗi loại. Spark loại đúng 179 dòng, bỏ 29 bản trùng, "
        "chuẩn hóa 29 dòng, so với đáp án khớp 13 trên 13 phép so."))
    add_text(s, LEFT, TOP, 5.5, 0.45, "Kiểm tra từng dòng", 22, NAVY, bold=True)
    checks = ["Thiếu trường", "Sai định dạng thời gian", "Giá trị lạ", "Ngoài miền giá trị", "Nhãn mâu thuẫn",
              "Dòng trùng"]
    for index, name in enumerate(checks):
        col, row = index % 2, index // 2
        box(s, LEFT + col * 2.85, TOP + 0.6 + row * 0.82, 2.75, 0.66, [[(name, 18, False, TEXT)]], fill=TINT,
            line=LINE)
    box(s, LEFT, TOP + 3.2, 5.6, 1.15,
        [[("Dòng lỗi không bị xóa,", 19, True, RED)], [("ghi vào _rejected kèm lý do để truy vết", 18, False, TEXT)]],
        fill=WHITE, line=RED, space=0.05)
    # Ben phai: hai ket qua.
    x, w = LEFT + 6.0, RIGHT - LEFT - 6.0
    add_text(s, x, TOP, w, 0.45, "Log NASA", 22, NAVY, bold=True)
    stat(s, x, TOP + 0.55, 2.55, 1.2, "1.891.715", "dòng đọc vào", NAVY, 28)
    arrow(s, x + 2.62, TOP + 1.15, x + w - 2.62, TOP + 1.15, TEXT, 2.5)
    stat(s, x + w - 2.55, TOP + 0.55, 2.55, 1.2, "1.891.709", "dòng vào silver", GREEN, 28)
    add_text(s, x, TOP + 1.8, w, 0.4, "6 dòng hỏng vào _rejected", 17, RED, align=PP_ALIGN.CENTER)
    add_text(s, x, TOP + 2.4, w, 0.45, "Tập log bẩn có đáp án", 22, NAVY, bold=True)
    cells = [("8.121", "dòng đọc"), ("179", "dòng loại"), ("29", "bản trùng"), ("29", "chuẩn hóa"),
             ("7.913", "vào silver")]
    cw = (w - 4 * 0.1) / 5
    for index, (number, label) in enumerate(cells):
        stat(s, x + index * (cw + 0.1), TOP + 2.95, cw, 1.0, number, label, BLUE, 24, 15,
             shape=MSO_SHAPE.RECTANGLE)
    box(s, x, TOP + 4.15, w, 0.72, [[("Khớp đáp án 13 trên 13 phép so", 22, True, WHITE)]], fill=GREEN)


def slide_dac_trung(prs, layouts):
    s = new_slide(prs, layouts, "Đặc trưng theo cửa sổ 5 phút", "dinh", (
        "Một request riêng lẻ không nói lên điều gì, phải nhìn cả chuỗi hành vi của một IP. Nên Spark gom log theo từng "
        "IP trong từng khung 5 phút, gọi là một cửa sổ, rồi tính 11 đặc trưng, số request, tốc độ request mỗi giây, "
        "số đường dẫn khác nhau, tỷ lệ lỗi 4xx, 5xx, 404, tỷ lệ POST, tỷ lệ đường dẫn chứa mẫu tấn công, tỷ lệ tài "
        "nguyên tĩnh và dung lượng trả về.\n"
        "Ví dụ một IP gửi 40 request trong 5 phút mà phần lớn bị 404 là dấu hiệu dò quét. Kết quả có 238.295 cửa sổ "
        "của log mô phỏng và 358.687 cửa sổ của NASA. Hàm tính đặc trưng dùng chung cho cả nhánh lô và nhánh thời "
        "gian thực."))
    # Minh hoa: request cua mot IP tren truc thoi gian, gom vao tung khung 5 phut.
    add_text(s, LEFT, TOP - 0.05, 4.5, 0.4, "Log của một IP theo thời gian", 17, MUTED, bold=True)
    axis_y, x_start, x_end = TOP + 1.25, LEFT + 0.1, RIGHT - 0.1
    span = (x_end - x_start) / 3
    for k in range(3):
        box(s, x_start + k * span + 0.04, TOP + 0.4, span - 0.08, 1.25, fill=TINT if k != 1 else RGBColor(0xFD, 0xEB, 0xD8),
            line=BLUE if k != 1 else ORANGE, dash=True, shape=MSO_SHAPE.RECTANGLE)
        add_text(s, x_start + k * span, TOP + 0.43, span, 0.4, f"cửa sổ {k + 1}, 5 phút", 16,
                 ORANGE if k == 1 else BLUE, bold=True, align=PP_ALIGN.CENTER)
    arrow(s, x_start, axis_y, x_end + 0.05, axis_y, TEXT, 1.75)
    rng = random.Random(13)
    for k, count in enumerate([5, 22, 6]):
        for _ in range(count):
            cx = x_start + k * span + rng.uniform(0.25, span - 0.25)
            dot(s, cx, axis_y + rng.uniform(-0.12, 0.12), 0.06, ORANGE if k == 1 else BLUE)
    add_text(s, LEFT, TOP + 1.7, WIDTH, 0.45,
             "Mỗi cặp IP và khung 5 phút thành một dòng gồm 11 đặc trưng", 19, TEXT, align=PP_ALIGN.CENTER)
    features = ["Số request", "Tốc độ request mỗi giây", "Số đường dẫn khác nhau", "Tỷ lệ lỗi 4xx",
                "Tỷ lệ lỗi 5xx", "Tỷ lệ lỗi 404", "Tỷ lệ POST", "Tỷ lệ đường dẫn đáng ngờ",
                "Tỷ lệ tài nguyên tĩnh", "Số byte trả về trung bình", "Số byte trả về lớn nhất"]
    cols, cw, ch = 3, 2.72, 0.56
    for index, name in enumerate(features):
        col, row = index % cols, index // cols
        box(s, LEFT + col * (cw + 0.12), TOP + 2.35 + row * (ch + 0.1), cw, ch, [[(name, 16, False, TEXT)]],
            fill=WHITE, line=LINE)
    x = LEFT + cols * (cw + 0.12) + 0.25
    stat(s, x, TOP + 2.35, RIGHT - x, 1.2, "238.295", "cửa sổ log mô phỏng", BLUE, 30)
    stat(s, x, TOP + 3.75, RIGHT - x, 1.2, "358.687", "cửa sổ log NASA", NAVY, 30)


def slide_kmeans(prs, layouts):
    s = new_slide(prs, layouts, "KMeans và CBLOF", "dinh", (
        "Để tìm cửa sổ bất thường, nhóm dùng phân cụm KMeans. KMeans chia các điểm thành k nhóm, mỗi điểm thuộc nhóm có "
        "tâm gần nó nhất. Số nhóm chọn bằng hệ số silhouette, kết quả k bằng 2, một cụm lớn là hành vi phổ biến, một "
        "cụm nhỏ. Đây là học không giám sát, mô hình không cần biết trước đâu là tấn công.\n"
        "Cách chấm điểm gọi là CBLOF, điểm bất thường là khoảng cách từ cửa sổ tới tâm cụm lớn, càng xa càng đáng ngờ. "
        "Ngưỡng là phân vị 99 của điểm trên tập huấn luyện, bằng 7,49, vượt ngưỡng thì cảnh báo. Cách đặt ngưỡng này "
        "không cần nhãn, nên áp được cho log thật.\n"
        "Vì sao đo tới cụm lớn. Vì các cửa sổ tấn công giống nhau tự gom thành cụm nhỏ. Đo tới tâm của chính cụm nhỏ đó "
        "thì chúng trông lại bình thường. Đổi sang đo tới cụm lớn, F1 tăng từ 0,216 lên 0,836."))
    # Minh hoa CBLOF: cum lon, cum nho, vong nguong quanh tam cum lon.
    px, py, pw, ph = LEFT, TOP, 6.5, BOTTOM - TOP - 0.05
    box(s, px, py, pw, ph, fill=RGBColor(0xF7, 0xFA, 0xFD), line=LINE, shape=MSO_SHAPE.RECTANGLE)
    cx, cy, radius = px + 2.3, py + 3.0, 1.55
    ring = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx - radius), Inches(cy - radius), Inches(2 * radius),
                              Inches(2 * radius))
    ring.fill.background()
    ring.line.color.rgb = RED
    ring.line.width = Pt(2)
    ring.line.dash_style = MSO_LINE.DASH
    ring.shadow.inherit = False
    rng = random.Random(7)
    for _ in range(70):
        r, a = abs(rng.gauss(0, 0.5)), rng.uniform(0, 6.283)
        r = min(r, 1.3)
        dot(s, cx + r * math.cos(a), cy + r * math.sin(a), 0.05, BLUE)
    sx, sy = px + 5.0, py + 1.05
    for _ in range(14):
        dot(s, sx + rng.gauss(0, 0.22), sy + rng.gauss(0, 0.16), 0.055, ORANGE)
    centre = s.shapes.add_shape(MSO_SHAPE.CROSS, Inches(cx - 0.14), Inches(cy - 0.14), Inches(0.28), Inches(0.28))
    centre.fill.solid()
    centre.fill.fore_color.rgb = NAVY
    centre.line.fill.background()
    arrow(s, cx + 0.1, cy - 0.1, sx - 0.15, sy + 0.12, NAVY, 2.25)
    box(s, cx - 0.75, cy + 0.22, 1.5, 0.38, [[("tâm cụm lớn", 14, True, NAVY)]], fill=WHITE, line=NAVY)
    add_text(s, px + 4.05, py + 2.0, 2.4, 0.75, ["khoảng cách tới", "tâm cụm lớn"], 15, NAVY, bold=True,
             align=PP_ALIGN.LEFT, space=0.0)
    add_text(s, sx - 1.0, py + 0.2, 2.0, 0.4, "cụm nhỏ", 15, ORANGE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, cx - 1.5, cy + radius + 0.05, 3.0, 0.4, "ngưỡng θ = 7,49", 17, RED, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, px + 0.15, py + 0.12, 3.4, 0.4, "cụm lớn, hành vi phổ biến", 15, BLUE, bold=True)
    # Ben phai: y chinh.
    x = px + pw + 0.35
    add_text(s, x, TOP, RIGHT - x, 3.9, [
        "KMeans chia cửa sổ thành k cụm, k = 2 chọn bằng hệ số silhouette",
        "Học không giám sát, không cần biết trước đâu là tấn công",
        "CBLOF, điểm bất thường là khoảng cách tới tâm cụm lớn",
        "Ngưỡng θ = 7,49 là phân vị 99 trên tập huấn luyện, không cần nhãn",
    ], 20, bullets=True, space=0.5)
    box(s, x, TOP + 4.0, RIGHT - x, 1.0,
        [[("Đo tới cụm lớn thay vì cụm riêng", 18, False, WHITE)], [("F1 tăng từ 0,216 lên 0,836", 22, True, WHITE)]],
        fill=BLUE, space=0.05)


def slide_ket_qua(prs, layouts):
    s = new_slide(prs, layouts, "Kết quả đánh giá trên log mô phỏng", "dinh", (
        "Trên tập test, mô hình bắt 567 trên 568 cửa sổ tấn công, recall 0,998. Precision 0,72, tức cứ 100 cảnh báo "
        "thì khoảng 28 cái báo nhầm. F1 là 0,836. Luật cố định viết tay chỉ được F1 0,538 và chỉ bắt 33,7% cửa sổ DDoS, "
        "vì DDoS dàn request ra nhiều IP nên từng IP không vượt ngưỡng cố định.\n"
        "Chạy trên toàn bộ dữ liệu, mô hình cho 2.069 cảnh báo trên log mô phỏng và 2.423 cảnh báo trên NASA. NASA "
        "không có nhãn nên cảnh báo NASA chỉ là đầu mối để điều tra. Em xin chuyển lại cho bạn Như."))
    metrics = [("0,720", "Precision"), ("0,998", "Recall"), ("0,836", "F1"), ("0,998", "PR AUC")]
    w = (WIDTH - 3 * 0.25) / 4
    for index, (number, label) in enumerate(metrics):
        stat(s, LEFT + index * (w + 0.25), TOP, w, 1.3, number, label, BLUE if label != "F1" else RED, 38, 18)
    # Hang duoi, ba cot: ma tran nham lan, so voi luat, canh bao theo lo.
    y, h = TOP + 1.6, 3.4
    cw = (WIDTH - 2 * 0.3) / 3
    x = LEFT
    add_text(s, x, y, cw, 0.45, "Tập test, 568 cửa sổ tấn công", 18, NAVY, bold=True, align=PP_ALIGN.CENTER)
    for index, (number, label, color) in enumerate([("567", "bắt đúng", GREEN), ("221", "báo nhầm", ORANGE),
                                                     ("1", "bỏ sót", RED)]):
        box(s, x, y + 0.55 + index * 0.95, cw, 0.82, fill=TINT, shape=MSO_SHAPE.RECTANGLE)
        add_text(s, x + 0.1, y + 0.55 + index * 0.95, 1.2, 0.82, number, 28, color, bold=True,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, x + 1.4, y + 0.55 + index * 0.95, cw - 1.5, 0.82, label, 20, TEXT, anchor=MSO_ANCHOR.MIDDLE)
    x = LEFT + cw + 0.3
    add_text(s, x, y, cw, 0.45, "So với luật cố định, theo F1", 18, NAVY, bold=True, align=PP_ALIGN.CENTER)
    bar_max = cw - 0.9
    for index, (label, value, color) in enumerate([("Luật cố định", 0.538, MUTED), ("KMeans và CBLOF", 0.836, BLUE)]):
        by = y + 0.6 + index * 1.05
        add_text(s, x, by, cw, 0.38, label, 17, TEXT)
        box(s, x, by + 0.4, bar_max * value, 0.45, fill=color, shape=MSO_SHAPE.RECTANGLE)
        add_text(s, x + bar_max * value + 0.05, by + 0.38, 0.85, 0.5, f"{value:.3f}".replace(".", ","), 18,
                 color, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    add_text(s, x, y + 2.7, cw, 0.75, ["Luật cố định chỉ bắt", "33,7% cửa sổ DDoS"], 17, RED,
             align=PP_ALIGN.CENTER, space=0.0)
    x = LEFT + 2 * (cw + 0.3)
    add_text(s, x, y, cw, 0.45, "Cảnh báo theo lô", 18, NAVY, bold=True, align=PP_ALIGN.CENTER)
    stat(s, x, y + 0.55, cw, 1.2, "2.069", "cảnh báo log mô phỏng", BLUE, 30)
    stat(s, x, y + 1.9, cw, 1.2, "2.423", "cảnh báo log NASA", NAVY, 30)


def slide_thong_ke(prs, layouts):
    s = new_slide(prs, layouts, "Thống kê lỗi, Elasticsearch và Kibana", "nhu", (
        "Song song với mô hình, nhóm viết một job Spark SQL gồm 7 câu lệnh để thống kê lỗi. Tỷ lệ lỗi của NASA là 0,58%, "
        "log mô phỏng là 9,55% vì có tấn công. Job tính tỷ lệ lỗi từng giờ rồi dùng z score, tức đo một giờ lệch bao "
        "nhiêu lần độ lệch chuẩn so với trung bình. Kết quả tìm ra 9 trên 662 giờ lỗi tăng đột biến, cao nhất là 7 giờ "
        "UTC ngày 24/07/1995, z bằng 6,65. Kết quả được đối chiếu lại bằng DataFrame và RDD, khớp hoàn toàn.\n"
        "HDFS hợp để Spark xử lý khối lớn nhưng không hợp để tìm kiếm nhanh hay vẽ biểu đồ. Nên Spark ghi kết quả sang "
        "Elasticsearch. Elasticsearch lưu mỗi dòng thành một document và đánh chỉ mục từng trường, nên lọc và đếm rất "
        "nhanh. Kibana vẽ dashboard trên Elasticsearch, và có một luật cảnh báo chạy mỗi 30 giây, thấy cảnh báo mới "
        "thì kích hoạt và ghi lịch sử."))
    add_picture(s, FIG / "errors_hourly_nasa.png", LEFT, TOP, 7.4, 3.0)
    x = LEFT + 7.6
    w = RIGHT - x
    stat(s, x, TOP, (w - 0.15) / 2, 1.2, "0,58%", "lỗi NASA", NAVY, 30)
    stat(s, x + (w + 0.15) / 2, TOP, (w - 0.15) / 2, 1.2, "9,55%", "lỗi mô phỏng", RED, 30)
    add_text(s, x, TOP + 1.35, w, 1.7, [
        "9 trên 662 giờ lỗi đột biến",
        "Cao nhất 7 giờ UTC, 24/07/1995",
        "Giờ đó lỗi 3,06%, z = 6,65",
        "Đối chiếu DataFrame, RDD khớp",
    ], 17, bullets=True, space=0.25)
    # Hang duoi: luong HDFS sang Elasticsearch sang Kibana.
    y, h = 5.35, 1.45
    steps = [("HDFS, tầng gold", "Spark SQL, 7 câu thống kê lỗi", NAVY),
             ("Elasticsearch", "chỉ mục từng trường, lọc nhanh", BLUE),
             ("Kibana", "dashboard, luật cảnh báo 30 giây", RED)]
    w = (WIDTH - 2 * 0.7) / 3
    for index, (name, sub, color) in enumerate(steps):
        x = LEFT + index * (w + 0.7)
        box(s, x, y, w, h, [[(name, 22, True, WHITE)], [(sub, 16, False, WHITE)]], fill=color, space=0.1)
        if index < 2:
            arrow(s, x + w + 0.08, y + h / 2, x + w + 0.62, y + h / 2, TEXT, 2.5)


def slide_thoi_gian_thuc(prs, layouts):
    s = new_slide(prs, layouts, "Phát hiện thời gian thực", "nhu", (
        "Nhánh thời gian thực dùng Spark Structured Streaming, xem luồng log như một bảng liên tục được thêm dòng. Cứ "
        "10 giây Spark lấy phần log mới thành một lô nhỏ, tính đặc trưng bằng đúng hàm của nhánh lô, chấm điểm bằng "
        "đúng mô hình KMeans và ngưỡng ở trên, rồi ghi cảnh báo sang Elasticsearch.\n"
        "Khác nhánh lô một chút, khung 5 phút được trượt mỗi 1 phút để cảnh báo cập nhật liên tục. Spark chờ log đến "
        "muộn tối đa 2 phút, gọi là watermark. Spark lưu checkpoint, tức ghi lại đã đọc tới đâu, nên tắt rồi bật lại "
        "vẫn chạy tiếp, và mỗi cảnh báo có mã cố định nên không bị ghi trùng. Bây giờ em xin chuyển sang demo."))
    # Luong hinh chu U: hang tren trai sang phai, mui ten xuong, hang duoi phai sang trai.
    w, h, gap = 3.6, 1.1, (WIDTH - 3 * 3.6) / 2
    top_row = [("Bộ phát log giả lập", MUTED), ("Thư mục nhận log", MUTED), ("Spark Structured Streaming", BLUE)]
    bottom_row = [("Kibana, luật 30 giây", RED), ("Elasticsearch", NAVY), ("Cùng hàm đặc trưng,\ncùng mô hình", BLUE)]
    y1, y2 = TOP, TOP + 1.7
    for index, (name, color) in enumerate(top_row):
        x = LEFT + index * (w + gap)
        box(s, x, y1, w, h, [[(name, 19, True, WHITE)]], fill=color)
        if index < 2:
            arrow(s, x + w + 0.06, y1 + h / 2, x + w + gap - 0.06, y1 + h / 2, TEXT, 2.5)
    arrow(s, RIGHT - w / 2, y1 + h + 0.05, RIGHT - w / 2, y2 - 0.05, TEXT, 2.5)
    for index, (name, color) in enumerate(bottom_row):
        x = LEFT + index * (w + gap)
        box(s, x, y2, w, h, [[(part, 19, True, WHITE)] for part in name.split("\n")], fill=color, space=0.02)
        if index > 0:
            arrow(s, x - 0.06, y2 + h / 2, x - gap + 0.06, y2 + h / 2, TEXT, 2.5)
    params = [("10 giây", "mỗi lô nhỏ"), ("5 phút", "cửa sổ trượt mỗi 1 phút"), ("2 phút", "watermark, chờ log muộn"),
              ("checkpoint", "tắt rồi bật vẫn chạy tiếp")]
    pw = (WIDTH - 3 * 0.25) / 4
    for index, (number, label) in enumerate(params):
        stat(s, LEFT + index * (pw + 0.25), TOP + 3.3, pw, 1.3, number, label, BLUE, 28, 16)
    add_text(s, LEFT, TOP + 4.7, WIDTH, 0.4, "Cảnh báo có mã cố định nên chạy lại không ghi trùng", 18, MUTED,
             align=PP_ALIGN.CENTER)


def slide_ket_luan(prs, layouts):
    s = new_slide(prs, layouts, "Kết luận", "nhom", (
        "Như nói. Tóm lại hệ thống đủ năm phần đề bài. Một, dữ liệu là log máy chủ web, log thật của NASA và log mô "
        "phỏng có nhãn. Hai, lưu trên HDFS theo các tầng bronze, silver, gold, và trên Elasticsearch. Ba, Spark làm "
        "sạch, trích đặc trưng và thống kê lỗi bằng Spark SQL. Bốn, KMeans kết hợp CBLOF phát hiện bất thường, chạy "
        "được cả theo lô và thời gian thực. Năm, dashboard và luật cảnh báo trên Kibana.\n"
        "Định nói. Hệ thống còn hạn chế. Log mô phỏng do nhóm tự viết nên tấn công khá rõ, kết quả thực tế có thể thấp "
        "hơn. Precision mới 0,72. Chạy thử traffic bình thường trên streaming còn báo nhầm 5 cửa sổ trong 3 phút, vì "
        "ngưỡng chọn cho cửa sổ cố định chưa chỉnh cho cửa sổ trượt. Hệ thống mới chạy trên một máy. Hướng tiếp theo "
        "là thử trên log thật có nhãn, chỉnh ngưỡng riêng cho streaming, và dùng Kafka để nhận log từ máy chủ thật. "
        "Nhóm em xin cảm ơn thầy."))
    add_table(s, ["Yêu cầu đề bài", "Thành phần đáp ứng"], [
        ["Dữ liệu log", "Log NASA thật, log mô phỏng có nhãn"],
        ["Lưu trữ", "HDFS bốn tầng và Elasticsearch"],
        ["Xử lý bằng Spark", "Làm sạch, 11 đặc trưng, Spark SQL"],
        ["Phát hiện bất thường", "KMeans và CBLOF, lô và thời gian thực"],
        ["Dashboard, cảnh báo", "Kibana, luật cảnh báo 30 giây"],
    ], LEFT, TOP, 7.0, 3.95, 18, widths=[1.1, 1.85], header_size=19)
    x = LEFT + 7.3
    w = RIGHT - x
    add_text(s, x, TOP - 0.05, w, 0.4, "Hạn chế", 19, RED, bold=True)
    add_text(s, x, TOP + 0.38, w, 1.6, [
        "Log mô phỏng tự viết, tấn công khá rõ",
        "Precision 0,72, streaming còn báo nhầm",
        "Mới chạy trên một máy",
    ], 17, bullets=True, space=0.3)
    add_text(s, x, TOP + 2.0, w, 0.4, "Hướng phát triển", 19, GREEN, bold=True)
    add_text(s, x, TOP + 2.43, w, 1.6, [
        "Thử trên log thật có nhãn",
        "Chỉnh ngưỡng riêng cho streaming",
        "Dùng Kafka nhận log từ máy chủ thật",
    ], 17, bullets=True, space=0.3)
    box(s, LEFT, TOP + 4.2, WIDTH, 0.8, [[("NHÓM EM XIN CẢM ƠN THẦY", 26, True, WHITE)]], fill=BLUE)


# ---------------------------------------------------------------------------
# Font cua theme va mau
# ---------------------------------------------------------------------------

def use_times_everywhere(prs) -> None:
    """Doi font chu de (major, minor) va font viet cung trong master, layout sang Times New Roman."""
    master = prs.slide_master
    themes = [master.part.part_related_by(RT.THEME)]
    # Theme cua trang ghi chu cung doi, de ghi chu nguoi noi cung la Times New Roman.
    themes.append(prs.notes_master.part.part_related_by(RT.THEME))
    for theme in themes:
        xml = theme.blob.decode("utf-8")
        xml = re.sub(r'(<a:(?:majorFont|minorFont)>\s*<a:latin typeface=")[^"]*("[^/]*/>)',
                     lambda m: m.group(1) + FONT + '"/>', xml)
        # Mau dat rieng font cho chu Viet (script="Viet") la Arial, chu tieng Viet ke thua se lay font nay.
        xml = re.sub(r'<a:font script="Viet" typeface="[^"]*"/>', f'<a:font script="Viet" typeface="{FONT}"/>', xml)
        if hasattr(theme, "_element"):
            # Theme ghi chu do python-pptx tao la XmlPart: blob sinh lai tu cay XML, khong doc _blob.
            theme._element = parse_xml(xml.encode("utf-8"))
        else:
            theme._blob = xml.encode("utf-8")
    elements = [master._element, prs.notes_master._element] + [layout._element for layout in master.slide_layouts]
    elements += [slide._element for slide in prs.slides]
    for part_el in elements:
        for el in part_el.iter(qn("a:latin"), qn("a:ea"), qn("a:cs"), qn("a:buFont")):
            if not el.get("typeface", "+").startswith("+"):
                el.set("typeface", FONT)
                for attr in ("panose", "pitchFamily", "charset"):
                    el.attrib.pop(attr, None)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--template", default=str(SUBMIT / "vie_16x9_slide-nhan-dien-huit.pptx"))
    parser.add_argument("--out", default=str(SUBMIT / "Slide_Nhom.pptx"))
    args = parser.parse_args()
    prs = Presentation(args.template)
    # Bo cac slide minh hoa cua mau, chi giu trang bia (slide 1).
    id_list = prs.slides._sldIdLst
    for sld_id in list(id_list)[1:]:
        prs.part.drop_rel(sld_id.rId)
        id_list.remove(sld_id)
    layouts = {layout.name: layout for layout in prs.slide_layouts}
    fill_cover(prs.slides[0])
    for build in (slide_bai_toan, slide_tan_cong, slide_nguon, slide_lo_va_thuc, slide_kien_truc, slide_hdfs,
                  slide_lam_sach, slide_dac_trung, slide_kmeans, slide_ket_qua, slide_thong_ke,
                  slide_thoi_gian_thuc, slide_ket_luan):
        build(prs, layouts)
    use_times_everywhere(prs)
    prs.core_properties.title = "Phân tích dữ liệu nhật ký hệ thống để phát hiện bất thường"
    prs.core_properties.author = "Nguyễn Xuân Định, Hồ Ngọc Phương Như"
    prs.save(args.out)
    print(f"SLIDE HUIT OK: {len(prs.slides)} slide -> {args.out}")


if __name__ == "__main__":
    main()
