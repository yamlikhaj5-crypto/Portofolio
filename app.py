from email.mime import image
import os
import re
from functools import wraps

from flask import (Flask, flash, jsonify, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
# Ganti lewat environment variable saat deploy (jangan commit rahasia asli).
app.secret_key = os.environ.get("SECRET_KEY", "kunci-rahasia-portofolio")

# =====================================================
# AKUN ADMIN
# Default: username "admin" / password "admin123"
# GANTI sebelum dipublikasikan, misalnya lewat environment:
#   ADMIN_USERNAME=li   ADMIN_PASSWORD=passwordkuat
# =====================================================
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "Li")
ADMIN_PASSWORD_HASH = generate_password_hash(os.environ.get("ADMIN_PASSWORD", "l_1"))

# =====================================================
# ISI PORTOFOLIO -- GANTI SEMUA DENGAN DATAMU SENDIRI
# =====================================================
PROFILE = {
    "name": "Li",
    "tagline": "Li",
    "hero": {"l1": "Langkah kecil,", "l2": "cerita", "accent": "besar."},
    "intro": "mahasiswa yang senang mencoba hal baru, mengabadikan cerita, dan terus berkembang lewat setiap pengalaman.",
    "bio": "Aku mahasiswa Informatika yang suka ngulik hal baru. "
           "Lagi fokus belajar design, editing video, dan membuat web sederhana menggunakan Flask. ",
    "quote": "Pelan-pelan asal jalan terus.",
    "email": "yamlikhaj5@gmail.com",
    "location": "Yogyakarta",
    "asal" : "Salatiga, Jawa Tengah",
}

EDUCATION = [
    {"period": "2025 - Sekarang", "school": "Universitas Nahdlatul Ulama Yogyakarta", "detail": "S1 Informatika",
     "desc": "Belajar pemrograman web, basis data, dan jaringan komputer."},
    {"period": "2022 - 2025", "school": "MA Banat Tajull Ulum", "detail": "Jurusan IPA",
     "desc": "Belajar tentang banyak hal, mulai tertarik dengan dunia informatika dan pemrograman."},
]

# Data pengalaman disimpan di memori (hilang kalau server restart, wajar untuk P07).
EXPERIENCE = [
    {"id": 1, "period": "2025", "role": "Panitia Pameran", "place": "Ruang Riung",
     "desc": "Bertugas mengarahkan pengunjung dan menjelaskan proyek yang dipamerkan."},
    {"id": 2, "period": "2025", "role": "Peserta Kepanitiaan", "place": "PSM UNUYO",
     "desc": "Sebagai divisi konten kreator yang bertugas dalam pengambilan video dan foto kegiatan kampus, serta editing video untuk keperluan dokumentasi."},
]

SKILLS = [
    {"name": "Design", "level": 85},
    {"name": "HTML/CSS", "level": 75},
    {"name": "Data Science", "level": 70},
    {"name": "Python", "level": 80},
    {"name": "Game", "level": 90},
]

# "image": isi nama file di static/images/ (mis. "projek1.jpg") untuk mengganti gambar contoh.
PROJECTS = [
    {"id": 1, "judul": "Web Portofolio", "kategori": "Web Design", "tahun": 2026, "tone": 1,
     "deskripsi": "Portofolio pribadi multi-halaman, dibuat dengan Flask dan CSS murni.",
     "tags": ["Flask", "HTML/CSS"], "image": "porto.png"},
    {"id": 2, "judul": "Web El_Kaff", "kategori": "Web Design", "tahun": 2026, "tone": 2,
     "deskripsi": "Web app pertamaku: route sederhana yang jalan di browser.",
     "tags": ["Python", "Flask"], "image": "elkaff.png"},
    {"id": 3, "judul": "Video Edukasi", "kategori": "Video", "tahun": 2026, "tone": 3,
     "deskripsi": "Video edukasi tentang dampak paparan radiasi gadget terhadap kesehatan dan pentingnya menggunakan gadget dengan bijak.",
     "tags": ["Capcut"], "image": "mulmet.png"},
    {"id": 4, "judul": "Design Karakter", "kategori": "Design", "tahun": 2026, "tone": 4,
    "deskripsi": "Pembuatan icon karakter untuk proyek UI/UX, menggunakan ibisPaint X.",
    "tags": ["ibisPaint X"], "image": "slime.png"},
]

SOCIALS = [
    {"name": "Email", "value": "yamlikhaj5@gmail.com", "url": "https://mail.google.com/mail/?view=cm&to=yamlikhaj5@gmail.com"},
    {"name": "GitHub", "value": "yamlikhaj5-crypto", "url": "https://github.com/"},
    {"name": "Instagram", "value": "li_kha990", "url": "https://www.instagram.com/li_kha990?srtk=bXhhcHJtZzQ5c3l1"},
    {"name": "Discord", "value": "li_990", "url": "https://discord.gg/JCdZacBp"},
]

NAV = [
    ("home", "Home"),
    ("profil", "Profil"),
    ("projek", "Projek"),
    ("kontak", "Kontak"),
]

PESAN_MASUK = []                      # pesan dari form kontak (disimpan sementara)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def cari_pengalaman(item_id):
    """Cari pengalaman berdasarkan id, kembalikan None kalau tidak ada."""
    return next((x for x in EXPERIENCE if x["id"] == item_id), None)


def cari_projek(projek_id):
    """Cari projek berdasarkan id, kembalikan None kalau tidak ada."""
    return next((p for p in PROJECTS if p["id"] == projek_id), None)


def api_admin_required(view):
    """Endpoint API tulis (POST/PUT/DELETE): balas 401 JSON kalau belum login."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return jsonify({"status": "error", "pesan": "Harus login sebagai admin"}), 401
        return view(*args, **kwargs)
    return wrapper


@app.context_processor
def inject_globals():
    return {"profile": PROFILE, "nav": NAV, "counts": {"projek": len(PROJECTS)},
            "is_admin": bool(session.get("admin"))}


# ================= HALAMAN BIASA (P03 - P04) =================
@app.route("/")
def home():
    return render_template("index.html", projects=PROJECTS[:3])


@app.route("/profil")
def profil():
    # Satu halaman berisi: profil, keahlian, pendidikan, dan pengalaman.
    return render_template("profil.html", skills=SKILLS, education=EDUCATION, experience=EXPERIENCE)


@app.route("/pendidikan")
def pendidikan():
    return redirect(url_for("profil") + "#pendidikan")


@app.route("/pengalaman")
def pengalaman():
    return redirect(url_for("profil") + "#pengalaman")


@app.route("/projek")
def projek():
    return render_template("projek.html", projects=PROJECTS)


# ================= ADMIN: LOGIN + DASBOR DALAM SATU HALAMAN =================
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":                      # kirim form login
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if username == ADMIN_USERNAME and check_password_hash(ADMIN_PASSWORD_HASH, password):
            session.clear()
            session["admin"] = True
            flash("Login berhasil. Selamat datang, admin!", "success")
        else:
            flash("Username atau password salah.", "danger")
        return redirect(url_for("admin"))
    # belum login -> admin.html menampilkan form login; sudah login -> dasbor CRUD
    return render_template("admin.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Kamu sudah logout.", "success")
    return redirect(url_for("home"))


# ================= ROUTING DINAMIS (P05) =================
@app.route("/projek/<int:id>")                 # converter int
def detail_projek(id):
    return render_template("projek.html", projects=PROJECTS, detail=True, projek=cari_projek(id), id=id)


# ================= KONTAK + SAPAAN (rute dinamis, converter string) =================
@app.route("/kontak")
@app.route("/halo/<nama>")                     # converter string (default) -> sapaan di atas kontak
def kontak(nama=None):
    return render_template("kontak.html", socials=SOCIALS, nama=nama)


# ================= REST API CRUD PENGALAMAN (P07) =================
# GET terbuka untuk umum; POST / PUT / DELETE hanya untuk admin yang sudah login.
@app.route("/api/pengalaman", methods=["GET"])
def api_semua():
    return jsonify({"status": "sukses", "total": len(EXPERIENCE), "data": EXPERIENCE}), 200


@app.route("/api/pengalaman/<int:item_id>", methods=["GET"])
def api_satu(item_id):
    item = cari_pengalaman(item_id)
    if not item:
        return jsonify({"status": "error", "pesan": "Pengalaman tidak ditemukan"}), 404
    return jsonify({"status": "sukses", "data": item}), 200


@app.route("/api/pengalaman", methods=["POST"])
@api_admin_required
def api_tambah():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"status": "error", "pesan": "Body JSON wajib dikirim"}), 400
    role = str(data.get("role", "")).strip()
    if not role:
        return jsonify({"status": "error", "pesan": "Posisi / peran wajib diisi"}), 400
    baru = {
        "id": max((x["id"] for x in EXPERIENCE), default=0) + 1,
        "period": str(data.get("period", "")).strip(),
        "role": role,
        "place": str(data.get("place", "")).strip(),
        "desc": str(data.get("desc", "")).strip(),
    }
    EXPERIENCE.append(baru)
    return jsonify({"status": "sukses", "pesan": "Pengalaman berhasil ditambahkan", "data": baru}), 201


@app.route("/api/pengalaman/<int:item_id>", methods=["PUT"])
@api_admin_required
def api_ubah(item_id):
    item = cari_pengalaman(item_id)
    if not item:
        return jsonify({"status": "error", "pesan": "Pengalaman tidak ditemukan"}), 404
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"status": "error", "pesan": "Body JSON wajib dikirim"}), 400
    if "role" in data and not str(data["role"]).strip():
        return jsonify({"status": "error", "pesan": "Posisi / peran tidak boleh kosong"}), 400
    for kolom in ("period", "role", "place", "desc"):
        if kolom in data:
            item[kolom] = str(data[kolom]).strip()
    return jsonify({"status": "sukses", "pesan": "Pengalaman berhasil diperbarui", "data": item}), 200


@app.route("/api/pengalaman/<int:item_id>", methods=["DELETE"])
@api_admin_required
def api_hapus(item_id):
    item = cari_pengalaman(item_id)
    if not item:
        return jsonify({"status": "error", "pesan": "Pengalaman tidak ditemukan"}), 404
    EXPERIENCE.remove(item)
    return jsonify({"status": "sukses", "pesan": "Pengalaman berhasil dihapus"}), 200


if __name__ == "__main__":
    app.run(debug=True)