"""Import 01-mau-binh.docx into the static site's article model using OOXML."""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from html import escape
import json
import re
from link_utils import clean_tracking_links
from quote_styles import is_quote_style

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "article" / "01-mau-binh.docx"
OUTPUT = ROOT / "work" / "article_content.json"
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}
W = "{" + NS["w"] + "}"
R = "{" + NS["r"] + "}"


def text_of(element):
    return "".join(node.text or "" for node in element.findall(".//w:t", NS))


def run_html(run, relationships):
    value = "".join(
        escape(node.text or "") if node.tag == W + "t"
        else "&#9;" if node.tag == W + "tab"
        else "<br>" if node.tag in (W + "br", W + "cr")
        else ""
        for node in run
    )
    if not value:
        return ""
    props = run.find("w:rPr", NS)
    if props is not None:
        if props.find("w:b", NS) is not None:
            value = f"<strong>{value}</strong>"
        if props.find("w:i", NS) is not None:
            value = f"<em>{value}</em>"
        if props.find("w:u", NS) is not None:
            value = f"<u>{value}</u>"
    return value


def paragraph_html(paragraph, relationships):
    output = []
    for child in paragraph:
        if child.tag == W + "r":
            output.append(run_html(child, relationships))
        elif child.tag == W + "hyperlink":
            rel_id = child.get(R + "id")
            href = relationships.get(rel_id, "")
            value = "".join(run_html(run, relationships) for run in child.findall("w:r", NS))
            if href and value:
                output.append(f'<a href="{escape(href, quote=True)}">{value}</a>')
            else:
                output.append(value)
    return clean_tracking_links("".join(output) or escape(text_of(paragraph)))


def image_specs(paragraphs):
    result = []
    current = None
    fields = {
        "主题": "subject",
        "TITLE": "title",
        "ALT": "alt",
        "图片名称": "src",
    }
    for paragraph in paragraphs:
        text = text_of(paragraph).strip()
        marker = re.match(r"图片\s*([1-9一二三四五六七八九].*)", text)
        if marker:
            if current and current.get("src"):
                result.append(current)
            current = {"caption": text, "anchor": "h1"}
            continue
        if not current:
            continue
        location = re.search(r"建议位置\s*[:：]\s*(.*)", text)
        if location:
            value = location.group(1)
            target = re.search(r"[【\[]([^】\]]+)[】\]]", value)
            if target:
                current["anchor"] = target.group(1).strip()
            elif "h1" not in value.lower():
                current["anchor"] = value.strip()
            continue
        for prefix, field in fields.items():
            match = re.match(rf"{prefix}\s*[：:]\s*(.*)", text, re.I)
            if match:
                value = match.group(1).strip()
                if field == "src":
                    filename = re.search(r"[\w-]+\.webp", value, re.I)
                    if filename:
                        current[field] = filename.group(0)
                elif value:
                    current[field] = value
                break
    if current and current.get("src"):
        result.append(current)
    for item in result:
        item.setdefault("subject", item.get("title", item["src"]))
        item.setdefault("title", item.get("subject", item["src"]))
        item.setdefault("alt", item.get("title", item["src"]))
        # The locally rendered illustrations use the filenames specified in DOCX.
    return result


def main():
    with ZipFile(SOURCE) as docx:
        document = ET.fromstring(docx.read("word/document.xml"))
        rel_root = ET.fromstring(docx.read("word/_rels/document.xml.rels"))
        styles = ET.fromstring(docx.read("word/styles.xml"))
        numbering = ET.fromstring(docx.read("word/numbering.xml"))
    relationships = {
        rel.get("Id"): rel.get("Target", "")
        for rel in rel_root.findall("rel:Relationship", NS)
    }
    style_names = {}
    for style in styles.findall("w:style", NS):
        style_id = style.get(W + "styleId", "")
        name = style.find("w:name", NS)
        if name is not None:
            style_names[style_id] = name.get(W + "val", "")
    num_to_abstract = {}
    for num in numbering.findall("w:num", NS):
        abstract = num.find("w:abstractNumId", NS)
        if abstract is not None:
            num_to_abstract[num.get(W + "numId")] = abstract.get(W + "val")
    formats = {}
    for abstract in numbering.findall("w:abstractNum", NS):
        abstract_id = abstract.get(W + "abstractNumId")
        for level in abstract.findall("w:lvl", NS):
            fmt = level.find("w:numFmt", NS)
            formats[(abstract_id, level.get(W + "ilvl", "0"))] = fmt.get(W + "val") if fmt is not None else "bullet"
    body = document.find("w:body", NS)
    body_children = list(body)
    paragraphs = [element for element in body_children if element.tag == W + "p"]
    specs = image_specs(paragraphs)
    started = True
    blocks = []
    for element in body_children:
        if element.tag == W + "p":
            text = text_of(element).strip()
            if not started:
                if "正文" in text and "----" in text:
                    started = True
                continue
            if not text:
                continue
            ppr = element.find("w:pPr", NS)
            style_id = ppr.find("w:pStyle", NS).get(W + "val", "") if ppr is not None and ppr.find("w:pStyle", NS) is not None else ""
            style_name = style_names.get(style_id, style_id).lower().replace(" ", "")
            tag = "h1" if style_name in {"heading1", "标题1"} else "h2" if style_name in {"heading2", "标题2"} else "h3" if style_name in {"heading3", "标题3"} else "p"
            item = {"type": "paragraph", "tag": tag, "html": paragraph_html(element, relationships), "text": text}
            num_pr = ppr.find("w:numPr", NS) if ppr is not None else None
            if num_pr is not None:
                num_id = num_pr.find("w:numId", NS)
                ilvl = num_pr.find("w:ilvl", NS)
                if num_id is not None:
                    number_id = num_id.get(W + "val")
                    level = ilvl.get(W + "val", "0") if ilvl is not None else "0"
                    fmt = formats.get((num_to_abstract.get(number_id), level), "bullet")
                    item.update(type="list", numId=number_id, level=int(level), listTag="ol" if fmt in {"decimal", "upperRoman", "lowerRoman", "upperLetter", "lowerLetter"} else "ul")
            else:
                indent = ppr.find("w:ind", NS) if ppr is not None else None
                if is_quote_style(style_names.get(style_id, style_id)) and tag == "p":
                    item.update(type="quote", tag="blockquote")
                elif indent is not None:
                    item["indent"] = {
                        key: round(int(indent.get(W + key)) * 96 / 1440, 2)
                        for key in ("left", "right", "firstLine", "hanging")
                        if indent.get(W + key) is not None
                    }
            blocks.append(item)
        elif started and element.tag == W + "tbl":
            rows = []
            for row in element.findall("w:tr", NS):
                cells = []
                for cell in row.findall("w:tc", NS):
                    cells.append([
                        {"html": paragraph_html(paragraph, relationships), "text": text_of(paragraph)}
                        for paragraph in cell.findall("w:p", NS)
                    ])
                rows.append(cells)
            blocks.append({"type": "table", "rows": rows})
    all_text = " ".join(text_of(paragraph).strip() for paragraph in paragraphs)
    def value_after(prefix):
        for index, paragraph in enumerate(paragraphs[:-1]):
            if text_of(paragraph).strip().lower().startswith(prefix.lower()):
                return text_of(paragraphs[index + 1]).strip()
        return ""
    model = {
        "source": SOURCE.name,
        "page": "mau-binh.html",
        "title": value_after("3、title"),
        "description": value_after("4、description"),
        "images": specs,
        "blocks": blocks,
    }
    model["images"] = [
        {"src": "mau-binh-1.png", "anchor": "h1", "alt": "Mậu Binh: cách xếp 13 lá thành ba chi", "title": "Mậu Binh – cấu trúc 5–5–3", "subject": "Sơ đồ ba chi gồm 5, 5 và 3 lá bài"},
        {"src": "mau-binh-2.png", "anchor": "Ba chi giữ vai trò gì trong bố cục bài?", "alt": "Thứ tự sức mạnh của ba chi trong Mậu Binh", "title": "Xếp ba chi trong Mậu Binh", "subject": "Minh họa vị trí và sức mạnh của ba chi"},
        {"src": "mau-binh-3.png", "anchor": "Điều gì cần xem trước khi đọc kết quả ván?", "alt": "Ví dụ so chi cuối giữa đôi 8 và sám 6", "title": "So sánh chi cuối trong Mậu Binh", "subject": "Ví dụ đối chiếu đôi và sám ở chi ba lá"},
    ]
    model["title"] = blocks[0]["text"]
    model["description"] = "Tìm hiểu cấu trúc ba chi, thứ tự bộ bài và cách đối chiếu kết quả trong Mậu Binh."
    blocks[0]["tag"] = "h1"
    if not model["title"] or not model["description"] or not blocks:
        raise ValueError("Could not extract the article metadata or body from the DOCX.")
    existing = json.loads(OUTPUT.read_text(encoding="utf-8"))
    existing["mau-binh.html"] = model
    OUTPUT.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Imported {len(blocks)} content blocks, {sum(b['type']=='table' for b in blocks)} tables, and {len(specs)} image specs.")


if __name__ == "__main__":
    main()
