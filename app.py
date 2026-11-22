from flask import Flask, render_template

app = Flask(__name__)

# ISI PORTOFOLIO -- GANTI SEMUA DENGAN DATAMU SENDIRI
PROFILE = {
    "name": "Nama Kamu",
    "nim": "123456789",
    "tagline": "Mahasiswa Informatika",
    "intro": "Aku lagi belajar bikin web pakai Flask, HTML, dan CSS.",
    "bio": "Halo! Aku mahasiswa Informatika yang lagi seru-serunya belajar "
           "pemrograman web. Aku suka ngulik hal baru, apalagi kalau hasilnya "
           "bisa langsung kelihatan di browser.",
    "quote": "Pelan-pelan asal jalan terus.",
    "email": "emailkamu@gmail.com",
    "location": "Surakarta, Jawa Tengah",
}

EDUCATION = [
    {"period": "2024 - Sekarang", "school": "Nama Universitas",
     "detail": "S1 Informatika",
     "desc": "Belajar pemrograman web, basis data, dan jaringan komputer."},
    {"period": "2021 - 2024", "school": "Nama SMA/SMK",
     "detail": "Jurusan IPA / TKJ / RPL",
     "desc": "Mulai kenal komputer dan pemrograman dasar."},
]

EXPERIENCE = [
    {"period": "2025", "role": "Asisten Praktikum / Anggota Organisasi",
     "place": "Nama Organisasi / Instansi",
     "desc": "Tulis apa yang kamu kerjakan dan hasil yang kamu dapat."},
    {"period": "2024", "role": "Peserta Kepanitiaan",
     "place": "Nama Acara",
     "desc": "Ceritakan peran dan tanggung jawabmu di sini."},
]

SKILLS = [
    {"name": "HTML & CSS", "level": 85},
    {"name": "Python", "level": 75},
    {"name": "Flask", "level": 70},
    {"name": "Git & GitHub", "level": 60},
]

PROJECTS = [
    {"title": "Web Portofolio", "tags": ["Flask", "HTML/CSS"],
     "desc": "Portofolio pribadi multi-halaman, dibuat pakai Flask dan CSS murni."},
    {"title": "Hello Flask", "tags": ["Python", "Flask"],
     "desc": "Web app pertamaku: route sederhana yang jalan di browser."},
]

SOCIALS = [
    {"name": "Email", "value": PROFILE["email"], "url": "mailto:" + PROFILE["email"]},
    {"name": "GitHub", "value": "github.com/username-kamu", "url": "https://github.com/"},
    {"name": "Instagram", "value": "@username.kamu", "url": "https://instagram.com/"},
    {"name": "LinkedIn", "value": "linkedin.com/in/username-kamu", "url": "https://linkedin.com/"},
]

NAV = [
    ("home", "Home"),
    ("profil", "Profil"),
    ("pendidikan", "Pendidikan"),
    ("pengalaman", "Pengalaman"),
    ("projek", "Projek"),
    ("kontak", "Kontak"),
]


@app.context_processor
def inject_globals():
    """Data yang otomatis tersedia di semua template."""
    return {"profile": PROFILE, "nav": NAV}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/profil")
def profil():
    return render_template("profil.html", skills=SKILLS)


@app.route("/pendidikan")
def pendidikan():
    return render_template("pendidikan.html", education=EDUCATION)


@app.route("/pengalaman")
def pengalaman():
    return render_template("pengalaman.html", experience=EXPERIENCE)


@app.route("/projek")
def projek():
    return render_template("projek.html", projects=PROJECTS)


@app.route("/kontak")
def kontak():
    return render_template("kontak.html", socials=SOCIALS)


if __name__ == "__main__":
    app.run(debug=True)