# Keamanan

Bagaimana Nexy menjaga permukaan serangannya tetap kecil, versi apa yang diperlukan, dan cara memeriksa proyek.

## Lantai versi

Nexy bergantung pada FastAPI, Starlette, Jinja2, Vite dan React. Lantai adalah versi terendah yang diizinkan Nexy; masing-masing menjawab nasihat yang diterbitkan.

| Paket | Lantai | Mengapa |
|---|---|---|
| `starlette` | 1.3.1 | CVE-2026-48710 (BadHost, diperbaiki di 1.0.1): header `Host` yang dibuat mengubah jalur laporan Starlette ke middleware, yang melewati otorisasi yang tertulis di `request.url.path`; terdaftar sebagai dieksploitasi oleh CISA. CVE-2026-48817 dan CVE-2026-48818 (pengiriman permintaan, `StaticFiles` pada Windows, diperbaiki di 1.1.0), CVE-2026-54282 (jalur permintaan tidak divalidasi, 1.3.0) dan CVE-2026-54283 (batas `request.form()`, 1.3.1). |
| `python-dotenv` | 1.2.2 | CVE-2026-28684, di pembaca file `.env` `nx migrate` memuat |
| `fastapi` | 0.133.0 | rilis pertama yang menerima Starlette tetap |
| `jinja2` | 3.1.6 | pelarian sandbox melalui filter `attr` (CVE-2025-27516) |
| `vite` (proyek perancah) | 6.4.5 | `server.fs.deny` bypass (CVE-2026-53571 pada jalur alternatif Windows; GHSA-rq7h-c2jc-7f22, diperbaiki di 6.4.4; GHSA-8g5g-mxqh-grgj, bypass kueri yang dibawa sendiri oleh 6.4.4, diperbaiki di 6.4.5), dan nasihat `launch-editor` diperbaiki di 6.4.4 |
| `svelte` (proyek perancah) | 5.55.7 | enam nasihat XSS rendering server melalui atribut penyebaran, nama tag dinamis dan `bind:innerText` |
| `esbuild` (proyek perancah) | 0.28.1 | file sewenang-wenang dibaca melalui server pengembangan (GHSA-g7r4-m6w7-qqqr) |
| `react`, `react-dom` | 19.2.5 | nasihat tahun 2026 React berkaitan dengan paket `react-server-dom-*`, yang tidak digunakan Nexy; lantai membuat garis tetap ditambal |

`python scripts/audit_dependencies.py` memeriksa setiap lantai terhadap OSV setelah kuncian, di CI juga: penasehat baru di lantai gagal dalam audit.

Periksa versi penyelesaian Anda:

```bash
uv pip list | grep -i -E "starlette|fastapi|jinja2"
npm ls vite
```

## Aturan yang diikuti Nexy

- **Jangan pernah mempercayai header Host untuk jalurnya.** Nexy membaca `scope["path"]`, bukan `request.url.path`, di middlewarenya sendiri (direktori middleware). Lakukan hal yang sama pada milik Anda.
- **Hindari apa yang mencapai HTML.** Props diteruskan ke komponen klien, atribut `Link`, atribut `Image`, `Audio` dan `Video`, jangkar daftar isi, dan detail `HTTPException` semuanya lolos dari HTML. Templat `.nexy` lolos dari `{{ value }}` dengan sendirinya (`useAutoescape`, diaktifkan secara default); jangan pernah menulis `| safe` pada nilai yang berasal dari pengunjung atau database.
- **Titik akhir pengembang hanya bersifat loopback dan sempit.** Titik akhir render dev (`/__nexy__/render`) hanya menerima file di bawah `src/routes/` dengan ekstensi `.tsx` atau `.jsx`, dan hanya dapat dijangkau melalui server pengembang, yang menolak header `Host` asing.
- **Detail kesalahan tidak bocor.** Halaman kesalahan yang gagal hanya menampilkan kode status.
- **Jawaban produksi membawa header yang aman.** Kecuali kode Anda menetapkannya sendiri:

  | Header | Nilai | Apa yang dihentikan |
  |---|---|---|
  | `X-Content-Type-Options` | `nosniff` | sebuah unggahan dibaca sebagai skrip |
  | `Referrer-Policy` | `strict-origin-when-cross-origin` | situs lain melihat alamat lengkap |
  | `X-Frame-Options` | `SAMEORIGIN` | situs lain membingkai halaman untuk mengelabui klik |
  | `Permissions-Policy` | `camera=(), microphone=(), geolocation=()` | halaman yang menggunakannya sebelum aplikasi Anda memintanya |
  | `Cross-Origin-Opener-Policy` | `same-origin-allow-popups` | halaman yang dibuka oleh situs lain yang menyimpan tautan ke sana |
  | `Strict-Transport-Security` | `max-age=31536000` | HTTP biasa setelah kunjungan HTTPS pertama; hanya dikirim pada permintaan HTTPS |

  Header `Server` tidak terkirim. `Strict-Transport-Security` di belakang proxy yang mengakhiri TLS memerlukan header proxy agar dapat dipercaya, atau permintaannya terlihat seperti HTTP: setel di proxy saja. Tambahkan `Content-Security-Policy` di proxy atau middleware Anda: itu tergantung pada domain Anda.
- **Kecelakaan menunjukkan referensi, bukan kesalahan.** Lihat [Halaman kesalahan](../routing/fbr/errors/README.md#unhandled-exceptions).
- **Tidak ada `eval` dan tidak ada `shell=True` dalam kode Python Nexy.** Program eksternal dijalankan dengan daftar argumen.

## Apa yang diuji dengan masukan yang tidak bersahabat

Setiap baris adalah tes yang mengirimkan serangan dan memeriksa jawabannya. Jalankan dengan `python -m pytest tests/unit/nexy/routers -k "hostile or body_limit or security_headers"`.

| Apa | Apa yang dikirimkan tes tersebut | Jawaban yang diharapkan |
|---|---|---|
| File di `public/` | `..`, `%2e%2e`, `..%2f`, garis miring terbalik, tautan simbolik dari folder, file titik, byte nol | file tidak dilayani |
| Suatu tindakan yang dipanggil dari situs lain | sebuah `Origin` dari situs lain, `null`, domain serupa, `Sec-Fetch-Site: cross-site` | `403`, dan aksinya tidak berjalan |
| Halaman tempat formulir kembali | a `Referer` dari situs lain, `//host`, garis miring terbalik | pengalihan ke `/` |
| Tubuh tindakan yang rusak | JSON bersarang sedalam 100.000, array, JSON terpotong, byte tidak valid | `400` atau `422`, tidak pernah menjadi `500` |
| Tubuh yang melampaui batas | tubuh yang terpotong-potong, juga dengan `Content-Length` kecil di sampingnya | `413` |
| Header produksi | halaman, halaman yang menyetel headernya sendiri, permintaan melalui HTTPS dan melalui HTTP | tabel di atas |

Penolakan yang dulunya berupa `500` (byte nol di jalur `public/`, isi tindakan bertumpuk terlalu dalam) dan batas isi yang dapat dilewati oleh permintaan terpotong dengan `Content-Length` kecil ditemukan oleh pengujian ini dan diperbaiki.

## Tidak tercakup

Nexy tidak menambahkan token CSRF ke rute yang bukan tindakan: periksa `Origin` diri Anda di sana. Pembatasan tarif dinonaktifkan hingga Anda mengatur `useRateLimit`. Sesi menggunakan `secret_key` yang Anda berikan.

## Menjalankan audit

```bash
python scripts/audit_dependencies.py        # Python dependencies against the lock
npm audit                                    # in a scaffolded project
uv run bandit -r nexy -c .bandit             # static analysis of Nexy itself
```

Repositori Nexy sendiri menjalankan yang pertama dan ketiga dalam pemeriksaannya. Penasihat baru di lantai atas ditangani dengan menaikkan lantai di `pyproject.toml` atau di perancah `package.json`, lalu membuat ulang kuncinya.

## Menyebar dengan aman

- Setel `useTrustedHost` ke domain Anda: ia menolak header `Host` yang tidak diharapkan sebelum rute apa pun.
- Jangan mengekspos server pengembang Vite: `nx dev` simpan di loopback di belakang asal Nexy.
- `useDocs` adalah `"dev"` secara default: skema API dilayani oleh `nx dev` dan bukan dalam produksi. Setel ke `False` untuk menyembunyikannya dalam pengembangan juga.

Lihat [Middleware dan keamanan](../guides/middleware-and-security.md).

## Sumber

- [CVE-2026-48710 (BadHost) di Starlette](https://www.penligent.ai/hackinglabs/cve-2026-48710/)
- [Vite penasehat GHSA-fx2h-pf6j-xcff](https://github.com/advisories/GHSA-fx2h-pf6j-xcff) dan [GHSA-v2wj-q39q-566r](https://github.com/advisories/GHSA-v2wj-q39q-566r)
- [Jinja2 CVE-2025-27516](https://advisories.gitlab.com/pypi/jinja2/CVE-2025-27516/)
- [React paket server CVE-2026-44907](https://www.wiz.io/vulnerability-database/cve/cve-2026-44907)

## Langkah selanjutnya

- [Middleware dan keamanan](../guides/middleware-and-security.md)
- [Menyebarkan](../deployment/README.md)
- [Konfigurasi](config.md)
