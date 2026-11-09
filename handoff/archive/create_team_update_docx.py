from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(r"C:\Users\Ju Hwanhee\OneDrive\문서\ChatGPT\캡스톤")
OUT = ROOT / "캡스톤_모델_및_데이터_진행상황_팀공유.docx"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=100, start=120, bottom=100, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color="D9D9D9", size="6"):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = f"w:{edge}"
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_font(run, name="Malgun Gothic", size=10.5, bold=False, color="000000"):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)


def add_text(p, text, bold=False, size=10.5, color="000000"):
    r = p.add_run(text)
    set_font(r, size=size, bold=bold, color=color)
    return r


def style_paragraph(p, space_after=6, line=1.15):
    fmt = p.paragraph_format
    fmt.space_after = Pt(space_after)
    fmt.line_spacing = line


def add_bullet(doc, text, level=0):
    p = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
    style_paragraph(p, space_after=3, line=1.1)
    add_text(p, text)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(13 if level == 1 else 9)
    p.paragraph_format.space_after = Pt(5)
    add_text(p, text, bold=True, size=14 if level == 1 else 11.5)
    return p


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    header = table.rows[0]
    set_repeat_table_header(header)
    for idx, label in enumerate(headers):
        cell = header.cells[idx]
        set_cell_shading(cell, "1F4E79")
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        style_paragraph(p, space_after=0, line=1.0)
        add_text(p, label, bold=True, size=9.5, color="FFFFFF")
        if widths:
            cell.width = Inches(widths[idx])
    for ridx, row in enumerate(rows):
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cell = cells[idx]
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if ridx % 2 == 1:
                set_cell_shading(cell, "F4F7FA")
            if widths:
                cell.width = Inches(widths[idx])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if idx == 0 or len(str(value)) > 35 else WD_ALIGN_PARAGRAPH.CENTER
            style_paragraph(p, space_after=0, line=1.05)
            add_text(p, str(value), size=9.3)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_code_line(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(text)
    set_font(r, name="Consolas", size=9.5, color="1F4E79")
    return p


doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.7)
section.bottom_margin = Inches(0.65)
section.left_margin = Inches(0.8)
section.right_margin = Inches(0.8)

styles = doc.styles
styles["Normal"].font.name = "Malgun Gothic"
styles["Normal"]._element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
styles["Normal"].font.size = Pt(10.5)
for style_name in ("Title", "Heading 1", "Heading 2"):
    styles[style_name].font.name = "Malgun Gothic"
    styles[style_name]._element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
    styles[style_name].font.color.rgb = RGBColor(0, 0, 0)

title = doc.add_paragraph(style="Title")
title.paragraph_format.space_after = Pt(5)
add_text(title, "캡스톤 음향 분류 모델과 데이터 수집 진행 상황", bold=True, size=22)

sub = doc.add_paragraph()
sub.paragraph_format.space_after = Pt(16)
add_text(sub, "팀 공유용 업데이트 · 2026년 10월 1일", size=10.5, color="5B6573")

p = doc.add_paragraph()
style_paragraph(p, space_after=10, line=1.2)
add_text(p, "이번 업데이트에서는 모델 선정 방향, 단계별 개발 계획, 최종 송신부 구조, 그리고 현재까지의 음향 데이터 수집·라벨링 상태를 공유합니다. 현재는 YAMNet으로 문제의 분리 가능성을 먼저 확인하고, 이후 DS-CNN을 비교·경량화하여 ESP32급 MCU 탑재 가능성을 검토하는 흐름을 추천합니다.")

add_heading(doc, "모델 선정 방향", 1)
p = doc.add_paragraph()
style_paragraph(p)
add_text(p, "현재 검토 결과, 개발 초기에는 Google YAMNet을 baseline과 feature extractor로 활용하는 방안을 추천합니다. YAMNet은 다양한 소리로 사전 학습되어 있어 우리가 수집한 초인종·화재경보·생활소음이 실제로 구분 가능한 문제인지 빠르게 확인하기에 적합합니다. YAMNet에서 1024차원 embedding을 추출하고 작은 classifier를 붙이면 초기 실험을 빠르게 구성할 수 있습니다.")
p = doc.add_paragraph()
style_paragraph(p)
add_text(p, "최종 모델로는 경량화된 DS-CNN 계열 CNN을 우선 추천합니다. DS-CNN은 소수 클래스의 음향 분류와 제한된 메모리·연산 능력을 가진 microcontroller의 always-on 인식을 목표로 연구된 구조이므로, ESP32-S3와 같은 MCU에서 실시간으로 동작해야 하는 이번 제품의 조건에 더 잘 맞을 가능성이 있습니다. 다만 YAMNet 결과와 실제 MCU 측정 결과를 비교한 뒤 최종 구조를 확정합니다.")

add_table(doc, ["구분", "이번 프로젝트에서의 역할", "확인할 내용"], [
    ["Google YAMNet", "초기 baseline 및 1024-D embedding 추출", "데이터가 구분 가능한지, 초기 성능 수준"],
    ["DS-CNN 계열 CNN", "최종 후보 경량 모델", "정확도, F1, 모델 크기, 추론시간, 메모리"],
], widths=[1.45, 2.55, 2.75])

add_heading(doc, "단계별 개발 계획", 1)
add_heading(doc, "1단계 YAMNet baseline", 2)
add_code_line(doc, "INMP441 → 16 kHz audio → YAMNet → 1024-D embedding → 작은 classifier")
p = doc.add_paragraph()
style_paragraph(p)
add_text(p, "우선 수집한 데이터가 초인종, 화재경보, 생활소음으로 실제 구분 가능한지 확인합니다. 이 단계에서는 최종 MCU 탑재보다 데이터의 난이도와 baseline 성능을 파악하는 데 중점을 둡니다.")

add_heading(doc, "2단계 DS-CNN 개발", 2)
add_code_line(doc, "INMP441 → audio → log-Mel spectrogram 또는 MFCC → DS-CNN → Doorbell / Fire alarm / Background")
p = doc.add_paragraph()
style_paragraph(p)
add_text(p, "YAMNet baseline과 같은 데이터셋으로 DS-CNN을 학습하고, 두 모델을 Accuracy와 F1뿐 아니라 화재경보 recall, 미검출률, 모델 크기, 추론시간, 메모리 사용량으로 비교합니다.")

add_heading(doc, "3단계 최종 MCU 탑재", 2)
p = doc.add_paragraph()
style_paragraph(p)
add_text(p, "DS-CNN에 INT8 quantization 등 경량화 기법을 적용한 뒤 ESP32-S3급 MCU에서 실시간 추론을 수행합니다. PC에서의 성능과 실제 기기에서의 추론시간·메모리 사용량을 별도로 확인합니다.")

add_heading(doc, "최종 송신부 구조 제안", 1)
add_code_line(doc, "INMP441 → ESP32급 MCU → log-Mel/MFCC → INT8 DS-CNN → 소리 class + confidence → Wi-Fi → 리시버")
p = doc.add_paragraph()
style_paragraph(p)
add_text(p, "송신부는 마이크 입력에서 특징을 계산하고 DS-CNN으로 doorbell, fire_alarm, other를 분류합니다. 추론 결과는 소리 클래스와 confidence로 구성하여 Wi-Fi를 통해 수신부로 전달합니다. Wi-Fi 연결 방식은 일반 Wi-Fi와 ESP-NOW를 비교한 뒤 확정할 수 있습니다.")

add_heading(doc, "음향 데이터 수집과 라벨링 진행 상황", 1)
p = doc.add_paragraph()
style_paragraph(p)
add_text(p, "현재 기본 라벨은 세 가지입니다. 초인종은 doorbell, 화재·연기 경보기는 fire_alarm, 그 밖의 생활소음과 혼동음은 other로 기록합니다. 타깃과 다른 소리가 함께 들리면 타깃 라벨을 유지하고 overlap=true로 표시하며, 소리 종류는 confuser_tags에 추가합니다.")

add_table(doc, ["구분", "수량", "현재 상태"], [
    ["국내 초인종 MP3", "15개", "doorbell, ko_target, 초기 라벨·청취 검토 필요"],
    ["국내 화재경보기 MP3", "17개", "fire_alarm, ko_target, 초기 라벨·청취 검토 필요"],
    ["ESC-50 환경음", "2,000개", "other 보강용, general 도메인"],
    ["BigSoundBank 샘플", "2개", "해외 일반 보강용, general 도메인"],
    ["공유마당 초인종 효과음", "1개", "국내형 효과음, 실제 가정 녹음과 구분"],
], widths=[1.8, 0.8, 4.15])

add_heading(doc, "국내 데이터와 일반 데이터의 구분", 2)
p = doc.add_paragraph()
style_paragraph(p)
add_text(p, "사건 라벨은 국내·해외 여부와 분리해 유지하고, 국내 적합성은 target_domain으로 관리합니다.")
add_bullet(doc, "ko_target: 국내 사용 환경을 반영한 자료")
add_bullet(doc, "ko_style_effect: 국내형 효과음이지만 실제 가정 녹음은 아닌 자료")
add_bullet(doc, "general: 해외 또는 일반 환경음")
add_bullet(doc, "unknown: 출처 지역이나 환경 확인이 필요한 자료")

p = doc.add_paragraph()
style_paragraph(p)
add_text(p, "현재 국내 MP3 32개는 다운로드 폴더에서 프로젝트의 data/raw/private/doorbell과 data/raw/private/fire_alarm으로 복사했습니다. 파일은 로컬 전용으로 보관되며, manifest.csv와 source_registry.csv에 기록되어 있습니다. 모든 새 파일은 split=unassigned 상태입니다.")

add_heading(doc, "현재 데이터의 한계", 1)
add_bullet(doc, "국내 MP3 32개는 초기 fine-tuning을 시작할 수 있는 규모이지만, 서로 다른 가정·기기·환경으로 일반화되는 성능을 확정하기에는 부족합니다.")
add_bullet(doc, "국내 other 생활소음이 아직 부족합니다. 해외 환경음은 학습 보강에 사용할 수 있지만 국내 가정의 시간당 오경보를 대신 검증할 수는 없습니다.")
add_bullet(doc, "국내 MP3는 파일명 기준의 초기 라벨입니다. 실제 타깃 구간, 배경음 겹침, 원본 영상 그룹, sample rate와 channel 수를 학습 전에 확인해야 합니다.")
add_bullet(doc, "같은 YouTube 영상에서 잘라낸 파일은 split_group_id를 하나로 묶어 학습·검증·시험 세트에 나뉘지 않게 해야 합니다.")

add_heading(doc, "국내 도메인 우선 학습 제안", 1)
p = doc.add_paragraph()
style_paragraph(p)
add_text(p, "국내 데이터에 더 높은 학습 비중을 주는 것은 가능합니다. 일반 데이터로 넓은 음향 표현을 학습한 뒤 국내 데이터로 fine-tuning하거나, 학습 배치에서 국내 표본을 더 자주 추출하는 방법을 비교할 수 있습니다. 국내 데이터 가중치는 우선 1배, 2배, 4배를 실험 후보로 두고, 독립된 국내 그룹에서 선택합니다.")
p = doc.add_paragraph()
style_paragraph(p)
add_text(p, "가중치를 높인다고 국내 정확도가 자동으로 좋아지는 것은 아닙니다. 특정 유튜브 음원의 특징에 과적합할 수 있으므로, 같은 원본에서 잘라낸 구간을 분리하고 국내 화재경보 recall, 이벤트 미검출률, other 시간당 오경보를 함께 비교해야 합니다.")

add_heading(doc, "다음 작업", 1)
for item in [
    "국내 MP3를 청취하여 실제 유효 구간, 겹침 여부, 세부 confuser_tags를 확인합니다.",
    "YouTube별 URL, 제목, 업로더, 구체적인 라이선스명을 source_registry.csv에 보충합니다.",
    "MP3를 16 kHz mono PCM으로 변환하고 파일별 형식 정보를 확정합니다.",
    "YAMNet embedding baseline을 학습한 뒤 Accuracy, F1, confusion matrix를 확인합니다.",
    "같은 데이터로 DS-CNN을 학습하고 국내 데이터 가중치 1배·2배·4배를 비교합니다.",
    "INT8 DS-CNN을 ESP32-S3에 올려 추론시간과 메모리 사용량을 측정합니다.",
]:
    add_bullet(doc, item)

add_heading(doc, "관련 작업 파일", 1)
for item in [
    "DATASET_PLAN.md: 수집·라벨·분할·평가 원칙",
    "data/metadata/manifest.csv: 파일별 라벨과 환경 메타데이터",
    "data/metadata/source_registry.csv: 출처와 라이선스 기록",
    "data/raw/private/: 로컬 전용 원본 오디오",
]:
    add_bullet(doc, item)

footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
add_text(footer, "캡스톤 프로젝트 팀 공유 자료", size=8.5, color="7A7A7A")

doc.core_properties.title = "캡스톤 음향 분류 모델과 데이터 수집 진행 상황"
doc.core_properties.subject = "YAMNet baseline, DS-CNN 추천 방향, 음향 데이터 수집 및 라벨링 업데이트"
doc.core_properties.author = "캡스톤 프로젝트 팀"
doc.core_properties.comments = "팀 공유용 업데이트"
doc.save(OUT)
print(OUT)
