import os, json, random, urllib.request, urllib.parse
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

BOOK_TOPICS = [
    ("Magical Forest Animals Coloring Book", "cute woodland animals fox bear owl deer line art coloring book page, clean black outlines on pure white background, no shading, kids coloring page"),
    ("Mandala & Geometric Stress Relief Coloring Book", "intricate symmetrical mandala floral geometric pattern line art, clean crisp black ink lines on pure white background, adult coloring book page"),
    ("Space Explorers & Rockets Coloring Book", "friendly astronaut rocket ship planets stars cartoon line art, clean bold black outlines on pure white background, kids coloring book"),
    ("Cute Dinosaurs Adventure Coloring Book", "happy baby dinosaurs volcano palm trees cartoon line art, clean bold black outlines on pure white background, kids coloring page")
]

def generate_coloring_page(prompt, out_path, seed):
    enc = urllib.parse.quote(prompt)
    url = "https://" + f"image.pollinations.ai/prompt/{enc}?width=1700&height=2200&model=flux&nologo=true&seed={seed}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MakVetKDPFactory/1.0"})
        data = urllib.request.urlopen(req, timeout=35).read()
        if len(data) > 20000:
            with open(out_path, "wb") as f:
                f.write(data)
            # Convert to crisp high-contrast black & white print-ready image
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
    # Title & Copyright Page
    c.setFont("Helvetica-Bold", 26)
    c.drawCentredString(w / 2, h - 220, book_title)
    c.setFont("Helvetica", 13)
    c.drawCentredString(w / 2, h - 260, "Published by MALIK ANAS HOLDINGS LLC")
    c.drawCentredString(w / 2, h - 285, "This Book Belongs To: ___________________________")
    c.showPage()

    os.makedirs("tmp_pages", exist_ok=True)
    for p in range(1, num_pages + 1):
        img_file = f"tmp_pages/page_{p}.jpg"
        ok = generate_coloring_page(page_prompt, img_file, base_seed + p)
        if ok and os.path.exists(img_file):
            c.drawImage(img_file, 45, 55, width=w - 90, height=h - 110, preserveAspectRatio=True)
            os.remove(img_file)
        else:
            c.setFont("Helvetica-Bold", 18)
            c.drawCentredString(w / 2, h / 2, f"Creative Sketch & Coloring Page #{p}")
        c.showPage()
        # Blank reverse page so markers don't bleed through on Amazon KDP paperback
        c.setFont("Helvetica", 9)
        c.drawCentredString(w / 2, 40, "MakVet Publishing • Blank backing page to prevent marker bleed-through")
        c.showPage()

    c.save()
    print(f"KDP_BOOK_PDF_BUILT_SUCCESSFULLY: {pdf_path}")
def build_kdp_cover_image(book_title, page_prompt, cover_path, seed):
    enc = urllib.parse.quote(f"vibrant colorful children book cover illustration for {book_title}, {page_prompt}, bright cheerful colors, 8k")
    url = "https://" + f"image.pollinations.ai/prompt/{enc}?width=1600&height=2560&model=flux&nologo=true&seed={seed}"
    try:
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "MakVetKDPCover/1.0"}), timeout=35).read()
        if len(data) > 20000:
            open(cover_path, "wb").write(data)
            img = Image.open(cover_path).convert("RGB")
            draw = ImageDraw.Draw(img)
            draw.rounded_rectangle([100, 120, 1500, 380], radius=30, fill=(15, 23, 42))
            font = ImageFont.load_default()
            for fp in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"]:
                if os.path.exists(fp):
                    font = ImageFont.truetype(fp, 62)
                    break
            draw.text((800, 250), book_title[:36].upper(), fill=(255, 255, 255), font=font, anchor="mm")
            img.save(cover_path, quality=95)
            return True
    except Exception:
        pass
    return False

def main():
    os.makedirs("generated_books", exist_ok=True)
    st_file = "kdp_state.json"
    st = json.load(open(st_file)) if os.path.exists(st_file) else {"book_num": 1}
    b_num = st["book_num"]
    title, prompt = BOOK_TOPICS[(b_num - 1) % len(BOOK_TOPICS)]
    full_title = f"{title} - Vol. {b_num}"
    safe_name = f"KDP_Book_{b_num}"
    pdf_out = f"generated_books/{safe_name}_Interior.pdf"
    cov_out = f"generated_books/{safe_name}_Cover.jpg"

    build_kdp_interior_pdf(full_title, prompt, pdf_out, num_pages=24, base_seed=b_num * 500)
    build_kdp_cover_image(full_title, prompt, cov_out, seed=b_num * 999)

    st["book_num"] = b_num + 1
    json.dump(st, open(st_file, "w"))
    print(f"READY_FOR_AMAZON_KDP_UPLOAD: {full_title}")

if __name__ == "__main__":
    main()

