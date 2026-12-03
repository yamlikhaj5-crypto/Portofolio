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
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD_HASH = generate_password_hash(os.environ.get("ADMIN_PASSWORD", "admin123"))

# =====================================================
# ISI PORTOFOLIO -- GANTI SEMUA DENGAN DATAMU SENDIRI
# =====================================================
PROFILE = {
    "name": "Li",
    "tagline": "Mahasiswa Informatika · UNUYO",
    "hero": {"l1": "Membangun", "l2": "web yang", "accent": "berarti."},
    "intro": "suka mencoba hal baru dan mengubah ide sederhana menjadi karya yang bisa dinikmati banyak orang.",
    "bio": "Aku mahasiswa Informatika yang senang mencoba hal baru, berkarya, dan terus belajar. Buatku, setiap pengalaman selalu punya cerita dan pelajaran menarik.",
    "quote": "Terus melangkah, terus bertumbuh.",
    "email": "yamlikhaj5@gmail.com",
    "location": "Yogyakarta",
    "asal" : "Salatiga, Jawa Tengah",
}

EDUCATION = [
    {"period": "2025 - Sekarang", "school": "Universitas Nahdlatul Ulama Yogyakarta", "detail": "S1 Informatika",
     "desc": "Belajar pemrograman web, basis data, dan jaringan komputer."},
    {"period": "2021 - 2024", "school": "Nama SMA/SMK", "detail": "Jurusan IPA",
     "desc": "Mengembangkan rasa ingin tahu dan belajar memahami banyak hal."},
]

# Data pengalaman disimpan di memori (hilang kalau server restart, wajar untuk P07).
EXPERIENCE = [
    {"id": 1, "period": "2025", "role": "Anggota Organisasi", "place": "Nama Organisasi",
     "desc": "Belajar bekerja sama, berbagi ide, dan ikut menyukseskan kegiatan bersama."},
    {"id": 2, "period": "2024", "role": "Panitia Kegiatan", "place": "Nama Acara",
     "desc": "Ikut menyiapkan acara dan memastikan setiap kegiatan berjalan lancar."},
]

SKILLS = [
    {"name": "Gambar", "level": 85},
    {"name": "Motor", "level": 75},
    {"name": "Mobil", "level": 70},
    {"name": "Game", "level": 90},
]

# "image": isi nama file di static/images/ (mis. "projek1.jpg") untuk mengganti gambar contoh.
PROJECTS = [
    {"id": 1, "judul": "Cerita Perjalananku", "kategori": "Karya Pilihan", "tahun": 2026, "tone": 1,
     "deskripsi": "Ruang kecil untuk berbagi cerita, perjalanan, dan karya yang paling berkesan.",
     "tags": ["Kreatif", "Personal"], "image": None},
    {"id": 2, "judul": "Hari yang Berkesan", "kategori": "Cerita", "tahun": 2026, "tone": 2,
     "deskripsi": "Catatan tentang momen sederhana yang selalu punya arti tersendiri.",
     "tags": ["Cerita", "Kenangan"], "image": None},
    {"id": 3, "judul": "Langkah Kecil", "kategori": "Perjalanan", "tahun": 2025, "tone": 3,
     "deskripsi": "Setiap langkah kecil jadi bagian penting dari proses bertumbuh.",
     "tags": ["Perjalanan", "Belajar"], "image": None},
    {"id": 4, "judul": "Tentang Keluarga", "kategori": "Kisah", "tahun": 2025, "tone": 4,
     "deskripsi": "Orang-orang terdekat yang selalu menjadi sumber semangat dan inspirasi.",
     "tags": ["Keluarga", "Inspirasi"], "image": None},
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
        return jsonify({"status": "error", "pesan": "Posisi atau peran wajib diisi"}), 400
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
        return jsonify({"status": "error", "pesan": "Posisi atau peran tidak boleh kosong"}), 400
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