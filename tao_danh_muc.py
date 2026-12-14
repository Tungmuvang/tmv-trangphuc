r"""Tạo kho trang phục online cho panel TMV Ảnh Thẻ.

Cách dùng:
  1. Bỏ file áo vào NguonAo\<Tên nhóm>\  (vd NguonAo\Áo nam\vest den 1.png)
     - Nhóm có thể theo kiểu TMV VIP: NguonAo\<Nhóm>\DATA (file gốc) + XEM (ảnh nhỏ)
     - Nhận: png, psd, jpg, jpeg, tif, tiff
  2. Chạy:  python tao_danh_muc.py
  3. Đẩy lên GitHub (git add . / commit / push) — thư mục NguonAo không bị đẩy.

Kết quả:
  data\<nhom>\<ten>.<ext>     file gốc, tên không dấu (đặt link được)
  thumbs\<nhom>\<ten>.jpg     ảnh nhỏ cao 260px
  catalog.json                danh mục panel đọc
"""
import hashlib
import json
import os
import re
import shutil
import sys
import unicodedata
from datetime import datetime

from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "NguonAo")
DATA = os.path.join(ROOT, "data")
THUMBS = os.path.join(ROOT, "thumbs")
EXTS = {".png", ".psd", ".jpg", ".jpeg", ".tif", ".tiff"}
VIEW_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
THUMB_H = 260
MAX_MB = 95  # GitHub chặn file > 100 MB


def slug(text):
    text = text.replace("đ", "d").replace("Đ", "D")
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-").lower()
    return text or "x"


def nice_name(stem):
    return re.sub(r"[_\-]+", " ", stem).strip()


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:10]


def make_thumb(src, dst):
    try:
        im = Image.open(src)
        im.load()
    except Exception as e:  # PSD lạ, TIFF hỏng…
        print("   ! không tạo được ảnh nhỏ:", os.path.basename(src), "-", e)
        return False
    im = im.convert("RGBA")
    w = max(1, round(im.width * THUMB_H / im.height))
    im = im.resize((w, THUMB_H), Image.LANCZOS)
    bg = Image.new("RGB", im.size, (233, 233, 233))
    bg.paste(im, mask=im.split()[3])
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    bg.save(dst, "JPEG", quality=82, optimize=True)
    return True


def files_in(folder, exts):
    out = []
    for n in sorted(os.listdir(folder), key=lambda s: [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]):
        p = os.path.join(folder, n)
        if os.path.isfile(p) and os.path.splitext(n)[1].lower() in exts:
            out.append(p)
    return out


def main():
    if not os.path.isdir(SRC):
        os.makedirs(SRC)
        print("Đã tạo thư mục NguonAo — bỏ áo vào NguonAo\\<Tên nhóm>\\ rồi chạy lại.")
        return
    for d in (DATA, THUMBS):
        if os.path.isdir(d):
            shutil.rmtree(d)
    groups = []
    used_gid = set()
    for gname in sorted(os.listdir(SRC)):
        gdir = os.path.join(SRC, gname)
        if not os.path.isdir(gdir):
            continue
        gid = slug(gname)
        while gid in used_gid:
            gid += "-2"
        used_gid.add(gid)
        sub = {n.upper(): os.path.join(gdir, n) for n in os.listdir(gdir) if os.path.isdir(os.path.join(gdir, n))}
        data_dir = sub.get("DATA", gdir)
        view_dir = sub.get("XEM")
        views = {}
        if view_dir:
            for v in files_in(view_dir, VIEW_EXTS):
                views[os.path.splitext(os.path.basename(v))[0].lower()] = v
        items, used = [], set()
        print(f"[{gname}]")
        for src in files_in(data_dir, EXTS):
            base = os.path.basename(src)
            stem, ext = os.path.splitext(base)
            mb = os.path.getsize(src) / 1048576
            if mb > MAX_MB:
                print(f"   ! bỏ qua {base}: {mb:.0f} MB > {MAX_MB} MB")
                continue
            sid = slug(stem)
            while sid in used:
                sid += "-2"
            used.add(sid)
            ext = ext.lower()
            rel_file = f"data/{gid}/{sid}{ext}"
            rel_thumb = f"thumbs/{gid}/{sid}.jpg"
            os.makedirs(os.path.join(DATA, gid), exist_ok=True)
            shutil.copy2(src, os.path.join(ROOT, rel_file))
            ok = make_thumb(views.get(stem.lower(), src), os.path.join(ROOT, rel_thumb))
            items.append({
                "name": nice_name(stem),
                "file": rel_file,
                "thumb": rel_thumb if ok else None,
                "size": os.path.getsize(src),
                "hash": md5(src),
            })
            print(f"   + {base}  ({mb:.1f} MB)")
        if items:
            groups.append({"id": gid, "name": gname, "items": items})
    catalog = {
        "version": 1,
        "updated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "groups": groups,
    }
    with open(os.path.join(ROOT, "catalog.json"), "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=1)
    total = sum(len(g["items"]) for g in groups)
    print(f"\nXong: {len(groups)} nhóm, {total} mẫu → catalog.json")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
