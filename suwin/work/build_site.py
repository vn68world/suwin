from pathlib import Path
from html import escape
import json
import re
from urllib.parse import urlparse
from link_utils import clean_tracking_links
from image_sizes import webp_size

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://sunwingame.co.com/"
PAGES = [
    ("index.html", "SUNWIN – Khám phá trò chơi trực tuyến và hướng dẫn an toàn", "Tìm hiểu SUNWIN qua hướng dẫn trò chơi, thông tin minh bạch và nguyên tắc giải trí có trách nhiệm.", "SUNWIN", "Tổng quan về SUNWIN"),
    ("game-bai.html", "Game bài SUNWIN – Tổng quan luật chơi và trải nghiệm", "Khám phá các trò chơi bài trên SUNWIN, cách đọc luật, chuẩn bị phiên chơi và giữ trải nghiệm giải trí cân bằng.", "GAME BÀI", "Tìm hiểu game bài"),
    ("no-hu.html", "Nổ hũ SUNWIN – Hướng dẫn tính năng và cách chơi có trách nhiệm", "Thông tin tổng quan về trò chơi nổ hũ, biểu tượng, vòng chơi và các lưu ý an toàn trên SUNWIN.", "NỔ HŨ", "Tìm hiểu trò chơi nổ hũ"),
    ("ban-ca.html", "Bắn cá SUNWIN – Hướng dẫn giao diện và mẹo quản lý phiên", "Tìm hiểu giao diện bắn cá, cách đọc thông tin trò chơi và thiết lập giới hạn thời gian giải trí.", "BẮN CÁ", "Tìm hiểu trò chơi bắn cá"),
    ("tai-xiu.html", "Tài Xỉu SUNWIN – Quy tắc cơ bản và lưu ý giải trí an toàn", "Giải thích khái niệm Tài Xỉu ở mức tổng quan, cách đọc giao diện và chơi có trách nhiệm.", "TÀI XỈU", "Tìm hiểu Tài Xỉu"),
    ("xoc-dia.html", "Xóc Đĩa SUNWIN – Thông tin trò chơi và nguyên tắc an toàn", "Tìm hiểu cách tiếp cận giao diện Xóc Đĩa, đọc quy tắc và chủ động giới hạn thời gian giải trí.", "XÓC ĐĨA", "Tìm hiểu Xóc Đĩa"),
    ("huong-dan.html", "Hướng dẫn SUNWIN – Bắt đầu, bảo mật tài khoản và hỗ trợ", "Hướng dẫn tổng quan để đọc thông tin, bảo vệ dữ liệu cá nhân và sử dụng các trang SUNWIN an toàn.", "HƯỚNG DẪN", "Hướng dẫn sử dụng"),
    ("gioi-thieu.html", "Giới thiệu SUNWIN – Mục tiêu nội dung và thông tin minh bạch", "Giới thiệu cấu trúc website SUNWIN, định hướng nội dung và các giới hạn của trang demo này.", "GIỚI THIỆU", "Về website SUNWIN"),
    ("lien-he.html", "Liên hệ SUNWIN – Kênh thông tin và địa chỉ mẫu", "Thông tin liên hệ minh họa của website SUNWIN. Các trường liên hệ đều là dữ liệu demo cần thay trước khi xuất bản.", "LIÊN HỆ", "Thông tin liên hệ"),
    ("chinh-sach-bao-mat.html", "Chính sách bảo mật SUNWIN – Dữ liệu, quyền riêng tư và demo", "Chính sách mẫu giải thích cách website demo xử lý dữ liệu và những nội dung cần hoàn thiện trước khi vận hành.", "CHÍNH SÁCH BẢO MẬT", "Quyền riêng tư và dữ liệu"),
    ("choi-co-trach-nhiem.html", "Chơi có trách nhiệm – Giới hạn và an toàn cùng SUNWIN", "Các nguyên tắc giải trí có trách nhiệm, nhận biết dấu hiệu mất kiểm soát và tìm kiếm hỗ trợ phù hợp.", "CHƠI CÓ TRÁCH NHIỆM", "Giải trí có trách nhiệm"),
    ("dieu-khoan-dieu-kien.html", "Điều khoản và điều kiện SUNWIN – Bản mẫu website", "Điều khoản mẫu cho website demo SUNWIN, gồm phạm vi sử dụng, trách nhiệm và lưu ý pháp lý.", "ĐIỀU KHOẢN & ĐIỀU KIỆN", "Điều khoản sử dụng"),
    ("tai-sunwin.html", "Tải Sunwin an toàn trên Android, iOS và PC: kiểm tra nguồn tải", "Tải Sunwin trên Android, iOS và PC? Xem cách nhận biết nguồn chính thức, lưu ý khi cài đặt, xử lý lỗi thường gặp và bảo vệ tài khoản trước khi sử dụng.", "TẢI SUNWIN", "Tải Sunwin trên Android, iOS và PC: hướng dẫn và lưu ý an toàn"),
    ("bai-lieng.html", "Bài Liêng: Hiểu Luật, Nhận Biết Bộ Mạnh Và Cách Tính Điểm", "Tìm hiểu luật Bài Liêng, cách nhận biết Sáp, Liêng, Ảnh, Điểm và so sánh các bộ bài. Xem ví dụ tính điểm dễ hiểu, đối chiếu quy tắc từng phiên bản cụ thể!", "BÀI LIÊNG", "Bài Liêng: Luật Chơi, Thứ Tự Bộ Bài Và Cách So Điểm Chuẩn Xác"),
    ("tien-len-mien-nam.html", "Tiến Lên Miền Nam: Cách Đánh, Ghép Bộ Và Chặt Heo Đúng Luật", "Tiến Lên Miền Nam có những bộ bài nào, so sánh ra sao và khi nào chặt Heo? Xem luật chơi, cách đánh theo lượt cùng những trường hợp đặc biệt thường gặp.", "TIẾN LÊN MIỀN NAM", "Tiến Lên Miền Nam: Luật Chơi, Cách Đánh Và Quy Tắc Các Bộ Bài"),
]
PAGES.append(("mau-binh.html", "Mậu Binh", "Tìm hiểu cấu trúc ba chi và quy tắc Mậu Binh.", "MẬU BINH", "Mậu Binh"))
NAV = [(row[0], row[3]) for row in PAGES[:7]]
FOOT = [(row[0], row[3]) for row in PAGES[7:12]]
BLOG_PAGES = {"mau-binh.html", "tai-sunwin.html", "tien-len-mien-nam.html", "bai-lieng.html"}
BLOG_PARENT_LABELS = {
    "mau-binh.html": "Game Bài SUNWIN",
    "tai-sunwin.html": "SUNWIN",
    "tien-len-mien-nam.html": "Game Bài SUNWIN",
    "bai-lieng.html": "Game Bài SUNWIN",
}
UPDATED = {
    "mau-binh.html": "2026-12-31",
    "index.html": "2026-04-24",
    "game-bai.html": "2026-05-05",
    "no-hu.html": "2026-05-29",
    "ban-ca.html": "2026-07-21",
    "tai-xiu.html": "2026-08-12",
    "xoc-dia.html": "2026-09-01",
    "huong-dan.html": "2026-12-17",
    "gioi-thieu.html": "2026-10-02",
    "lien-he.html": "2026-10-30",
    "chinh-sach-bao-mat.html": "2026-11-12",
    "choi-co-trach-nhiem.html": "2026-07-31",
    "dieu-khoan-dieu-kien.html": "2026-06-19",
    "tai-sunwin.html": "2026-12-02",
    "tien-len-mien-nam.html": "2026-12-17",
    "bai-lieng.html": "2026-12-17",
}

def site_path(file):
    return "/" if file == "index.html" else "/" + file.removesuffix(".html")

def link(file, label):
    return f'<a href="{escape(site_path(file))}">{escape(label)}</a>'

def heading_id(text):
    return "section-" + re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")

def nofollow_external(html):
    def update(match):
        tag=match.group(0)
        href=re.search(r'\bhref="([^"]+)"',tag,re.I)
        if not href: return tag
        host=(urlparse(href.group(1)).hostname or '').lower()
        if not host or host=='sunwingame.co.com' or host.endswith('.sunwingame.co.com'):
            return tag
        rel=re.search(r'\brel="([^"]*)"',tag,re.I)
        values=set(rel.group(1).lower().split()) if rel else set()
        values.update({'nofollow','noopener','noreferrer'})
        value=' '.join(sorted(values))
        if rel: return tag[:rel.start(1)]+value+tag[rel.end(1):]
        return tag[:-1]+f' rel="{value}">'
    return re.sub(r'<a\b[^>]*>',update,html,flags=re.I)

ARTICLE_DATA = json.loads((Path(__file__).parent / "article_content.json").read_text(encoding="utf-8"))
QUOTE_OVERRIDES = {
    page: set(texts)
    for page, texts in json.loads(
        (Path(__file__).parent / "legacy_quote_overrides.json").read_text(encoding="utf-8")
    ).items()
}

def find_faq_pairs(blocks):
    pairs={}
    for index, block in enumerate(blocks):
        if block.get('tag')!='h2' or not re.search(r'câu hỏi thường gặp|\bfaq\b',block.get('text',''),re.I):
            continue
        end=next((j for j in range(index+1,len(blocks)) if blocks[j].get('tag')=='h2'),len(blocks))
        j=index+1
        while j+1<end:
            question=blocks[j]
            question_text=question.get('text','').strip()
            is_question=question.get('tag')=='h3' or question_text.endswith(('?','？'))
            answer=blocks[j+1]
            if is_question and answer.get('tag')=='p' and answer.get('type')=='paragraph':
                pairs[j]=j+1
                j+=2
            else:
                j+=1
    return pairs


def render_article(blocks, images, page, faq_pairs):
    by_anchor = {}
    for image in images:
        by_anchor.setdefault(image.get("anchor", "h1"), []).append(image)
    matched = set()
    output=[]
    def figures(anchor):
        result=[]
        for image in by_anchor.get(anchor, []):
            src=image.get("src", "")
            if not (ROOT / "assets" / src).is_file():
                print(f"Missing article image for {page}: {src}")
                continue
            subject = image.get("subject") or image.get("caption") or image.get("alt", "")
            size = webp_size(ROOT / "assets" / src) if page in BLOG_PAGES else None
            dimensions = f' width="{size[0]}" height="{size[1]}"' if size else ''
            is_feature = page in BLOG_PAGES and anchor == "h1" and image is images[0]
            loading = 'loading="eager" fetchpriority="high"' if is_feature else 'loading="lazy"'
            result.append(f'<figure class="article-figure"><img src="assets/{escape(src, quote=True)}" alt="{escape(image.get("alt", ""), quote=True)}" title="{escape(image.get("title", ""), quote=True)}" data-subject="{escape(subject, quote=True)}"{dimensions} {loading} decoding="async"><figcaption>{escape(subject)}</figcaption></figure>')
        if result: matched.add(anchor)
        return ''.join(result)
    i=0
    while i<len(blocks):
        block=blocks[i]
        if i in faq_pairs:
            answer_index=faq_pairs[i]
            question=block
            answer=blocks[answer_index]
            question_id=f' id="{heading_id(question.get("text", "").strip())}"'
            output.append(f'<details class="faq-item"><summary{question_id}>{question.get("html","")}</summary><div class="faq-answer"><p>{answer.get("html","")}</p></div></details>')
            i=answer_index+1
            continue
        if block['type']=='list':
            tag=block.get('listTag','ul'); numid=block.get('numId'); level=block.get('level',0)
            items=[]; j=i
            while j<len(blocks) and blocks[j]['type']=='list' and blocks[j].get('listTag','ul')==tag and blocks[j].get('numId')==numid and blocks[j].get('level',0)==level:
                items.append(f"<li>{blocks[j]['html']}</li>"); j+=1
            output.append(f"<{tag}>{''.join(items)}</{tag}>"); i=j; continue
        if block['type']=='table':
            rows=[]
            for ri,row in enumerate(block['rows']):
                cells=[]
                for cell in row:
                    content=''.join(x['html'] for x in cell)
                    cells.append(f'<th scope="col">{content}</th>' if ri==0 else f'<td>{content}</td>')
                rows.append('<tr>'+''.join(cells)+'</tr>')
            output.append('<div class="table-scroll"><table><tbody>'+''.join(rows)+'</tbody></table></div>')
        else:
            tag=block.get('tag','p'); content=block.get('html','')
            if content.strip():
                if block.get('type')=='quote' or block.get('text') in QUOTE_OVERRIDES.get(page, set()):
                    output.append(f'<blockquote class="source-quote">{content}</blockquote>')
                else:
                    align=block.get('align')
                    classes=[]
                    if align in {'center','right','justify'}: classes.append(f'text-{escape(align)}')
                    indent=block.get('indent',{})
                    style=''
                    if indent:
                        left=indent.get('left',0)+indent.get('firstLine',0)-indent.get('hanging',0)
                        right=indent.get('right',0)
                        classes.append('source-indent')
                        style=f' style="--source-indent-left:{left}px;--source-indent-right:{right}px"'
                    attr=f' class="{" ".join(classes)}"{style}' if classes else ''
                    output.append(f'<{tag}{attr}>{content}</{tag}>')
            if tag=='h1': output.append(figures('h1'))
            if tag=='h2': output.append(figures(block.get('text','').strip()))
        i+=1
    for anchor in by_anchor:
        if anchor not in matched:
            # If source wording differs slightly from the heading, keep the supplied image in the article.
            output.append(figures(anchor))
    return ''.join(output)

header = '''<a class="skip-link" href="#main">Bỏ qua điều hướng</a><header class="site-header"><div class="header-top"><a class="brand" href="/" aria-label="SUNWIN – Trang chủ"><img class="brand-logo" src="assets/sunwin-logo.webp" alt="SUNWIN" title="SUNWIN" data-subject="Logo SUNWIN" width="512" height="512"></a><div class="header-actions"><a href="https://vn123.blog/setup_pkgs/h5-download/lp.html" target="_blank" rel="nofollow noopener noreferrer">ĐĂNG KÝ</a><a href="https://vn123.blog/setup_pkgs/h5-download/lp.html" target="_blank" rel="nofollow noopener noreferrer">ĐĂNG NHẬP</a></div><button class="menu-toggle" aria-expanded="false" aria-controls="primary-nav"><span class="sr-only">Mở menu</span><span></span><span></span><span></span></button></div><nav id="primary-nav" class="primary-nav" aria-label="Điều hướng chính">'''+''.join(f'<a href="{site_path(f)}"{" aria-current=page" if f=="__CURRENT__" else ""}>{escape(n)}</a>' for f,n in NAV)+'''</nav></header>'''
footer = '''<footer class="site-footer"><div class="footer-grid"><section class="footer-brand"><a href="/" aria-label="SUNWIN – Trang chủ"><img src="assets/sunwin-logo.webp" alt="SUNWIN" title="SUNWIN" data-subject="Logo SUNWIN" width="512" height="512"></a></section><section><h2>GIỚI THIỆU</h2><p><a href="https://sunwingame.co.com/">SUNWIN</a> là cổng thông tin thương hiệu cung cấp các nội dung giới thiệu, hướng dẫn và thông tin về các danh mục trò chơi trực tuyến như Game Bài, Nổ Hũ, Bắn Cá, Tài Xỉu và Xóc Đĩa. Website tập trung cung cấp thông tin về thương hiệu, nội dung trò chơi, quy tắc sử dụng và các chính sách liên quan, đồng thời đề cao quyền riêng tư và tinh thần chơi có trách nhiệm.</p></section><section><h2>CHÍNH SÁCH &amp; ĐIỀU KHOẢN</h2><ul class="footer-menu">'''+''.join(f'<li>{link(f,n)}</li>' for f,n in FOOT)+'''</ul></section><section><h2>THÔNG TIN</h2><ul class="contact-list"><li><b>Website:</b> sunwingame.co.com</li><li>Chỉ dành cho người đủ tuổi theo quy định địa phương.</li></ul><div class="social-links" aria-label="Mạng xã hội SUNWIN"><a href="https://t.me/vn123apps" target="_blank" rel="nofollow noopener noreferrer" aria-label="Telegram SUNWIN"><img src="assets/telegram.webp" alt="Telegram" title="Telegram" data-subject="Biểu tượng Telegram" width="44" height="44"></a><a href="https://www.facebook.com/profile.php?id=61595463747372" target="_blank" rel="nofollow noopener noreferrer" aria-label="Facebook SUNWIN"><img src="assets/facebook.svg" alt="Facebook" title="Facebook" data-subject="Biểu tượng Facebook" width="44" height="44"></a><a href="https://www.instagram.com/gamesuwin" target="_blank" rel="nofollow noopener noreferrer" aria-label="Instagram SUNWIN"><img src="assets/instagram.svg" alt="Instagram" title="Instagram" data-subject="Biểu tượng Instagram" width="44" height="44"></a></div><a class="support-link" href="https://vn123.blog/setup_pkgs/h5-download/lp.html" target="_blank" rel="nofollow noopener noreferrer">Tải App Sunwin</a></section></div><div class="footer-bottom"><p>© <span data-year>2026</span> SUNWIN · Website demo · Chơi có trách nhiệm.</p></div></footer>'''

(ROOT/"includes").mkdir(exist_ok=True)
(ROOT/"assets").mkdir(exist_ok=True)
(ROOT/"work").mkdir(exist_ok=True)
(ROOT/"includes/header.html").write_text(header, encoding="utf-8")
(ROOT/"includes/footer.html").write_text(footer, encoding="utf-8")

for i, (file, fallback_title, fallback_description, label, fallback_h1) in enumerate(PAGES):
    article=ARTICLE_DATA[file]
    title=article.get("title") or fallback_title
    description=article.get("description") or fallback_description
    is_home=file=="index.html"
    faq_pairs=find_faq_pairs(article["blocks"])
    content=render_article(article["blocks"],article["images"],file,faq_pairs)
    toc_html=""
    if file in BLOG_PAGES:
        toc_sections=[]
        current_section=None
        for block_index, block in enumerate(article["blocks"]):
            tag=block.get("tag")
            heading=block.get("text","").strip()
            if tag=="h2":
                current_section={"text":heading,"id":heading_id(heading),"children":[]}
                toc_sections.append(current_section)
            elif (tag=="h3" or block_index in faq_pairs) and current_section:
                current_section["children"].append({"text":heading,"id":heading_id(heading)})
        toc_items=[]
        for section in toc_sections:
            item=f'<li><a href="#{section["id"]}">{escape(section["text"])}</a>'
            if section["children"]:
                item+='<ol>'+''.join(f'<li><a href="#{child["id"]}">{escape(child["text"])}</a></li>' for child in section["children"])+'</ol>'
            toc_items.append(item+'</li>')
        toc_html='<details class="article-toc"><summary>Mục lục</summary><ol>'+''.join(toc_items)+'</ol></details>'
        for section in toc_sections:
            heading=section["text"]
            content=content.replace(f'<h2>{escape(heading)}</h2>',f'<h2 id="{section["id"]}">{escape(heading)}</h2>',1)
            for child in section["children"]:
                content=content.replace(f'<h3>{escape(child["text"])}</h3>',f'<h3 id="{child["id"]}">{escape(child["text"])}</h3>',1)
        # Place the TOC after the lead paragraph(s), before the first section heading.
        first_h2=content.find('<h2 ')
        if first_h2<0:first_h2=content.find('<h2>')
        if first_h2>=0: content=content[:first_h2]+toc_html+content[first_h2:]
    faq_schema_tag=''
    if faq_pairs:
        main_entity=[]
        for q_index,a_index in faq_pairs.items():
            main_entity.append({
                "@type":"Question",
                "name":article["blocks"][q_index].get("text","").strip(),
                "acceptedAnswer":{"@type":"Answer","text":article["blocks"][a_index].get("text","").strip()},
            })
        faq_schema={"@context":"https://schema.org","@type":"FAQPage","mainEntity":main_entity}
        schema_json=json.dumps(faq_schema,ensure_ascii=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
        faq_schema_tag=f'<script type="application/ld+json">{schema_json}</script>'
    canonical_url=BASE if is_home else BASE+file.removesuffix(".html")
    updated_date=UPDATED[file]
    updated_iso=f"{updated_date}T12:00:00+07:00"
    updated_display="/".join(reversed(updated_date.split("-")))
    updated_note='' if is_home else f'<p class="page-updated"><time datetime="{updated_date}">Cập nhật lần cuối: {updated_display}</time></p>'
    feature=article["images"][0] if article["images"] else {
        "src":"sunwin-banner.webp",
        "alt":"Banner SUNWIN với hình ảnh trò chơi bài và sắc vàng kim",
    }
    feature_url=BASE+"assets/"+feature["src"]
    feature_type={".webp":"image/webp", ".png":"image/png", ".jpg":"image/jpeg"}.get(Path(feature["src"]).suffix.lower(),"image/svg+xml")
    feature_alt=feature.get("alt") or title
    preload='<link rel="preload" as="image" href="assets/sunwin-banner.webp" type="image/webp" fetchpriority="high">' if is_home else ''
    if file in BLOG_PAGES and article["images"] and feature.get("anchor") == "h1" and (ROOT / "assets" / feature["src"]).is_file():
        preload = f'<link rel="preload" as="image" href="assets/{escape(feature["src"], quote=True)}" type="{feature_type}" fetchpriority="high">'
    breadcrumb = '' if is_home else (f'<nav class="breadcrumbs" aria-label="Đường dẫn"><a href="/">SUNWIN</a><span aria-hidden="true">›</span><span aria-current="page">Tải Sunwin</span></nav>' if file == "tai-sunwin.html" else f'<nav class="breadcrumbs" aria-label="Đường dẫn"><a href="/">SUNWIN</a><span aria-hidden="true">›</span><a href="/game-bai">Game Bài SUNWIN</a><span aria-hidden="true">›</span><span aria-current="page">{escape(label.title())}</span></nav>' if file in {"tien-len-mien-nam.html", "bai-lieng.html", "mau-binh.html"} else f'<nav class="breadcrumbs" aria-label="Đường dẫn"><a href="/">SUNWIN</a><span aria-hidden="true">›</span><span aria-current="page">{escape(label)}</span></nav>')
    hero = '''<section class="hero" aria-label="SUNWIN – banner giới thiệu"><div class="hero-side hero-side-left"><a class="hero-art-link" href="https://t.me/vn123apps" target="_blank" rel="nofollow noopener noreferrer"><img src="assets/banner-left.webp" alt="SUNWIN – hình minh họa trang trí bên trái banner" title="Banner trái SUNWIN" data-subject="Hình ảnh trang trí banner" width="500" height="817"></a></div><div class="hero-main"><a class="hero-art-link" href="https://vn123.blog/setup_pkgs/h5-download/lp.html" target="_blank" rel="nofollow noopener noreferrer"><img class="hero-banner-image" src="assets/sunwin-banner.webp" alt="Banner SUNWIN với hình ảnh trò chơi bài và sắc vàng kim" title="Banner SUNWIN" data-subject="Banner giới thiệu SUNWIN" width="713" height="600" loading="eager" fetchpriority="high" decoding="async"></a><div class="hero-downloads"><a href="https://app.adjust.com/1pi158ci?redirect=https%3A%2F%2Fvn123.blog%2Fsetup_pkgs%2FVN123-release.apk" target="_blank" rel="nofollow noopener noreferrer" aria-label="Tải SUNWIN cho Android"><img src="assets/btn-android.webp" alt="Xem hướng dẫn SUNWIN cho Android" title="SUNWIN Android" data-subject="Nút hướng dẫn Android" width="534" height="116"></a><a href="https://vn123.blog/setup_pkgs/h5-download/lp.html" target="_blank" rel="nofollow noopener noreferrer" aria-label="Tải SUNWIN cho iOS"><img src="assets/btn-ios.webp" alt="Xem hướng dẫn SUNWIN cho iOS" title="SUNWIN iOS" data-subject="Nút hướng dẫn iOS" width="534" height="116"></a></div></div><div class="hero-side hero-side-right"><a class="hero-art-link" href="https://vn123.blog/setup_pkgs/h5-download/lp.html" target="_blank" rel="nofollow noopener noreferrer"><img src="assets/banner-right.webp" alt="SUNWIN – hình minh họa hướng dẫn nhận biết thông tin" title="Banner phải SUNWIN" data-subject="Hình ảnh trang trí banner" width="965" height="1577"></a></div></section>''' if is_home else ''
    active_header = header.replace('href="'+site_path(file)+'">', 'href="'+site_path(file)+'" aria-current="page">') if file in [f for f,_ in NAV] else header
    scroll_open = '<div class="home-scroll-frame">' if is_home else ''
    scroll_close = '</div>' if is_home else ''
    telegram_widget = '<a class="telegram-float" href="https://t.me/vn123apps" target="_blank" rel="nofollow noopener noreferrer" aria-label="Liên hệ SUNWIN qua Telegram"><img src="assets/telegram.webp" alt="Telegram – liên hệ hỗ trợ SUNWIN" title="Telegram SUNWIN" data-subject="Biểu tượng liên hệ Telegram" width="87" height="86"></a>'
    back_to_top = '<button class="back-to-top" type="button" aria-label="Lên đầu trang" title="Lên đầu trang">↑</button>'
    blog_article_card = ''
    if file == "huong-dan.html":
        cards=[]
        ordered_blogs=sorted((row for row in PAGES if row[0] in BLOG_PAGES),key=lambda row: UPDATED[row[0]],reverse=True)
        for blog_file,*blog_meta in ordered_blogs:
            blog=ARTICLE_DATA[blog_file]
            blog_image=(blog.get("images") or [{}])[0]
            blog_src=blog_image.get("src","sunwin-banner.webp")
            blog_title=blog.get("title") or blog_meta[0]
            blog_description=blog.get("description") or blog_meta[1]
            blog_label=BLOG_PARENT_LABELS.get(blog_file,blog_meta[2])
            blog_date="/".join(reversed(UPDATED[blog_file].split("-")))
            cards.append(f'<a class="blog-article-link" href="{site_path(blog_file)}"><span class="blog-card-media"><img class="blog-card-image" src="assets/{escape(blog_src,quote=True)}" alt="{escape(blog_image.get("alt") or blog_title,quote=True)}" title="{escape(blog_image.get("title") or blog_title,quote=True)}" data-subject="{escape(blog_image.get("subject") or blog_title,quote=True)}" width="800" height="400" loading="lazy" decoding="async"><span class="blog-card-date">{blog_date}</span></span><span class="blog-card-content"><span class="blog-label">{escape(blog_label)}</span><span class="blog-card-title">{escape(blog_title)}</span><span class="blog-card-description">{escape(blog_description)}</span></span></a>')
        recent=[]
        for blog_file,*blog_meta in ordered_blogs[:10]:
            blog=ARTICLE_DATA[blog_file]
            blog_image=(blog.get("images") or [{}])[0]
            blog_title=blog.get("title") or blog_meta[0]
            recent.append(f'<a class="recent-post" href="{site_path(blog_file)}"><img src="assets/{escape(blog_image.get("src","sunwin-banner.webp"),quote=True)}" alt="{escape(blog_image.get("alt") or blog_title,quote=True)}" title="{escape(blog_image.get("title") or blog_title,quote=True)}" data-subject="{escape(blog_image.get("subject") or blog_title,quote=True)}" loading="lazy" decoding="async"><span>{escape(blog_title)}</span></a>')
        blog_article_card = '<section class="blog-layout" aria-label="Bài viết và bài viết gần đây"><div class="blog-list">'+''.join(cards)+'<nav class="blog-pagination" aria-label="Phân trang bài viết"></nav></div><aside class="recent-posts"><h2>BÀI VIẾT GẦN ĐÂY</h2>'+''.join(recent)+'</aside></section>'
    recent_entries=[]
    for recent_file,*rest in sorted((row for row in PAGES if row[0] in BLOG_PAGES),key=lambda row: UPDATED[row[0]],reverse=True):
        recent_article=ARTICLE_DATA[recent_file]
        if recent_file==file: continue
        recent_img=(recent_article.get("images") or [{}])[0]
        recent_src=recent_img.get("src", "sunwin-banner.webp")
        recent_alt=recent_img.get("alt", recent_article.get("title", "SUNWIN"))
        recent_title=recent_article.get("title") or rest[0]
        recent_desc=recent_article.get("description") or rest[1]
        recent_date="/".join(reversed(UPDATED[recent_file].split("-")))
        recent_subject=recent_img.get("subject", recent_alt)
        recent_entries.append(f'<a class="latest-card" href="{site_path(recent_file)}"><span class="latest-media"><img src="assets/{escape(recent_src, quote=True)}" alt="{escape(recent_alt, quote=True)}" title="{escape(recent_title, quote=True)}" data-subject="{escape(recent_subject, quote=True)}" loading="lazy" decoding="async"><time datetime="{UPDATED[recent_file]}">{recent_date}</time></span><span class="latest-title">{escape(recent_title)}</span><span class="latest-description">{escape(recent_desc)}</span></a>')
        if len(recent_entries)==6: break
    latest_section='' if file == 'huong-dan.html' or file in BLOG_PAGES else '<details class="latest-news" open><summary id="latest-news-title">Tin Tức Game Bài Đổi Thưởng Sunwin</summary><div class="latest-grid">'+''.join(recent_entries)+'</div></details>'
    blog_recent_sidebar=""
    if file in BLOG_PAGES:
        recent=[]
        for row in sorted((item for item in PAGES if item[0] in BLOG_PAGES),key=lambda x: UPDATED[x[0]],reverse=True):
            rf,*rmeta=row
            ra=ARTICLE_DATA[rf]; ri=(ra.get("images") or [{}])[0]
            rs=ri.get("src","sunwin-banner.webp"); rt=ra.get("title") or rmeta[0]
            recent_subject=ri.get("subject") or ri.get("alt") or rt
            recent.append(f'<a class="recent-post" href="{site_path(rf)}"><img src="assets/{escape(rs,quote=True)}" alt="{escape(ri.get("alt") or rt,quote=True)}" title="{escape(ri.get("title") or rt,quote=True)}" data-subject="{escape(recent_subject,quote=True)}" loading="lazy" decoding="async"><span>{escape(rt)}</span></a>')
            if len(recent)==10:break
        blog_recent_sidebar='<aside class="blog-recent-sidebar"><h2>Bài viết gần đây</h2>'+''.join(recent)+'</aside>'
    body_class = ' class="home-page"' if is_home else ' class="blog-page"' if file in BLOG_PAGES else ''
    html = f'''<!doctype html>
<html lang="vi" prefix="og: https://ogp.me/ns#">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
  <meta name="robots" content="follow, index, max-snippet:-1, max-video-preview:-1, max-image-preview:large">
  <link rel="canonical" href="{canonical_url}">
  <meta name="theme-color" content="#d99a18">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:url" content="{canonical_url}">
  <meta property="og:site_name" content="SUNWIN">
  <meta property="og:locale" content="vi_VN">
  <meta property="og:type" content="website">
  <meta property="og:updated_time" content="{updated_iso}">
  <meta property="article:modified_time" content="{updated_iso}">
  <meta property="og:image" content="{feature_url}">
  <meta property="og:image:secure_url" content="{feature_url}">
  <meta property="og:image:alt" content="{escape(feature_alt)}">
  <meta property="og:image:type" content="{feature_type}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{escape(title)}">
  <meta name="twitter:description" content="{escape(description)}">
  <meta name="twitter:image" content="{feature_url}">
  {faq_schema_tag}
  <link rel="icon" href="assets/favicon-48x48.webp" type="image/webp" sizes="48x48">
  {preload}
  <link rel="stylesheet" href="assets/styles.css?v=20261217-seo16">
  <script src="assets/includes.js" defer></script>
</head>
<body{body_class}>
{active_header}
{telegram_widget}
{back_to_top}
{hero}
<main id="main" class="content-shell">
  {breadcrumb}
  {updated_note}
  {('<div class="blog-page-layout"><div class="blog-page-main"><article class="article">'+content+'</article></div>'+blog_recent_sidebar+'</div>') if file in BLOG_PAGES else (scroll_open+'<article class="article'+(' home-article' if is_home else ' plain-article' if file == "huong-dan.html" else '')+'">'+content+'</article>'+scroll_close)}
  {blog_article_card}
  {latest_section}
</main>
{footer}
</body>
</html>'''
    html=clean_tracking_links(nofollow_external(html))
    # Word sometimes wraps link text in underline tags. Keep other underlining.
    html=re.sub(r'<a\b[^>]*>.*?</a>', lambda m: re.sub(r'</?u\b[^>]*>', '', m.group(), flags=re.I), html, flags=re.I|re.S)
    html=re.sub(r'<u\b[^>]*>(\s*<a\b[^>]*>.*?</a>\s*)</u>', r'\1', html, flags=re.I|re.S)
    html=re.sub(r'><', '>\n<', html)
    (ROOT/file).write_text(html, encoding="utf-8")

css = r'''/* Local system fonts keep this static demo self-contained. */
body.blog-page .content-shell{width:min(94%,1600px)}
:root{--gold:#e8b644;--gold-light:#ffdc79;--red:#9a3528;--ink:#171311;--panel:#211b19;--footer:#100f0e;--text:#e9e2d8;--muted:#b9aea2;--line:#554138;--max:1200px}*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:linear-gradient(180deg,#160a06a8,#160a06d9),url('bj.webp') center top/cover fixed no-repeat;background-color:#160a06;color:var(--text);font-family:'Be Vietnam Pro',Arial,sans-serif;font-size:16px;line-height:1.8}.site-header{position:relative;z-index:5;background:rgba(27,14,9,.62);color:#f2e8dc;box-shadow:0 5px 24px #0007;border-bottom:1px solid #493126}.header-top{position:relative;width:min(94%,1440px);height:104px;margin:auto;display:flex;align-items:center;justify-content:center;border-bottom:1px solid #493126}.brand{display:flex;align-items:center;text-decoration:none}.brand-logo{display:block;width:auto;height:76px;max-width:220px;object-fit:contain;filter:drop-shadow(0 0 12px #d9822688)}.header-actions{position:absolute;right:0;top:50%;transform:translateY(-50%);display:flex;gap:.75rem}.header-actions a{padding:.55rem 1rem;border:1px solid #b84b27;border-radius:999px;color:#f4d49a;text-decoration:none;font-size:.8rem;font-weight:800;letter-spacing:.04em;box-shadow:0 0 13px #c9442b70,0 0 26px #a8322050;transition:box-shadow .2s ease,transform .2s ease,background .2s ease}.header-actions a:first-child{background:#a93220;color:#fff2d3;box-shadow:0 0 15px #f247327d,0 0 30px #bd342e66}.header-actions a:hover{background:#d59b39;color:#21110a;box-shadow:0 0 18px #ffd267aa,0 0 36px #e38c43a3;transform:translateY(-1px)}.primary-nav{display:flex;justify-content:center;align-items:center;gap:clamp(.45rem,2vw,1.75rem);min-height:60px;padding:.45rem 1rem}.primary-nav a{padding:.35rem .2rem;color:#f4eee7;text-decoration:none;font-size:clamp(.8rem,1.15vw,1rem);font-weight:800;letter-spacing:.035em;white-space:nowrap;border-bottom:2px solid transparent}.primary-nav a:hover,.primary-nav a[aria-current=page]{color:#f1d181;border-color:#c9492c}.menu-toggle{display:none}.hero{width:min(94%,1440px);margin:1.5rem auto 0;display:grid;grid-template-columns:minmax(130px,.8fr) minmax(0,3fr) minmax(130px,.8fr);align-items:center;gap:clamp(.75rem,2vw,1.75rem);padding:1rem 0 2rem}.hero-side{display:flex;justify-content:center;align-items:center;min-width:0}.hero-side img{display:block;width:100%;max-height:480px;object-fit:contain;border-radius:14px;filter:drop-shadow(0 12px 28px #0008)}.hero-main{text-align:center;min-width:0}.hero-main h1{margin:.25rem 0 1rem;color:var(--gold-light);font:800 clamp(1.7rem,3.2vw,3rem)/1.12 'Barlow Condensed',Arial,sans-serif;text-shadow:0 2px 14px #d87d2799}.hero-banner-image{display:block;width:100%;max-height:430px;object-fit:contain;border:0;border-radius:0;box-shadow:none}.hero-main p{margin:.8rem 0 1rem;color:#f0e4d3}.hero-downloads{display:flex;justify-content:center;gap:1rem;margin-top:1.5rem}.hero-downloads a,.hero-art-link{display:block}.hero-downloads a{width:min(48%,270px);transition:transform .18s ease}.hero-downloads a:hover{transform:translateY(-3px)}.hero-downloads img{display:block;width:100%;height:auto}.back-to-top{position:fixed;right:24px;bottom:24px;z-index:29;display:grid;place-items:center;width:42px;height:42px;border:1px solid #e8b644;border-radius:50%;background:linear-gradient(145deg,#9b3526,#5d2119);color:#ffe29a;font:700 1.4rem/1 Arial,sans-serif;box-shadow:0 0 14px #d58d3e66;cursor:pointer;opacity:0;visibility:hidden;pointer-events:none;transition:opacity .2s ease,visibility .2s ease,transform .2s ease,box-shadow .2s ease}.back-to-top.is-visible{opacity:1;visibility:visible;pointer-events:auto}.back-to-top:hover{transform:translateY(-3px);box-shadow:0 0 20px #f4cf70a3}.telegram-float{position:fixed;right:20px;top:50%;bottom:auto;z-index:30;display:block;width:64px;height:64px;border-radius:50%;transform:translateY(-50%);box-shadow:0 0 14px #e4b44c66;transition:transform .2s ease,box-shadow .2s ease}.telegram-float:hover{transform:translateY(calc(-50% - 3px));box-shadow:0 0 20px #f4cf70a3}.telegram-float img{display:block;width:100%;height:100%;border-radius:50%}.eyebrow{color:var(--gold-light);font-weight:700;letter-spacing:.18em;font-size:.77rem}.hero-shade span{font-size:clamp(.9rem,2vw,1.2rem)}.content-shell{width:min(70%,var(--max));margin:3rem auto 4.5rem}.breadcrumbs{display:flex;align-items:center;gap:.65rem;margin-bottom:1.3rem;color:var(--muted);font-size:.9rem}.breadcrumbs a{color:var(--gold-light)}.article{padding:clamp(1.3rem,4vw,3.4rem);border:2px solid #8b6048;border-radius:12px;background:linear-gradient(145deg,#30201fd0,#291d1ed5 55%,#241b1bd8);box-shadow:0 18px 50px #0c0908a6,0 0 0 1px #d08b4b38,0 0 10px #d0783b30}.article.plain-article{border:0;background:transparent;box-shadow:none}.home-scroll-frame{height:74vh;overflow:hidden;border-radius:14px;box-shadow:0 0 10px #d0783b30}.home-article{height:100%;max-height:100%;overflow-y:auto;overscroll-behavior:contain;scrollbar-color:#b88134 #211a19;scrollbar-width:thin}.home-article::-webkit-scrollbar{width:12px}.home-article::-webkit-scrollbar-track{background:transparent}.home-article::-webkit-scrollbar-thumb{background:#b88134;border:3px solid #211a19;border-radius:99px}.blog-layout{display:grid;grid-template-columns:minmax(0,2fr) minmax(220px,.8fr);gap:1.5rem;margin-top:1.5rem;align-items:start}.blog-list{display:grid;gap:1rem}.recent-posts{padding:0 0 0 1.5rem;border-left:1px solid #d8c7b7;background:transparent}.recent-posts h2{margin:0 0 1.8rem;color:#f4eee7;font-size:1.2rem;font-weight:800;letter-spacing:.05em;line-height:1.35}.recent-posts .recent-post{display:grid;grid-template-columns:78px minmax(0,1fr);gap:.85rem;align-items:start;padding:1rem 0;border-bottom:1px solid #d8c7b7;color:#ffb82e;text-decoration:none;font-size:1rem;line-height:1.35}.recent-posts .recent-post img{display:block;width:78px;height:78px;object-fit:cover}.recent-posts .recent-post:hover{color:#ffdc79}
.blog-article-link{display:grid;grid-template-columns:minmax(220px,40%) minmax(0,1fr);align-items:center;gap:1.35rem;margin:0;padding:.7rem 0 1.4rem;border:0;border-bottom:1px solid #705640;border-radius:0;background:transparent;box-shadow:none;color:var(--text);text-decoration:none}.blog-card-media{position:relative;display:block}.blog-card-image{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover}.blog-card-date{position:absolute;top:14px;left:-10px;display:grid;place-items:center;min-width:58px;padding:.35rem .45rem;background:#42618a;border:2px solid #fff;color:#fff;font-weight:800;line-height:1.1;text-align:center;box-shadow:0 2px 8px #0006}.blog-card-content{display:flex;flex-direction:column;align-items:center;gap:.7rem;text-align:center}.blog-article-link .blog-label{display:none}.blog-card-title{color:#ffb82e;font-size:1.2rem;font-weight:700;line-height:1.35}.blog-article-link:hover .blog-card-title{color:#ffdc79}.blog-card-description{color:#f0e9e1;font-size:1rem;line-height:1.5;text-align:center}.blog-pagination{display:flex;justify-content:center;gap:.55rem;margin:1.5rem 0}.blog-pagination button{width:42px;height:42px;border:2px solid #f4eee7;border-radius:50%;background:transparent;color:#fff;font-weight:800;cursor:pointer}.blog-pagination button[aria-current=page]{background:#42618a;border-color:#42618a}.blog-pagination:empty{display:none}.latest-news{margin:3rem 0 1rem}.latest-news>summary{display:flex;align-items:center;gap:1rem;margin:0 0 2rem;color:#ffb82e;font-size:clamp(1.25rem,2.2vw,1.8rem);font-weight:800;text-transform:uppercase}.latest-news>summary{cursor:pointer;list-style:none}.latest-news>summary::-webkit-details-marker{display:none}.latest-news>summary::before{content:"⌄";font-size:1rem;color:#ad7923}.latest-news:not([open])>summary::before{content:"›"}.latest-news>summary::after{content:"";height:2px;flex:1;background:#4b3514}.latest-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:2rem 1.5rem}.latest-card{display:flex;flex-direction:column;align-items:center;gap:.9rem;color:var(--text);text-align:center;text-decoration:none}.latest-media{position:relative;display:block;width:100%}.latest-media img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover}.latest-media time{position:absolute;top:12%;left:-8px;display:grid;place-items:center;min-width:58px;min-height:58px;padding:.35rem;background:#42618a;border:2px solid #fff;color:#fff;font-size:.78rem;font-weight:800;line-height:1.1;text-align:center;box-shadow:0 2px 8px #0007}.latest-title{color:#ffb82e;font-size:1.08rem;font-weight:750;line-height:1.35}.latest-description{color:#f0e9e1;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-size:.92rem;line-height:1.5}.latest-card:hover .latest-title{color:#ffdc79}
.blog-page-layout{display:grid;grid-template-columns:minmax(0,4fr) minmax(0,1fr);gap:2rem;align-items:start}.blog-page-main{min-width:0}.blog-page-layout .article{min-width:0}.blog-recent-sidebar{position:sticky;top:1rem;padding-left:1.4rem;border-left:1px solid #d8c7b7}.blog-recent-sidebar h2{margin:0 0 1.2rem;color:#f4eee7;font-size:1.15rem;text-transform:uppercase}.blog-recent-sidebar .recent-post{display:grid;grid-template-columns:74px minmax(0,1fr);gap:.75rem;align-items:start;padding:.8rem 0;border-bottom:1px solid #735b45;color:#ffb82e;text-decoration:none;line-height:1.35}.blog-recent-sidebar img{width:74px;height:64px;object-fit:cover}.blog-recent-sidebar a:hover{color:#ffdc79}.article-toc{margin:1.5rem 0 2rem;padding:1rem 1.2rem;border:1px solid #765638;border-radius:8px;background:#30201f88}.article-toc summary{cursor:pointer;color:#f7c84b;font-weight:800}.article-toc>ol{margin:.7rem 0 0;padding-left:1.4rem;font-size:1rem}.article-toc li{padding:.2rem 0}.article-toc ol ol{margin:.2rem 0 .45rem;padding-left:1.4rem;list-style-type:lower-alpha;font-size:.92em}.article-toc a{color:#e9e2d8;text-decoration:none}.article-toc a:hover{color:#ffdc79}
.error-page{width:min(92%,900px);min-height:48vh;margin:3rem auto 4rem;display:grid;place-items:center}.error-card{width:100%;padding:clamp(1.5rem,5vw,3.5rem) 0;border:0;border-radius:0;background:transparent;box-shadow:none;text-align:center}.error-code{margin:0;color:#f7c84b;font:800 clamp(4rem,14vw,8rem)/1 Barlow Condensed,Arial,sans-serif;text-shadow:0 0 22px #d0783b70}.error-card h1{margin:.5rem 0 1rem;color:#ffdc79;font:800 clamp(1.8rem,5vw,2.6rem)/1.2 Barlow Condensed,Arial,sans-serif}.error-card>p:not(.error-code){max-width:620px;margin:0 auto;color:var(--text)}.error-actions{display:flex;justify-content:center;flex-wrap:wrap;gap:1rem;margin-top:1.8rem}.error-actions a{min-width:180px;padding:.7rem 1.2rem;border:1px solid #b84b27;border-radius:999px;color:#ffe29a;font-weight:800;text-align:center;box-shadow:0 0 12px #c9442b45}.error-actions .error-home-link{background:#a93220;color:#fff2d3}.error-actions a:hover{background:#d59b39;color:#21110a}.error-page-body .site-footer{margin-top:auto}
.page-updated{margin:0 0 1rem;color:#c9b79e;font-size:.82rem;text-align:left}.page-updated time{font-variant-numeric:tabular-nums}.article-header{margin-bottom:2.4rem}.article h1,.article h2,.article h3{color:var(--gold);text-shadow:0 1px #8b241c;line-height:1.25}.article h1{font:800 clamp(1.5rem,3.4vw,2.25rem)/1.2 'Barlow Condensed',sans-serif;margin:.15rem 0 1rem;text-align:center}.article h2{font:700 clamp(1.4rem,2.7vw,1.8rem) 'Barlow Condensed',sans-serif;margin:2.3rem 0 .75rem}.article h3{font:700 1.25rem 'Barlow Condensed',sans-serif}.article p{color:var(--text)}.lead{color:#f0e4d3!important;font-size:1.08rem}.article-figure{width:80%;margin:1.5rem auto 2.3rem}.article-figure img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:8px;border:1px solid #765336;box-shadow:0 10px 30px #09070680}.article-figure figcaption{color:var(--muted);font-size:.82rem;text-align:center;margin-top:.45rem}.article ul,.article ol{padding-left:1.5rem}.article li{padding:.2rem 0;color:var(--text)}.article ul li{padding:.28rem 0 .28rem .15rem}.article ul li::marker{color:var(--gold)}.article ul.glossary-terms{margin:.8rem 0 1.4rem;padding-left:1.35rem}.article ul.glossary-terms li{margin:.25rem 0;padding:.12rem 0}.article li::marker{color:var(--gold)}.table-scroll{width:100%;overflow-x:auto;margin:1.25rem 0 1.75rem}.article table{width:100%;border-collapse:collapse;min-width:540px;color:var(--text);font-size:.92rem}.article th,.article td{padding:.75rem .9rem;border:1px solid #74543f;text-align:left;vertical-align:top}.article th{background:#58371f;color:#ffe2a0;font-weight:700}.article td{background:#211a19a8}.article a{color:#ffd678}.article a:hover{color:#fff0bf}.notice{margin-top:2.7rem;padding:1rem 1.2rem;border-left:4px solid var(--gold);background:#39221c;color:#e6d8c5}.site-footer{background:rgba(27,14,9,.62);border-top:1px solid #523728;color:#d8c7b7}.footer-grid{width:min(92%,1440px);margin:auto;padding:3rem 0 2.4rem;display:grid;grid-template-columns:1.1fr 1.05fr 1.2fr .9fr;gap:clamp(1.25rem,3vw,3rem);text-align:left;align-items:start}.footer-grid h2{margin:0 0 1rem;color:#f5ae59;font:800 1.08rem/1.3 'Be Vietnam Pro',Arial,sans-serif;letter-spacing:.025em}.footer-grid p{margin:.9rem 0 0;max-width:340px;font-size:.88rem;line-height:1.7}.footer-grid ul{list-style:none;margin:0;padding:0}.footer-grid li{font-size:.88rem;line-height:1.65;margin:.45rem 0}.footer-grid a{color:#f1e7db;text-decoration:none}.footer-grid a:hover{color:#ffd178;text-decoration:none}.footer-grid section:nth-of-type(2) p a{color:#f7c84b}.footer-grid section:nth-of-type(2) p a:hover{color:#ffdc79}.footer-brand>a{display:inline-block}.footer-brand img{display:block;width:min(100%,230px);height:auto;filter:drop-shadow(0 0 10px #d9822644)}.footer-menu li{margin:.5rem 0}.footer-menu a{display:inline-block;padding:.08rem 0;color:#f7c84b;font-size:.94rem;font-weight:600}.footer-menu a:hover{color:#ffdc79}.contact-list b{color:#f0d99e}.social-links{display:flex;align-items:center;gap:.65rem;margin:.9rem 0}.social-links a{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;transition:transform .18s ease,filter .18s ease}.social-links a:hover{transform:translateY(-2px);filter:drop-shadow(0 0 7px #eac66d88)}.social-links img{display:block;width:44px;height:44px;object-fit:contain}.support-link{display:inline-block;margin-top:.75rem;padding:.4rem 1rem;border:1px solid #d6a94a;border-radius:999px;color:#fff0bf!important;font-size:.82rem;font-weight:700;letter-spacing:.02em}.support-link:hover{background:#6e3519}.footer-bottom{padding:1rem 1rem;border-top:1px solid #332a24;text-align:center;font-size:.78rem;color:#a99e93}.footer-bottom p{margin:0}.skip-link{position:absolute;left:-9999px;top:1rem;background:#fff;color:#111;padding:.6rem 1rem;z-index:99}.skip-link:focus{left:1rem}.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}a{text-decoration:none}a:hover,a:active,a:focus{text-decoration:none}a:focus-visible,button:focus-visible{outline:3px solid #fff2a8;outline-offset:3px}
@media(max-width:1050px){.hero{grid-template-columns:minmax(100px,.65fr) minmax(0,3fr) minmax(100px,.65fr);width:96%}.hero-side img{max-height:390px}.hero-banner-image{max-height:360px}.header-top{width:92%}.header-actions{gap:.4rem}.header-actions a{padding:.5rem .75rem;font-size:.73rem}.primary-nav{gap:.7rem}.primary-nav a{font-size:.8rem}.footer-grid{grid-template-columns:1fr 1fr;gap:2rem}}
@media(max-width:760px){.article .source-indent{margin-left:min(var(--source-indent-left,0px),1rem);margin-right:min(var(--source-indent-right,0px),1rem)}.hero{width:92%;margin:1rem auto;display:block;padding:.25rem 0 1.25rem}.hero-side{display:none}.hero-main h1{font-size:1.8rem}.hero-banner-image{max-height:340px}.hero-downloads{gap:.55rem}.hero-downloads a{width:48%}.header-top{height:214px;width:100%;align-items:flex-start;border-bottom:0}.header-top::after{content:"";position:absolute;top:136px;left:20px;right:20px;border-top:1px solid #493126}.brand{position:absolute;top:8px;left:50%;transform:translateX(-50%)}.brand-logo{height:112px;max-width:180px}.header-actions{display:flex;position:absolute;left:50%;right:auto;top:auto;bottom:12px;transform:translateX(-50%);gap:.8rem}.header-actions a{min-width:140px;padding:.6rem 1rem;font-size:1rem;text-align:center}.menu-toggle{left:20px;right:auto;top:45px;transform:none;width:48px;height:42px;border:0;background:transparent}.menu-toggle span:not(.sr-only){width:42px;height:3px;background:#fff}.menu-toggle{display:flex;position:absolute;left:20px;right:auto;top:45px;transform:none;width:48px;height:42px;flex-direction:column;align-items:center;justify-content:center;gap:5px;border:0;border-radius:0;background:transparent;color:#fff}.menu-toggle span:not(.sr-only){display:block;width:42px;height:3px;background:#fff}.primary-nav{display:none;position:absolute;top:100%;left:0;right:0;padding:.6rem 5% 1rem;background:#25130d;border-top:1px solid #493126;box-shadow:0 10px 18px #0007;flex-direction:column;align-items:stretch}.primary-nav.is-open{display:flex}.primary-nav a{padding:.72rem .9rem;font-size:.92rem}.content-shell{width:92%;margin:2rem auto 3rem}.latest-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:1.5rem 1rem}.latest-title{font-size:1rem}.blog-page-layout{grid-template-columns:1fr}.blog-recent-sidebar{position:static;padding:1rem 0 0;border-left:0;border-top:1px solid #d8c7b7}.blog-layout{grid-template-columns:1fr}.recent-posts{border-left:0;border-top:1px solid #d8c7b7;padding:1rem 0}.recent-posts .recent-post{grid-template-columns:64px minmax(0,1fr);font-size:.95rem}.recent-posts .recent-post img{width:64px;height:64px}.blog-article-link{grid-template-columns:minmax(110px,38%) minmax(0,1fr);gap:.75rem;margin:0;padding:.75rem 0}.blog-card-image{max-height:none}.blog-card-title{font-size:1rem}.article{padding:1.25rem}.article-figure{width:100%}.home-scroll-frame{height:70vh}.home-article{height:100%;max-height:100%}.footer-grid{width:90%;grid-template-columns:1fr;gap:1.8rem;padding:2.4rem 0}.footer-grid section{width:100%;max-width:500px;margin:auto;text-align:center}.footer-grid h2{text-align:center}.footer-grid p{margin-inline:auto}.footer-grid ul,.footer-grid .contact-list{text-align:center}.footer-brand>a{display:block;text-align:center}.footer-brand img{width:min(62%,220px);margin-inline:auto}.social-links{justify-content:center}.support-link{margin-inline:auto}.telegram-float{right:12px;top:50%;bottom:auto;width:56px;height:56px;transform:translateY(-50%)}.back-to-top{right:14px;bottom:14px;width:38px;height:38px;font-size:1.25rem}.article h2{margin-top:2rem}.article blockquote{margin-block:1rem;padding:.8rem .9rem}.article .faq-item summary{padding:.75rem 2.6rem .75rem .85rem}.article .faq-answer{padding:.1rem .85rem .55rem}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{animation-duration:.01ms!important;transition-duration:.01ms!important}}
'''
css=css.replace('.article ul,.article ol{padding-left:1.5rem}', '.article ul,.article ol{padding-left:3rem;list-style-position:outside;margin:1rem 0 1.5rem}')
css=css.replace('.article p{color:var(--text)}', '.article p{color:var(--text)}.article blockquote{display:block;width:100%;margin:1.35rem 0;padding:.9rem clamp(.9rem,2.5vw,1.25rem);border:1px solid #9b7040;border-left:4px solid var(--gold);border-radius:10px;background:linear-gradient(115deg,#442820f2,#2c211ff5 68%,#28201ef5);box-shadow:inset 0 1px 0 #ffd77812,0 5px 18px #d08a321c;color:#eee3d4;line-height:1.8;overflow-wrap:anywhere}.article blockquote.source-quote{font-style:normal}.article .source-indent{margin-left:var(--source-indent-left,0px);margin-right:var(--source-indent-right,0px)}.article .text-center{text-align:center}.article .text-right{text-align:right}.article .text-justify{text-align:justify}.article .faq-item{margin:.7rem 0;border:1px solid #765638;border-radius:9px;background:linear-gradient(120deg,#30221e,#241c1a);box-shadow:0 4px 15px #05040340;overflow:hidden}.article .faq-item summary{position:relative;display:block;cursor:pointer;list-style:none;padding:.85rem 3rem .85rem 1rem;color:#f3ce72;font-weight:700;line-height:1.55}.article .faq-item summary::-webkit-details-marker{display:none}.article .faq-item summary::after{content:"+";position:absolute;right:1rem;top:50%;transform:translateY(-50%);color:var(--gold-light);font-size:1.35rem;line-height:1}.article .faq-item[open] summary{border-bottom:1px solid #60452f;background:#38271f}.article .faq-item[open] summary::after{content:"−"}.article .faq-item summary:hover{color:#ffe4a0;background:#38271f}.article .faq-answer{padding:.15rem 1rem .65rem}.article .faq-answer p{margin:.55rem 0;color:var(--text)}.article .faq-item:focus-within{outline:2px solid #e8b64470;outline-offset:2px}')
css+='\na, a:link, a:visited, a:hover, a:focus, a:active, a *{text-decoration:none!important}\n.primary-nav a{border-bottom:0}\n'
css=css.replace('}', '}\n')
css += """
/* Keep the recent-post titles readable on narrow desktop and tablet screens. */
.blog-page-layout { grid-template-columns: minmax(0, 4fr) minmax(250px, 1fr); }
@media (max-width: 1100px) {
  .blog-page-layout, .blog-layout { grid-template-columns: minmax(0, 1fr); }
  .blog-recent-sidebar {
    position: static;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0 1.5rem;
    padding: 1rem 0 0;
    border-left: 0;
    border-top: 1px solid #d8c7b7;
  }
  .blog-recent-sidebar h2 { grid-column: 1 / -1; }
  .recent-posts { padding: 1rem 0 0; border-left: 0; border-top: 1px solid #d8c7b7; }
}
@media (max-width: 600px) {
  .blog-recent-sidebar { grid-template-columns: minmax(0, 1fr); }
}
"""
(ROOT/"assets/styles.css").write_text(css, encoding="utf-8")

js = r'''const toggle=document.querySelector('.menu-toggle');const nav=document.querySelector('#primary-nav');if(toggle&&nav){toggle.addEventListener('click',()=>{const open=toggle.getAttribute('aria-expanded')==='true';toggle.setAttribute('aria-expanded',String(!open));nav.classList.toggle('is-open',!open)});nav.addEventListener('click',event=>{if(event.target.closest('a')){toggle.setAttribute('aria-expanded','false');nav.classList.remove('is-open')}})}const blogList=document.querySelector('.blog-list');if(blogList){const cards=[...blogList.querySelectorAll('.blog-article-link')],pager=blogList.querySelector('.blog-pagination'),perPage=8,pages=Math.ceil(cards.length/perPage);if(pages>1){const show=page=>{cards.forEach((card,index)=>card.hidden=!(index>=((page-1)*perPage)&&index<page*perPage));pager.replaceChildren();for(let i=1;i<=pages;i++){const button=document.createElement('button');button.type='button';button.textContent=i;if(i===page)button.setAttribute('aria-current','page');button.addEventListener('click',()=>show(i));pager.append(button)}};show(1)}else cards.forEach(card=>card.hidden=false)}document.querySelectorAll('[data-year]').forEach(node=>node.textContent=new Date().getFullYear());const topButton=document.querySelector('.back-to-top');if(topButton){const updateTopButton=()=>topButton.classList.toggle('is-visible',window.scrollY>240);window.addEventListener('scroll',updateTopButton,{passive:true});updateTopButton();topButton.addEventListener('click',()=>window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'}));}'''
(ROOT/"assets/includes.js").write_text(js, encoding="utf-8")
(ROOT/"assets/favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="g"><stop stop-color="#ffe69a"/><stop offset="1" stop-color="#b8780c"/></linearGradient></defs><circle cx="32" cy="32" r="30" fill="url(#g)" stroke="#623d08" stroke-width="3"/><text x="32" y="44" text-anchor="middle" font-family="Georgia,serif" font-weight="bold" font-size="38" fill="#241606">S</text></svg>', encoding="utf-8")

error_page = f'''<!doctype html>
<html lang="vi" prefix="og: https://ogp.me/ns#">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Không tìm thấy trang – SUNWIN</title>
  <meta name="description" content="Trang bạn tìm kiếm không tồn tại hoặc đã được chuyển. Hãy về trang chủ SUNWIN hoặc truy cập trang tải ứng dụng.">
  <meta name="robots" content="noindex, follow">
  <meta name="theme-color" content="#d99a18">
  <link rel="icon" href="assets/favicon-48x48.webp" type="image/webp" sizes="48x48">
  <link rel="stylesheet" href="assets/styles.css?v=20261217-seo16">
  <script src="assets/includes.js" defer></script>
</head>
<body class="error-page-body">
{header}
<a class="telegram-float" href="https://t.me/vn123apps" target="_blank" rel="nofollow noopener noreferrer" aria-label="Liên hệ SUNWIN qua Telegram"><img src="assets/telegram.webp" alt="Telegram – liên hệ hỗ trợ SUNWIN" title="Telegram SUNWIN" width="87" height="86"></a>
<button class="back-to-top" type="button" aria-label="Lên đầu trang" title="Lên đầu trang">↑</button>
<main id="main" class="error-page">
  <section class="error-card" aria-labelledby="error-title">
    <p class="error-code" aria-hidden="true">404</p>
    <h1 id="error-title">Không tìm thấy trang</h1>
    <p>Đường dẫn này không tồn tại hoặc đã thay đổi. Bạn có thể quay lại trang chủ SUNWIN hoặc tiếp tục đến trang tải ứng dụng.</p>
    <div class="error-actions">
      <a class="error-home-link" href="/">Về trang chủ</a>
      <a class="error-app-link" href="https://vn123.blog/setup_pkgs/h5-download/lp.html" target="_blank" rel="nofollow noopener noreferrer">Tải App Sunwin</a>
    </div>
  </section>
</main>
{footer}
</body>
</html>'''
(ROOT/"404.html").write_text(re.sub(r'><', '>\n<', error_page), encoding="utf-8")

urls = [(BASE if f=="index.html" else BASE+f.removesuffix('.html'), UPDATED[f]) for f, *_ in PAGES]
(ROOT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{u}</loc><lastmod>{date}</lastmod></url>\n' for u,date in urls)+'</urlset>\n', encoding="utf-8")
(ROOT/"robots.txt").write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n', encoding="utf-8")
(ROOT/"_redirects").write_text("", encoding="utf-8")
(ROOT/"readme.md").write_text("""# SUNWIN static SEO demo\n\nA 12-page Vietnamese static site with reusable client-side header and footer includes.\n\n## Local preview\n\nBecause browsers restrict `fetch()` from `file://` pages, serve this folder over HTTP. From the project directory run `python3 -m http.server 8000`, then open `http://localhost:8000/`.\n\n## Before publishing\n\n- Replace the labeled contact placeholders with verified details.\n- Review legal, age, privacy and responsible-play copy for the intended jurisdiction.\n- Replace all clearly labeled contact placeholders with verified details.\n- Review legal, age, privacy and responsible-play copy for the intended jurisdiction.\n- The host is expected to serve the `.html` files at their extensionless URLs and handle its configured canonical redirects.\n- The site is a demo and makes no ranking or outcome guarantees.\n""", encoding="utf-8")
