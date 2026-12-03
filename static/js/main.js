// ===== Menu untuk layar HP & tablet =====
const menuBtn = document.getElementById('menu-btn');
const nav = document.getElementById('nav');
if (menuBtn && nav) {
  menuBtn.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    menuBtn.classList.toggle('open', open);
    menuBtn.setAttribute('aria-expanded', open);
  });
  nav.addEventListener('click', (e) => {
    if (e.target.tagName === 'A') { nav.classList.remove('open'); menuBtn.classList.remove('open'); }
  });
}

const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// ===== Elemen muncul halus saat di-scroll =====
const io = new IntersectionObserver((entries) => {
  entries.forEach((e) => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  });
}, { threshold: 0.1 });
document.querySelectorAll('.reveal').forEach((el, i) => {
  el.style.transitionDelay = (i % 3) * 80 + 'ms';
  io.observe(el);
});

// ===== Foto profil: miring halus mengikuti kursor =====
if (!reduceMotion) {
  document.querySelectorAll('[data-tilt]').forEach((rig) => {
    rig.addEventListener('pointermove', (e) => {
      const r = rig.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width - 0.5;
      const y = (e.clientY - r.top) / r.height - 0.5;
      rig.style.setProperty('--ry', (x * 14).toFixed(2) + 'deg');
      rig.style.setProperty('--rx', (-y * 14).toFixed(2) + 'deg');
    });
    rig.addEventListener('pointerleave', () => {
      ['--rx', '--ry'].forEach((v) => rig.style.setProperty(v, '0'));
    });
  });
}

// ===== Filter projek berdasarkan kategori =====
const filters = document.querySelectorAll('.chip-btn');
filters.forEach((btn) => btn.addEventListener('click', () => {
  filters.forEach((b) => b.classList.remove('active'));
  btn.classList.add('active');
  const f = btn.dataset.filter;
  document.querySelectorAll('.work').forEach((w) => {
    w.hidden = !(f === 'all' || w.dataset.kat === f);
  });
}));

// ===== Dasbor admin: CRUD pengalaman lewat fetch() (hanya jalan di halaman admin) =====
if (document.getElementById('form-pengalaman')) {
  const $ = (s) => document.querySelector(s);
  const esc = (t) => String(t).replace(/[&<>"']/g,
    (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  let data = [];

  // sesi habis (401) -> kembali ke halaman login
  const cekSesi = (res) => { if (res.status === 401) { location.href = '/admin'; return false; } return true; };

  const tampil = () => {
    if (!data.length) {
      $('#daftar').innerHTML = '<div class="empty"><h2>Belum ada pengalaman</h2><p>Isi formulir di samping untuk menambahkan yang pertama.</p></div>';
      return;
    }
    $('#daftar').innerHTML = data.map((x) => `
      <article class="row" data-id="${x.id}">
        <span class="mono">${esc(x.period)}</span>
        <div>
          <h3>${esc(x.role)}</h3><p>${esc(x.desc)}</p>
          <div class="aksi"><button type="button" data-edit="${x.id}">Edit</button><button type="button" class="danger" data-del="${x.id}">Hapus</button></div>
        </div>
        <span class="pill">${esc(x.place)}</span>
      </article>`).join('');
  };

  const muat = async () => {
    const res = await fetch('/api/pengalaman');
    data = (await res.json()).data;
    tampil();
  };

  const resetForm = () => {
    $('#form-pengalaman').reset();
    $('#id').value = '';
    $('#judul-form').textContent = 'Tambah pengalaman';
    $('#tombol').textContent = 'Tambah';
    $('#batal').hidden = true;
  };

  $('#form-pengalaman').addEventListener('submit', async (e) => {
    e.preventDefault();
    const id = $('#id').value;
    const payload = { period: $('#period').value, role: $('#role').value,
                      place: $('#place').value, desc: $('#desc').value };
    const res = await fetch(id ? '/api/pengalaman/' + id : '/api/pengalaman', {
      method: id ? 'PUT' : 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!cekSesi(res)) return;
    const json = await res.json();
    if (res.ok) { resetForm(); muat(); }
    $('#pesan').textContent = json.pesan;
    $('#pesan').className = res.ok ? 'ok' : 'err';
  });

  $('#daftar').addEventListener('click', async (e) => {
    const idEdit = e.target.dataset.edit;
    const idDel = e.target.dataset.del;
    if (idEdit) {                                   // isi form dengan data lama (mode edit)
      const x = data.find((item) => item.id == idEdit);
      if (!x) return;
      $('#id').value = x.id;
      $('#period').value = x.period;
      $('#role').value = x.role;
      $('#place').value = x.place;
      $('#desc').value = x.desc;
      $('#judul-form').textContent = 'Edit pengalaman #' + x.id;
      $('#tombol').textContent = 'Simpan perubahan';
      $('#batal').hidden = false;
      $('#form-pengalaman').scrollIntoView({ behavior: 'smooth', block: 'center' });
    } else if (idDel) {
      if (!confirm('Hapus pengalaman #' + idDel + '?')) return;
      const res = await fetch('/api/pengalaman/' + idDel, { method: 'DELETE' });
      if (!cekSesi(res)) return;
      const json = await res.json();
      $('#pesan').textContent = json.pesan;
      $('#pesan').className = res.ok ? 'ok' : 'err';
      muat();
    }
  });

  $('#batal').addEventListener('click', resetForm);
  muat();
}