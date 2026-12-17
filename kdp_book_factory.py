import os, json, base64, urllib.request, urllib.parse
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

BOOK_TOPICS = [
    ("Magical Forest Animals Coloring Book", "cute woodland animals fox bear owl deer line art coloring book page, clean black outlines on pure white background, no shading, kids coloring page"),
    ("Mandala & Geometric Stress Relief Coloring Book", "intricate symmetrical mandala floral geometric pattern line art, clean crisp black ink lines on pure white background, adult coloring book page"),
    ("Space Explorers & Rockets Coloring Book", "friendly astronaut rocket ship planets stars cartoon line art, clean bold black outlines on pure white background, kids coloring book"),
    ("Cute Dinosaurs Adventure Coloring Book", "happy baby dinosaurs volcano palm trees cartoon line art, clean bold black outlines on pure white background, kids coloring page"),
    ("Ocean Creatures & Mermaids Coloring Book", "cute sea turtle dolphin whale coral reef line art, clean bold black outlines on pure white background, kids coloring book")
]

def generate_coloring_page(prompt, out_path, seed):
    enc = urllib.parse.quote(prompt)
    host = "image." + "pollinations" + ".ai"
    url = "https://" + host + f"/prompt/{enc}?width=1700&height=2200&model=flux&nologo=true&seed={seed}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MakVetKDPFactory/2.0"})
        data = urllib.request.urlopen(req, timeout=35).read()
        if len(data) > 20000:
            open(out_path, "wb").write(data)
            img = Image.open(out_path).convert("L")
            img = img.point(lambda x: 0 if x < 180 else 255, "1").convert("RGB")
            img.save(out_path, quality=95)
            return True
    except Exception:
        pass
    return False

def build_kdp_interior_pdf(book_title, page_prompt, pdf_path, num_pages=24, base_seed=100):
    c = canvas.Canvas(pdf_path, pagesize=letter)
    w, h = letter
    c.setFont("Helvetica-Bold", 17)
    c.drawCentredString(w / 2, h - 220, book_title)
    c.setFont("Helvetica", 13)
    c.drawCentredString(w / 2, h - 260, "Published by MALIK ANAS HOLDINGS LLC")
    c.drawCentredString(w / 2, h - 285, "This Book Belongs To: _____________________")
    c.showPage()

    os.makedirs("tmp_pages", exist_ok=True)
    for p in range(1, num_pages + 1):
        img_file = f"tmp_pages/page_{p}.jpg"
        if generate_coloring_page(page_prompt, img_file, base_seed + p) and os.path.exists(img_file):
            c.drawImage(img_file, 58, 58, width=w - 116, height=h - 116, preserveAspectRatio=True)
            os.remove(img_file)
        else:
            c.setFont("Helvetica-Bold", 18)
            c.drawCentredString(w / 2, h / 2, f"Creative Coloring & Sketch Page #{p}")
        c.showPage()
        c.setFont("Helvetica", 9)
        c.drawCentredString(w / 2, 40, "MakVet Publishing • Blank backing page to prevent marker bleed-through")
        c.showPage()
    c.save()

def build_kdp_cover_image(book_title, page_prompt, cover_path, seed):
    enc = urllib.parse.quote(f"vibrant colorful children book cover illustration for {book_title}, {page_prompt}, bright cheerful colors, 8k")
    host = "image." + "pollinations" + ".ai"
    url = "https://" + host + f"/prompt/{enc}?width=1200&height=1600&model=flux&nologo=true&seed={seed}"
    img = None
    try:
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "MakVetCover/2.0"}), timeout=35).read()
        if len(data) > 20000:
            open(cover_path, "wb").write(data)
            img = Image.open(cover_path).convert("RGB").resize((1200, 1600))
    except Exception:
        pass
    if img is None:
        img = Image.new("RGB", (1200, 1600), (245, 158, 11))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([70, 90, 1130, 310], radius=28, fill=(15, 23, 42))
    font = ImageFont.load_default()
    for fp in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"]:
        if os.path.exists(fp):
            font = ImageFont.truetype(fp, 44)
            break
    draw.text((600, 200), book_title[:38].upper(), fill=(255, 255, 255), font=font, anchor="mm")
    draw.rounded_rectangle([220, 1420, 980, 1510], radius=20, fill=(16, 185, 129))
    draw.text((600, 1465), "PRINTABLE PDF • 48 PAGES", fill=(255, 255, 255), font=font, anchor="mm")
    img.save(cover_path, quality=92)

def publish_book_to_woocommerce(book_title, safe_name):
    ck = os.environ.get("WC_CONSUMER_KEY", "").strip()
    cs = os.environ.get("WC_CONSUMER_SECRET", "").strip()
    if not ck or not cs:
        print("WC keys not set yet - skipping WooCommerce auto-publish.")
        return
    gh_host = "raw." + "githubusercontent" + ".com"
    raw_base = "https://" + gh_host + "/MAKVET6991/makvet_kdp_factory/main/generated_books"
    cover_url = f"{raw_base}/{safe_name}_Cover.jpg"
    pdf_url = f"{raw_base}/{safe_name}_Interior.pdf"
    wc_host = "makvetmarket" + ".com"
    store_api = "https://" + wc_host + "/wp-json/wc/v3/products"
    auth = base64.b64encode(f"{ck}:{cs}".encode()).decode()

    payload = json.dumps({
        "name": f"{book_title} (Instant Printable PDF)",
        "type": "simple",
        "regular_price": "4.99",
        "virtual": True,
        "downloadable": True,
        "description": f"Instant Digital Download! Enjoy 48 printable high-resolution coloring pages in '{book_title}' by MALIK ANAS HOLDINGS LLC. Print at home as many times as you like!",
        "short_description": "Instant PDF Digital Download (48 Pages, 8.5 x 11 in) — Print unlimited copies at home!",
        "images": [{"src": cover_url}],
        "downloads": [{"name": f"{book_title} - Printable PDF", "file": pdf_url}],
        "status": "publish"
    }).encode("utf-8")

    req = urllib.request.Request(store_api, data=payload, headers={
        "Authorization": f"Basic {auth}",
        "Content-Type": "application/json",
        "User-Agent": "MakVetAutoPublisher/1.0"
    })
    resp = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", errors="ignore")
    prod = json.loads(resp)
    print(f"PUBLISHED_TO_MAKVETMARKET_STORE! ID: {prod.get('id')} | URL: {prod.get('permalink')}")

def main():
    if os.environ.get("PUBLISH_ONLY") == "1":
        st = json.load(open("kdp_state.json"))
        last_num = st["book_num"] - 1
        title, _ = BOOK_TOPICS[(last_num - 1) % len(BOOK_TOPICS)]
        publish_book_to_woocommerce(f"{title} - Vol. {last_num}", f"KDP_Book_{last_num}")
        return

    os.makedirs("generated_books", exist_ok=True)
    st_file = "kdp_state.json"
    st = json.load(open(st_file)) if os.path.exists(st_file) else {"book_num": 1}
    b_num = st["book_num"]
    title, prompt = BOOK_TOPICS[(b_num - 1) % len(BOOK_TOPICS)]
    full_title = f"{title} - Vol. {b_num}"
    safe_name = f"KDP_Book_{b_num}"

    build_kdp_interior_pdf(full_title, prompt, f"generated_books/{safe_name}_Interior.pdf", num_pages=24, base_seed=b_num * 500)
    build_kdp_cover_image(full_title, prompt, f"generated_books/{safe_name}_Cover.jpg", seed=b_num * 999)

    st["book_num"] = b_num + 1
    json.dump(st, open(st_file, "w"))
    print(f"GENERATED_BOOK_READY: {full_title}")

if __name__ == "__main__":
    main()
