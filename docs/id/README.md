# Dokumentasi Nexy

**Kerangka kerja Python untuk aplikasi web fullstack.**

Nexy menempatkan halaman dan API Anda dalam satu proyek Python, dilayani oleh satu server. Versi 2.2 dibangun di atas FastAPI: setiap rute API adalah rute FastAPI, tercantum dalam skema OpenAPI yang ditampilkan Scalar di `/docs`.

- **Python terlebih dahulu.** Halaman, titik akhir, formulir, dan tindakan adalah Python, dan sebuah halaman tidak memerlukan JavaScript.
- **Frontend bila Anda menginginkannya.** React, Vue, Svelte, Solid atau Preact, untuk satu komponen atau untuk keseluruhan situs.
- **Satu file, satu URL.** File di bawah `src/routes/` adalah rute: `.nexy` adalah halaman, `.py` adalah titik akhir API.
- **Ruang untuk berkembang.** Mulailah dengan satu file; pindah ke modul, atau colokkan router FastAPI yang ada, saat proyek berkembang.

Baru di sini? Baca [Apa itu Nexy?](getting-started/what-is-nexy.md), lalu [Mulai cepat](getting-started/quick-start.md).

## Memulai

### Langkah pertama
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Apa itu Nexy?](getting-started/what-is-nexy.md) | Ketahui apa itu Nexy, apa yang dibangunnya, dan apa yang Anda dapatkan |
| [Instalasi](getting-started/installation.md) | Instal uv dan Nexy CLI, lalu buat proyek pertama Anda |
| [Mulai cepat](getting-started/quick-start.md) | Buat proyek, jalankan dengan live reload, dan bangun untuk produksi |
| [Tutorial](getting-started/tutorial.md) | Buat aplikasi catatan selangkah demi selangkah, satu bagian yang dapat dijalankan dalam satu waktu |

### Pahami modelnya
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Konsep inti](getting-started/core-concepts.md) | Dapatkan model mental: rute, halaman, tampilan, komponen, penangan, titik akhir |
| [Struktur proyek](getting-started/project-structure.md) | Ketahui kegunaan setiap folder dan file dalam suatu proyek |
| [Pilih router](routing/README.md) | Pilih router berbasis file, modular, atau khusus |
| [Pilih format tampilan](views/README.md) | Pilih `.nexy`, Markdown atau kerangka klien untuk sebuah halaman |

## tutorial

### Unit 1: dasar-dasarnya
| Halaman | Apa yang akan Anda bangun |
|---|---|
| [1. Buat proyek](tutorial/create-the-project.md) | Buat proyek catatan dan jalankan di browser |
| [2. Halaman dan tata letak](tutorial/pages-and-layouts.md) | Tambahkan halaman catatan dan ubah tata letak di sekitarnya |
| [3. Rute dinamis dan API](tutorial/dynamic-routes.md) | Berikan URL pada setiap catatan dan sajikan catatan tersebut sebagai JSON |
| [4. Komponen](tutorial/components.md) | Ubah setiap not menjadi komponen `.nexy` yang dapat digunakan kembali |

### Satuan 2: data
| Halaman | Apa yang akan Anda bangun |
|---|---|
| [5. Simpan catatan di SQLite](tutorial/store-the-notes.md) | Tambahkan model, migrasi dan seed, dan baca catatan dari database |
| [6. Membuat catatan dari formulir](tutorial/create-a-note.md) | Posting formulir ke Tindakan yang menyimpan catatan |
| [7. Tampilkan kesalahan validasi](tutorial/validation-errors.md) | Tolak catatan kosong dan katakan alasannya di atas formulir |
| [8. Mengedit dan menghapus catatan](tutorial/edit-and-delete.md) | Tambahkan formulir yang berubah dan hapus catatan |
| [9. Beri nomor halaman pada catatan](tutorial/paginate-the-notes.md) | Tampilkan lima catatan sekaligus, dengan tautan antar halaman |

### Unit 3: pengguna
| Halaman | Apa yang akan Anda bangun |
|---|---|
| [10. Buat akun dan masuk](tutorial/accounts.md) | Daftar, masuk dan keluar, dengan cookie sesi |
| [11. Berikan catatan masing-masing pengguna](tutorial/own-notes.md) | Ikat setiap catatan ke penggunanya dan jaga halaman, Tindakan, dan API |
| [12. Reset password yang terlupa melalui email](tutorial/password-reset.md) | Kirim tautan yang ditandatangani melalui email yang berfungsi sekali, selama satu jam |

### Unit 4: interaktivitas
| Halaman | Apa yang akan Anda bangun |
|---|---|
| [13. Cari catatan saat Anda mengetik](tutorial/search-the-notes.md) | Filter setiap catatan di browser dengan pulau React. |
| [14. Centang catatan tanpa memuat ulang halaman](tutorial/tick-a-note.md) | Tandai catatan selesai dengan formulir yang dikirimkan beberapa baris JavaScript pada tempatnya |

## Perutean

### Berbasis file {fbr}
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Perutean berbasis file](routing/fbr/README.md) | Ubah jalur file menjadi URL |
| [Halaman](routing/fbr/pages/README.md) | Tulis satu halaman |
| [Rute dinamis](routing/fbr/pages/dynamic-routes.md) | Gunakan `[slug]`, `[...path]` dan grup rute |
| [Metadata halaman](routing/fbr/pages/metadata.md) | Menetapkan judul, deskripsi, dan berbagi gambar halaman {new} |
| [Tata Letak](routing/fbr/layouts/README.md) | Bagikan bingkai antar halaman |
| [Warisan](routing/fbr/inheritance.md) | Baca urutan resolusi tata letak, dependensi, dan halaman kesalahan |
| [Mode server dan mode klien](routing/fbr/modes.md) | `useCSR`, dan apa yang dimungkinkan oleh setiap mode |
| [Menghubungkan dan menavigasi](routing/fbr/navigation/linking-and-navigating.md) | Tautkan halaman, navigasikan di klien, ambil terlebih dahulu |
| [Cara kerja transisi halaman](routing/fbr/navigation/page-transitions.md) | Menganimasikan navigasi klien dengan View Transitions API browser |
| [Kait](routing/fbr/navigation/hooks.md) | Baca jalur, kueri, cookie, dan sesi |

### Penangan dan kesalahan {fbr}
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Penangan rute](routing/fbr/handlers/README.md) | Tambahkan titik akhir Python |
| [Validasi dan kesalahan](routing/fbr/handlers/validation-and-errors.md) | Jawab `422` dan `404`, dan angkat `HTTPException` |
| [WebSocket penangan](routing/fbr/realtime/websocket.md) | Tangani koneksi `SOCKET` |
| [Ketergantungan dan penjaga](routing/fbr/dependencies/README.md) | Jalankan `dependencies.py` sebelum handler, dan warisi |
| [File middleware](routing/fbr/middleware/README.md) | Bungkus permintaan dengan `middleware.py`, yang diwarisi berdasarkan direktori |
| [Halaman kesalahan](routing/fbr/errors/README.md) | Jawab dengan kesalahan `notfound.nexy`, `errors.nexy` dan JSON |
| [Halaman kesalahan per folder](routing/fbr/errors/folder-pages.md) | Kasus tepi: kesalahan dari sub-folder |

### Router modular {modular}
Pengontrol dan modul.
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Perutean modular](routing/modular/README.md) | Pasang pengontrol dan modul |
| [Injeksi ketergantungan](routing/modular/dependency-injection.md) | Tentukan layanan, cakupannya, dan wadahnya |
| [Penjaga dan metadata](routing/modular/guards-and-metadata.md) | Lindungi dan dokumentasikan rute |
| [Router modular vs NestJS](routing/modular/vs-nestjs.md) | Perbandingan dengan NestJS |

### Integrasi router khusus {custom}
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Perutean khusus](routing/custom/README.md) | Sertakan aplikasi FastAPI yang sudah ada |

## Bagian depan

### Kontrak bersama
| Halaman | Apa yang didefinisikannya |
|---|---|
| [Tindakan dan navigasi](views/frontend/actions-and-navigation.md) | Panggil Tindakan yang diketik, tautkan halaman, baca URL-nya |
| [Mengambil data dalam sebuah komponen](views/frontend/fetch-data.md) | `useFetch`: membaca JSON dari suatu rute, membagikannya, menyegarkannya |

### Tampilan Nexy
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [file .nexy](views/nexy/README.md) | Tulis halaman dengan Python, Jinja2 dan props |
| [Komponen](views/nexy/components.md) | Gunakan `Image`, `Link`, `Audio`, `Video` dan `Import` |

### Halaman dan tata letak dalam file {fbr,custom}
| Halaman | Apa yang didefinisikannya |
|---|---|
| [Halaman depan](views/frontend/pages.md) | Satu file, satu rute: props, rendering, metadata |
| [Tata letak bagian depan](views/frontend/layouts.md) | Shell dokumen, sarangnya, dan apa yang tidak bisa dilakukan oleh tata letak |
| [tata letak.nexy](views/nexy/layouts.md) | Tulis tata letak mode server |
| [Markdown dan MDX](views/nexy/markdown.md) | Tulis halaman konten |

### Perbedaan kerangka
| Halaman | Perubahan apa |
|---|---|
| [React perbedaan](views/react/differences.md) | Komponen, pengait dan `layout.tsx` {new} |
| [Vue perbedaan](views/vue/differences.md) | SFC, referensi dan `layout.vue` {new} |
| [Svelte perbedaan](views/svelte/differences.md) | Rune, toko dan `layout.svelte` {new} |
| [Solid perbedaan](views/solid/differences.md) | Sinyal, pengakses dan `layout.tsx` {new} |
| [Preact perbedaan](views/preact/differences.md) | Kait, sinyal dan `layout.tsx` {new} |

## Render

### Mode
| Halaman | Apa yang akan Anda putuskan |
|---|---|
| [Merender](rendering/README.md) | Mode rendering mana yang sesuai dengan halaman |
| [RSK](rendering/ssr.md) | Render server, default |
| [Kepulauan](rendering/islands.md) | Hidrasi saat idle, terlihat, atau permintaan media |

### Mode halaman file {fbr,custom}
| Halaman | Apa yang akan Anda putuskan |
|---|---|
| [ISR](rendering/isr.md) | Cache halaman dengan basi-saat-validasi ulang |
| [CSR](rendering/csr.md) | Perutean sisi klien |

## Panduan

### Formulir dan data
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Tindakan](guides/actions.md) | Panggil fungsi Python dari formulir atau fungsi TypeScript yang diketik |
| [Basis Data](guides/databases.md) | Pilih ORM dan jalankan migrasi |

### Keamanan dan penyebaran
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Middleware dan keamanan](guides/middleware-and-security.md) | Siapkan CORS, GZip, host dan sesi tepercaya |
| [Peta Situs dan robots.txt](guides/sitemap.md) | Sajikan `/sitemap.xml` dan `/robots.txt` dari rute Anda |
| [Menyebarkan](deployment/README.md) | Bangun, masukkan ke dalam wadah, dan sajikan |
| [Terapkan di Vercel](deployment/vercel.md) | Tambahkan titik masuk, komit build dan cache aset statis |
| [Terapkan di Dockhold](deployment/dockhold.md) | Jalankan image sebagai pengguna selain root, atur pekerja dan terapkan dari GitHub |
| [Pertunjukan](deployment/performance.md) | Ukur dan sesuaikan defaultnya |

### Bangun dan uji
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Vite dan gaya](guides/frontend.md) | Siapkan Vite, penataan gaya, dan pembuatan klien |
| [Pengujian](guides/testing.md) | Uji dengan pytest, `TestClient` dan vitest |

### Perkakas dan bantuan
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Bilah alat pengembang](guides/devtools.md) | Gunakan toolbar `nexy dev`, dan matikan |
| [Telemetri](guides/telemetry.md) | Lihat apa yang direkam Nexy, matikan, dan kirim acara ke kolektor Anda sendiri |
| [Men-debug](guides/debugging.md) | Hentikan kode server Anda dengan `breakpoint()` atau VS Code |
| [Agen pengkodean](guides/ai-agents.md) | Berikan Claude Code, Codex dan OpenCode aturan proyek Anda |
| [Pasang modul](guides/install-modules.md) | Instal, perbarui, dan sematkan modul dari registri |
| [Publikasikan modul](guides/publish-modules.md) | Validasi, buat, dan unggah satu rilis modul |
| [Pemecahan Masalah](guides/troubleshooting.md) | Perbaiki masalah pertama yang dialami orang |

## Basis Data

### database SQL
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [SQLite](databases/sqlite.md) | Gunakan satu file, tanpa server: mesin, pragma, migrasi, dan pengujian |
| [PostgreSQL](databases/postgresql.md) | Terhubung dengan psycopg, gunakan JSONB, array, pencarian, dan upsert |
| [Neon](databases/neon.md) | Gunakan tanpa server PostgreSQL: host gabungan, penangguhan otomatis, dan cabang |
| [MySQL dan MariaDB](databases/mysql-mariadb.md) | Terhubung dengan pymysql, gunakan utf8mb4, upserts dan pencarian teks lengkap |

## Berasal dari

Tugas yang sama, ditulis dalam kerangka yang Anda tahu dan kemudian di Nexy.

### Ikhtisar
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Berasal dari kerangka lain](getting-started/coming-from-other-frameworks.md) | Terjemahkan FastAPI, Next.js dan Ekspresikan kebiasaan ke dalam Nexy |

### Python kerangka kerja {fbr}
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Dari FastAPI](coming-from/fastapi.md) | Simpan kode FastAPI Anda: hanya `@app.get` yang menjadi file |
| [Dari Flask](coming-from/flask.md) | Ubah tampilan, cetak biru, templat, dan formulir menjadi rute Nexy |
| [Dari Django](coming-from/django.md) | Tampilan peta, templat, model, formulir, dan pengaturan ke Nexy |

### JavaScript ujung belakang {fbr}
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Dari Ekspres](coming-from/express.md) | Terjemahkan rute, middleware dan `req`/`res` ke dalam Python penangan |
| [Dari Fastify](coming-from/fastify.md) | Ubah skema, plugin, dan kait menjadi model, folder, dan file |
| [Dari Elysia](coming-from/elysia.md) | Memetakan `t` skema, penjaga, dan Eden ke Pydantic dan mengetikkan tindakan |
| [Dari Hono](coming-from/hono.md) | Petakan rute, middleware, dan klien `hc` ke Nexy |

### Kerangka kerja fullstack {fbr}
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Dari Next.js](coming-from/nextjs.md) | Simpan halaman React Anda dan pindahkan kode server ke Python |
| [Dari Remix](coming-from/remix.md) | Ubah pemuat dan tindakan menjadi Python penangan dan tindakan |
| [Dari Nuxt](coming-from/nuxt.md) | Simpan halaman Vue Anda dan pindahkan `server/` ke Python |
| [Dari SvelteKit](coming-from/sveltekit.md) | Simpan halaman Svelte Anda dan pindahkan muatan, tindakan, dan pengait ke Python |
| [Dari Astro](coming-from/astro.md) | Tulis Astro halaman sebagai `.nexy` halaman, dengan pulau yang sama |
| [Dari Laravel](coming-from/laravel.md) | Petakan rute, pengontrol, Blade, Eloquent, dan antrian ke Nexy |
| [Dari Ruby on Rails](coming-from/rails.md) | Memetakan rute, pengontrol, ERB, Rekaman Aktif, dan pekerjaan ke Nexy |

### Kerangka kerja pengontrol {modular}
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Dari NestJS](coming-from/nestjs.md) | Pindahkan pengontrol, modul, penyedia, dan penjaga ke router modular |
| [Dari Sepatu Musim Semi](coming-from/spring-boot.md) | Pindahkan pengontrol, layanan, dan filter ke router modular |

## Referensi

### Perintah dan konfigurasi
| Halaman | Apa yang dicantumkannya |
|---|---|
| [CLI](reference/cli.md) | Perintah, bendera, petunjuk dan kode keluar |
| [Konfigurasi](reference/config.md) | Setiap bidang `nexyconfig.py` dan defaultnya |

### Python API dan kesalahan
| Halaman | Apa yang dicantumkannya |
|---|---|
| [API Python](reference/python-api.md) | Setiap nama yang diekspor Nexy, berdasarkan modul |
| [Pengecualian dan kesalahan](reference/exceptions.md) | Setiap kegagalan, statusnya, dan file yang menjawabnya |

### Konvensi file {fbr,custom}
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Konvensi file](reference/file-conventions.md) | File cadangan dan aturan perutean |

### Konvensi dan konsep
| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Glosarium](reference/glossary.md) | Kata-kata yang digunakan dokumen ini |
| [Keamanan](reference/security.md) | Lantai versi, aturan yang diikuti Nexy, audit |

## Tata Letak
```text
docs/
├─ README.md
├─ getting-started/     what is Nexy, installation, quick start, tutorial, core concepts,
│                       project structure, how Nexy works, migration
├─ coming-from/         one page per framework: FastAPI, Django, Express, Next.js...
├─ databases/           one page per database: SQLite, PostgreSQL, Neon, MySQL
├─ routing/             FBR Router, Modular Router, Custom Router
│  ├─ fbr/              file-based routing
│  │  ├─ modes.md       server mode and client mode
│  │  ├─ inheritance.md layouts, dependencies, error pages
│  │  ├─ pages/         pages, dynamic routes, route groups, metadata
│  │  ├─ layouts/       layout resolution, layout.tsx, layout.vue, layout.svelte
│  │  ├─ handlers/      .py route handlers, validation and errors
│  │  ├─ dependencies/  dependencies.py, guards
│  │  ├─ middleware/    middleware.py
│  │  ├─ errors/        not-found and error pages
│  │  ├─ navigation/    links, hooks
│  │  └─ realtime/    WebSocket
│  ├─ modular/          controllers, injection, guards, NestJS comparison
│  └─ custom/           include an existing FastAPI router
├─ rendering/           SSR, ISR, CSR, islands
├─ views/               choose a format, one page per client framework
│  ├─ frontend/         the four contracts every framework shares
│  └─ nexy/             .nexy files, components, layouts, Markdown and MDX
├─ guides/              actions, i18n, databases, middleware, frontend, testing
├─ deployment/          deploy, performance
└─ reference/           CLI, config, Python API, exceptions, file conventions, glossary,
                        security, agents
```

## Lanjutan

### Lanjutan {advanced}

| Halaman | Apa yang akan kamu lakukan |
|---|---|
| [Cara kerja Nexy](getting-started/how-nexy-works.md) | Lihat apa yang terjadi antara file dan halaman, dan apa yang Nexy berikan kepada Anda |
| [Meningkatkan ke 2.2](getting-started/upgrading.md) | Bermigrasi dari 2.1 ke 2.2 |
| [Internasionalisasi (i18n)](guides/i18n.md) | Tambahkan terjemahan dengan perpustakaan pilihan Anda |
| [Resep](guides/recipes.md) | Contoh dan pola, bukan tutorial |

*Halaman ini bukan bagian dari jalur membaca default. Tautan "Semua dokumentasi" memungkinkan Anda melihat semuanya.*
