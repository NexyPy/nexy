# CLI

Binernya adalah `nx` (juga dipasang sebagai `nexy`). `uvx nexy new` membuat proyek (`uvx` hadir dengan uv). Jalankan setiap perintah lain di dalam lingkungan virtual proyek, atau melalui `uv run`, misalnya `uv run nexy dev`: di situlah paket Anda berada.

## Perintah

| Perintah | Alias | Apa fungsinya |
|---|---|---|
| `nx dev` | `nx d` | server pengembangan: kompilasi saat perubahan, Vite, HMR |
| `nx start` | `nx s` | server produksi pada output yang dikompilasi |
| `nx build` | `nx b` | membangun produksi |
| `nx new` | `nx n` | perancah sebuah proyek |
| `nx init` | `nx i` | tambahkan Nexy ke proyek yang sudah ada |
| `nx add` | - | tambahkan komponen UI, modul registri seperti `@acme/auth`, URL, atau platform seperti `vercel` |
| `nx publish` | - | validasi modul dan publikasikan satu rilis ke registri |
| `nx migrate` | `nx m` | membuat atau menerapkan migrasi database dengan Alembic atau Aerich |
| `nx check` | `nx c` | ketik-periksa: mypy di Python, `tsc` di TypeScript |
| `nx format` | `nx f` | format file Python (ruff), JS/TS (lebih cantik), `.nexy` |
| `nx test` | - | jalankan pytest; `--client` menambahkan vitest |
| `nx routes` | - | daftar rute aplikasi, metode HTTP, jalur dan file sumber |
| `nx stats` | - | tampilkan unduhan PyPI publik dan angka GitHub untuk Nexy |
| `nx telemetry` | - | menampilkan, menonaktifkan, atau mengaktifkan peristiwa CLI anonim (`status`, `disable`, `enable`) |
| `nx skills` | - | menambah atau menyegarkan keterampilan, `AGENTS.md` dan `CLAUDE.md` untuk agen pengkodean |

## `nx routes`

Mencantumkan rute aplikasi, metode HTTP, jalur, dan file sumbernya dalam sebuah tabel. Rute diurutkan berdasarkan jalur. Rute favicon kerangka tidak termasuk.

Jalankan di dalam lingkungan proyek:

```bash
nx routes
```

Jika tidak ada rute aplikasi yang ditemukan, ia akan mencetak `No routes found.`.

## `nx stats`

```bash
nx stats
nx stats --refresh
nx stats --json
```

Mencetak dua kelompok tokoh masyarakat, masing-masing dengan waktu pengambilannya. Yang pertama berasal dari [PyPI Stats](https://pypistats.org/packages/nexy): pengunduhan paket `nexy` untuk hari, minggu, bulan, dan 180 hari terakhir, tidak termasuk mirror. Yang kedua berasal dari GitHub API: bintang, fork, dan masalah terbuka serta permintaan tarik `NexyPy/nexy`. Permintaan tidak membawa kredensial dan tidak ada apa pun tentang proyek Anda, dan waktu habis setelah 3 detik.

Angka-angka tersebut di-cache selama satu jam di `~/.nexy/stats.json`, sehingga panggilan berulang tidak mengenai API publik lagi (GitHub memungkinkan 60 permintaan dalam satu jam tanpa token). Ketika suatu sumber tidak dapat dijangkau, perintah akan mencetak angka terakhir yang di-cache beserta alasannya, atau satu baris sederhana yang menyatakan sumber tidak tersedia, dan masih mencetak sumber lainnya. Itu keluar dengan kode 1 hanya ketika tidak ada sumber yang memiliki angka apa pun, bahkan yang di-cache pun tidak.

Tidak ada sumber yang menerbitkan unduhan per negara, dan perintah tidak menebaknya. Unduhan per versi memerlukan sumber yang diautentikasi: lihat [dasbor ClickPy](https://clickpy.clickhouse.com/dashboard/nexy). `nx stats` bukan [telemetri](../guides/telemetry.md): ia hanya membaca jumlah unduhan dan repositori publik.

## `nx telemetry`

```bash
nx telemetry status
nx telemetry disable
nx telemetry enable
```

`status` mencetak `enabled` atau `disabled`. `disable` dan `enable` tetap memilih di `~/.nexy/telemetry.json`. Lihat [Telemetri](../guides/telemetry.md) untuk mengetahui apa yang dicatat dan cara memilih tidak ikut serta dalam variabel lingkungan.

## `nx add` dengan modul

Argumen dengan namespace seperti `@acme/auth` atau `@acme/auth@1.2.0` menginstal rilis dari registri modul, bukan komponen UI. Ia memeriksa checksum dan kompatibilitas, hanya menulis file yang dideklarasikan oleh modul, menginstal dependensinya dan menerapkan kait konfigurasinya. Penginstalan dicatat di `.nexy/modules.json`. Migrasi hanya berjalan dengan `--migrate`. Lihat [Instal modul](../guides/install-modules.md) untuk peningkatan, pin, dan pengaturan kepercayaan.

## `nx publish`

Jalankan `nx publish` dari direktori modul dengan `nx.toml` yang valid, token registri, dan setiap file yang dideklarasikan. Perintah mengarsipkan `nx.toml` dan file yang dideklarasikan, mempostingnya ke registri, dan mencetak nama, versi, dan checksum SHA-256 rilis. Pasangan nama dan versi tidak dapat dipublikasikan dua kali. Token dibaca dari `NEXY_REGISTRY_TOKEN` atau `~/.config/nexy/registry-token` dan tidak pernah dicetak. Lihat [Publikasikan modul](../guides/publish-modules.md) untuk opsi manifes, uji coba, dan registri.

## Bendera

| Perintah | Bendera | Bawaan |
|---|---|---|
| `dev`, `start` | `--port` | `usePort`, `3000` |
| `dev`, `start` | `--host` | `useHost`, `0.0.0.0` |
| `dev`, `start` | `--open`, `-o` | mati - buka browser di alamat lokal setelah server menjawab |
| `build` | `--check` | off - menjalankan ruff dan mypy setelah build |
| `format` | `--check` | mati - laporkan alih-alih menulis ulang |
| `test` | `--client` | off - jalankan juga vitest alih-alih pytest saja |
| `test` | `--no-server` | aktif - lewati pytest bila Anda hanya menginginkan pengujian klien |
| `new` | `--template`, `-t` | tidak ada - mengkloning templat terdaftar tanpa diminta |
| `new` | `--no-agents` | agen aktif - lewati `AGENTS.md` dan keterampilan agen |
| `add` | `--ui`, `--url` | off - memaksakan nama registri atau URL jika tidak jelas |
| `add` | `--all`, `-a` | off - tambahkan setiap komponen registri |
| `add` | `--sha256` | none - intisari yang diharapkan dari komponen jarak jauh; ketidakcocokan dibatalkan |
| `add` | `--migrate` | mati - jalankan migrasi yang dideklarasikan oleh modul registri |
| `publish` | `--dry-run` | mati: validasi dan arsipkan tanpa mengunggah |
| `publish` | `--registry` | `https://registry.nexypy.dev`: registri tempat publikasi |
| `stats` | `--refresh` | mati: abaikan cache satu jam dan ambil angkanya lagi |
| `stats` | `--json` | off: mencetak angka sebagai satu objek JSON |
| `migrate` | `--init` | mati - tulis pengaturan Alembic atau Aerich |
| `migrate` | `--upgrade`, `-u` | mati - terapkan migrasi alih-alih menulis yang baru |
| `migrate` | `--message`, `-m` | kosong - nama revisi baru |

## Keluaran

Langkah-langkah panjang (menginstal paket, kompilasi, bundling) menunjukkan spinner dengan waktu yang telah berlalu dan baris terakhir perintah dicetak, kemudian meninggalkan satu baris, seperti yang dilakukan uv: `Synced .venv with uv in 1.4s`. Sekelompok langkah (penginstalan `nx new`) juga menunjukkan bilah kemajuan dan jumlah langkah yang diselesaikan, `2/5`. Langkah yang gagal adalah baris `error:` dengan penyebabnya, `cause: exit 1 after 2.1s`, diikuti oleh baris terakhir keluaran perintah alih-alih menyembunyikannya. Sesuatu untuk dilihat berbunyi `warning: ...`, dan apa yang harus dilakukan selanjutnya `hint: ...`. Log pengembang membaca `GET » /about 200 in 12ms` untuk permintaan dan `vite » ...` untuk Vite.

## Kesalahan saat `nx dev` berjalan

Menyimpan file yang rusak tidak pernah menghentikan server. File `.py` dengan kesalahan sintaksis dilaporkan bersama file dan barisnya, dan server terus menyajikan versi terakhir yang berfungsi hingga Anda memperbaikinya:

```text
  nexy » error  src/routes/users.py:3
  SyntaxError: invalid syntax

    1 | import json
    2 |
  > 3 | def GET(:
                ^
    4 |     x = 1
    5 |     return {"v": 2}

  Fix it and save: the server keeps its last working version.
```

File yang diurai tetapi gagal saat aplikasi dimuat (impor hilang, kesalahan di tingkat modul) dilaporkan dengan cara yang sama dan `nx dev` menunggu penyimpanan Anda berikutnya; tidak ada yang dilayani sampai aplikasi dimuat lagi. Penyimpanan yang valid berbunyi `nexy » update <file>` saat server memuat ulang. File Markdown di luar `src/routes`, seperti `README.md`, bukan halaman dan tidak memicu apa pun. `nx start` lebih ketat: keluar dengan kode 1, dan tidak memulai apa pun, jika file rute tidak dapat dimuat atau jika `nx build` belum membangun proyek.

## Pertanyaan dari `nx new`

`nx new` menanyakan, dalam urutan ini: router berbasis file, jenis proyek (web atau API), perutean sisi klien, kerangka klien, cara menata gaya aplikasi, alias impor, ORM, database, dan URL database. Setiap opsi memiliki deskripsi singkat dan opsi terkini disorot. Pertanyaan yang tidak berlaku akan dilewati (proyek API tidak memiliki kerangka kerja atau gaya; memilih **Tidak ada database** karena ORM melewatkan database dan URL). Bergerak dengan tombol panah (atau `j`/`k`, atau angka), konfirmasi dengan `enter`, kembali ke pertanyaan sebelumnya dengan tombol panah kiri atau `esc`, keluar dengan `ctrl+c`.

| Pertanyaan | Pilihan |
|---|---|
| Impor alias | `@` (`@/components/...` menunjuk ke `src/`), atau awalan lain seperti `~` atau `#app` |
| Gaya | Tailwind CSS, UnoCSS, Vanilla CSS, Lainnya (tanpa alat CSS, stylesheet biasa sama seperti Vanilla) |
| ORM | SQLModel, SQLAlchemy, Kura-kura-ORM, Tidak ada database |
| Basis Data (dengan ORM) | SQLite, PostgreSQL, Neon, MySQL / MariaDB, Lainnya (Anda mengetikkan URL) |

Driver database untuk ORM yang dipilih diinstal dengannya (`psycopg`, `pymysql`, `asyncpg` atau `aiomysql`), dan URL ditulis ke `.env`.

Sebelum menginstal paket, `nx new` memeriksa koneksi. Tanpa satu pun, ia akan melewatkan instalasi dan meminta Anda untuk menjalankan `uv sync` dan instalasi manajer paket Anda nanti. Dengan satu, ia mencetak latensi dan kecepatan pengunduhan, dan memperingatkan ketika koneksi lambat (lebih dari 400 ms, atau di bawah 100 KB/s). Setiap baris instalasi memberi nama alat dan folder yang diisinya, misalnya `pnpm install node_modules` atau `uv sync .venv`.

## Apa yang `dev`, `build` dan `start` ciptakan

Sebelum dijalankan, ketiga perintah tersebut membuat `__init__.py` kosong di `src/` dan di setiap folder di bawahnya yang menyimpan file `.py` atau `.nexy`, sehingga rute seperti `src/routes/users.py` mengimpor dengan cara yang sama ke semuanya. File yang ada tidak pernah disentuh, dan `nx dev` melakukan hal yang sama lagi saat Anda menambahkan folder. Python bytecode masuk ke `__nexy__/__pycache__`, jadi tidak ada folder `__pycache__` yang muncul di sebelah sumber Anda.

## Bahasa

Baris perintah berbicara bahasa Inggris, Cina, Hindi, Spanyol, Portugis, Prancis, Jerman, Jepang, Rusia, Korea, Indonesia, dan Arab. Ia menggunakan yang pertama yang didukungnya:

1. variabel lingkungan `NEXY_LANG` (`NEXY_LANG=ja nx dev`);
2. variabel lokal shell Anda (`LC_ALL`, `LC_MESSAGES`, `LANG`, lalu `LANGUAGE`);
3. bahasa sistem operasi Anda.

Yang lainnya adalah bahasa Inggris, begitu pula pesan apa pun yang belum dimiliki bahasa tersebut. Hanya apa yang `nx` cetak yang diterjemahkan: kesalahan kompiler, penelusuran balik, dan keluaran alat yang dijalankannya tetap sebagaimana adanya. Terjemahannya belum ditinjau oleh penutur asli: koreksi dipersilakan sebagai permintaan penarikan ke `nexy/modules/i18n/<language>.json`.

## Membangun perilaku

`nx build` mengkompilasi rute, lalu menggabungkan klien ketika `useVite` aktif.

> [!NOTE]
> tidak ada bendera `--static` . Hosting statis adalah pilihan penerapan, bukan mode build - lihat [Penerapan](../deployment/README.md).

## Mengerjakan Nexy itu sendiri

Di dalam repositori ini gerbangnya adalah:

```bash
python scripts/verify.py             # lint, format, typecheck, tests
python scripts/audit_dependencies.py # supply-chain audit against the lock
```

## Langkah selanjutnya

- [Memulai](../getting-started/quick-start.md): proyek pertama
- [Pengujian](../guides/testing.md): apa yang `nx test` dijalankan
- [Penerapan](../deployment/README.md): `build` dan `start` dalam produksi
