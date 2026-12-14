r"""Đóng gói tài nguyên trang phục thành zip từng nhóm cho panel TMV Ảnh Thẻ.

Nguồn có cấu trúc kiểu TMV VIP:
  <nguồn>\AONAM\DATA\<tab con>\*.png|psd
  <nguồn>\AONAM\XEM\<tab con>\*.png|jpg   (ảnh nhỏ, cùng tên)

Chạy:
  python tao_goi.py "E:\New folder\TMVDATA\ANHTHE"                 (đóng tất cả nhóm)
  python tao_goi.py "E:\...\ANHTHE" --nhom AONAM,AODAI             (chỉ vài nhóm)
  python tao_goi.py "E:\...\ANHTHE" --toi-da 6                     (mỗi nhóm chỉ lấy 6 mẫu, để thử)
  thêm --dang  để đưa luôn các zip lên GitHub Releases (tag "goi") và push packs.json

Kết quả:
  goi\<NHOM>.zip   zip không nén (ảnh PNG/PSD vốn đã nén) — panel tự giải nén
  packs.json       danh sách gói panel đọc
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "goi")
REPO = "Tungmuvang/tmv-trangphuc"
TAG = "goi"
EXTS = {".png", ".psd", ".jpg", ".jpeg", ".tif", ".tiff"}
MAX_ZIP = 1900 * 1024 * 1024  # GitHub Releases: tối đa 2 GB / file

NAMES = {
    "AONAM": "Áo nam", "AONU": "Áo nữ", "AODAI": "Áo dài", "HOCSINH": "Học sinh",
    "QUANPHUC": "Quân phục", "CAUVAI": "Cầu vai", "THAYCHUA": "Thầy chùa", "CUBA": "Cụ bà",
    "TOC": "Tóc", "TRANGSUC": "Trang sức", "CANHAN1": "Cá nhân 1", "CANHAN2": "Cá nhân 2",
    "MORONG1": "Mở rộng 1", "MORONG2": "Mở rộng 2",
}


# Nhóm không phát hành (đã gỡ khỏi kho theo yêu cầu, 14/12/2026)
BO_QUA = {"CANHAN1", "CANHAN2"}


def natkey(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def walk_files(folder):
    out = []
    for r, _, fs in os.walk(folder):
        for f in fs:
            if os.path.splitext(f)[1].lower() in EXTS:
                out.append(os.path.join(r, f))
    return sorted(out, key=lambda p: natkey(os.path.relpath(p, folder)))


def stem_rel(path, base):
    rel = os.path.relpath(path, base)
    return os.path.splitext(rel)[0].lower()


def build_group(src_root, group, limit):
    gdir = os.path.join(src_root, group)
    data_dir, xem_dir = os.path.join(gdir, "DATA"), os.path.join(gdir, "XEM")
    if not os.path.isdir(data_dir):
        return None
    data = walk_files(data_dir)
    if limit:
        data = data[:limit]
    if not data:
        return None
    xem = {}
    if os.path.isdir(xem_dir):
        for v in walk_files(xem_dir):
            xem[stem_rel(v, xem_dir)] = v
    pairs, used_xem = [], set()
    for d in data:
        pairs.append((d, os.path.relpath(d, src_root)))
        v = xem.get(stem_rel(d, data_dir))
        if v and v not in used_xem:  # 2 file DATA khác đuôi có thể dùng chung 1 ảnh XEM
            used_xem.add(v)
            pairs.append((v, os.path.relpath(v, src_root)))
    os.makedirs(OUT, exist_ok=True)
    zpath = os.path.join(OUT, group + ".zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_STORED) as z:
        for full, rel in pairs:
            z.write(full, rel.replace("\\", "/"))
    size = os.path.getsize(zpath)
    if size > MAX_ZIP:
        print(f"   ! {group}.zip {size/1048576:.0f} MB > 1.9 GB — chia nhỏ nhóm này")
    h = hashlib.md5()
    with open(zpath, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return {
        "id": group,
        "name": NAMES.get(group, group.title()),
        "file": group + ".zip",
        "url": f"https://github.com/{REPO}/releases/download/{TAG}/{group}.zip",
        "size": size,
        "count": len(data),
        "version": h.hexdigest()[:10],
    }


def run(cmd):
    print(">", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=ROOT)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("nguon")
    ap.add_argument("--nhom", default="")
    ap.add_argument("--toi-da", type=int, default=0)
    ap.add_argument("--dang", action="store_true")
    a = ap.parse_args()
    groups = [g for g in sorted(os.listdir(a.nguon)) if os.path.isdir(os.path.join(a.nguon, g))]
    groups = [g for g in groups if g.upper() not in BO_QUA]
    if a.nhom:
        want = [x.strip().upper() for x in a.nhom.split(",")]
        groups = [g for g in groups if g.upper() in want]
    packs = []
    for g in groups:
        p = build_group(a.nguon, g, a.toi_da)
        if p:
            packs.append(p)
            print(f"[{g}] {p['count']} mẫu  {p['size']/1048576:.1f} MB")
        else:
            print(f"[{g}] trống — bỏ qua")
    # giữ các gói cũ không đóng lại lần này (khi dùng --nhom)
    old_path = os.path.join(ROOT, "packs.json")
    if a.nhom and os.path.exists(old_path):
        with open(old_path, encoding="utf-8") as f:
            old = json.load(f).get("packs", [])
        done = {p["id"] for p in packs}
        packs = sorted([p for p in old if p["id"] not in done] + packs, key=lambda p: natkey(p["id"]))
    data = {"version": 1, "updated": datetime.now().strftime("%Y-%m-%d %H:%M"), "packs": packs}
    with open(os.path.join(ROOT, "packs.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"\nXong: {len(packs)} gói → goi\\ và packs.json")
    if a.dang:
        if subprocess.run(["gh", "release", "view", TAG, "-R", REPO], cwd=ROOT,
                          capture_output=True).returncode != 0:
            run(["gh", "release", "create", TAG, "-R", REPO, "-t", "Gói trang phục",
                 "-n", "Các gói zip panel TMV Ảnh Thẻ tải về."])
        run(["gh", "release", "upload", TAG, "-R", REPO, "--clobber"]
            + [os.path.join("goi", p["id"] + ".zip") for p in packs if os.path.exists(os.path.join(OUT, p["id"] + ".zip"))])
        run(["git", "add", "packs.json"])
        run(["git", "commit", "-m", "Cập nhật packs.json"])
        run(["git", "push"])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
