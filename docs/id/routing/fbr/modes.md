# Mode server dan mode klien

Proyek Nexy dapat berupa **dirender server** atau **dirutekan klien**, seperti proyek Next.js yang merupakan halaman yang dirender di server atau aplikasi klien. `useCSR` di `nexyconfig.py` memilih. Mode server juga dapat memilih rute individual ke dalam navigasi klien.

## Modus server (`useCSR = False`)

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel
from nexy.frontend import react


class NexyConfig(NexyConfigModel):
    useFF = react()
```

- Halaman adalah file `.nexy`, `.md` atau `.mdx` di bawah `src/routes/`.
- Akar `layout.nexy` memiliki `<!DOCTYPE html>`, `<html>`, `<head>` dan `<body>`.
- Komponen klien (React, Vue, Svelte, Solid atau Preact) diizinkan sebagai **pulau**: Anda mengimpor satu dari halaman `.nexy` dan komponen tersebut terhidrasi di browser. Lihat [Pulau](../../rendering/islands.md).
- Komponen klien tidak pernah menjadi rute kecuali komponen tersebut membawa penanda `@nexy csr`. Simpan komponen yang tidak ditandai di `src/components/`.
- Satu kerangka klien pada satu waktu.

```text
src/
├─ routes/
│  ├─ layout.nexy         document
│  ├─ index.nexy          page
│  └─ api/users.py        API handler
└─ components/Counter.tsx island
```

## Mode klien (`useCSR = True`)

```python filename="nexyconfig.py"
class NexyConfig(NexyConfigModel):
    useFF = react()
    useCSR = True
```

- Halaman adalah file kerangka klien Anda: `.tsx` untuk React, `.vue`, `.svelte`.
- File `.md` dan `.mdx` tetap memiliki rute yang valid: Nexy merendernya di server di dalam tata letak klien, dan router klien mengambil alih navigasi dari sana.
- Tata letak akar kerangka apa pun (`layout.tsx`, `layout.vue`, `layout.svelte`) memiliki `<!DOCTYPE html>`, `<html>`, `<head>` dan `<body>`, seperti tata letak akar dari Next.js Router Aplikasi. Nexy merendernya di Node untuk respons pertama dan kerangka kerja tersebut menghidrasi seluruh dokumen. Lihat [tata letak.tsx](../../views/react/differences.md).
- File `.py` adalah penangan API yang dilayani oleh FastAPI, di sebelah rute klien.
- Tidak ada file `.nexy` sama sekali, dan tidak ada `layout.nexy`.
- Navigasi antar halaman terjadi di browser.

```text
src/routes/
├─ layout.tsx             document
├─ index.tsx              page
├─ users.tsx              page
└─ api/users.py           API handler
```

## Satu rute CSR dalam proyek server

Ya, proyek mode server dapat menyerahkan satu grup rute ke router klien sementara setiap halaman lainnya tetap dirender di server. Pertahankan `useCSR = False` dan tandai rutenya.

Di halaman `.nexy`, masukkan `csr = True` di bagian depan:

```nexy filename="src/routes/dashboard/index.nexy"
---
csr = True
---
<h1>Dashboard</h1>
```

Dalam rute kerangka kerja, tambahkan `// @nexy csr` sebagai baris pertama:

```tsx filename="src/route/dashboard/index.tsx"
// @nexy csr
export default function Dashboard() {
  return <h1>Dashboard</h1>
}
```

Root `layout.nexy` masih memiliki dokumen untuk halaman server. Rute kerangka kerja yang ditandai dapat menggunakan tata letak kerangka kerja di direktorinya sendiri sebagai pemilik dokumennya:

```text
src/routes/layout.nexy              document for server pages
src/routes/index.nexy               server page
src/routes/dashboard/layout.tsx     document for the CSR group
src/routes/dashboard/index.tsx      CSR page
```

Nexy menerbitkan mode rute di `meta.json` dan tabel rute. Browser mem-boot router klien hanya pada rute yang ditandai. Nexy menulis satu entri klien per grup rute CSR, sehingga halaman server menyimpan HTML-nya sendiri dan halaman CSR terhidrasi di tempatnya. Tautan, Tindakan, dan `useBasePath` menyimpan URL publik yang sama di kedua sisi.

Pemeriksaan file yang mustahil masih berlaku: file klien yang tidak ditandai di bawah `src/routes/` ditolak, proyek klien sepenuhnya menolak setiap rute `.nexy`, dan halaman `.nexy` tidak dapat berbagi direktori dengan rute CSR yang ditandai. Pindahkan komponen yang tidak ditandai ke `src/components/`.

## Apa yang ditolak

Nexy memeriksa proyek sebelum `nx dev`, `nx start` dan `nx build` dan berhenti dengan daftar file:

| Modus | Ditolak | Pesan |
|---|---|---|
| server | tidak bertanda `.tsx`, `.jsx`, `.vue` atau `.svelte` di bawah `src/routes/` | tandai rute dengan `@nexy csr`, pindahkan komponen ke `src/components/`, atau atur `useCSR = True` |
| server | halaman `.nexy` di direktori yang sama dengan rute CSR yang ditandai | pindahkan halaman `.nexy` atau tulis rute sebagai halaman `.nexy` |
| klien | file `.nexy` apa pun di bawah `src/routes/` | tuliskan sebagai komponen kerangka kerja, atau setel `useCSR = False` |
| keduanya | lebih dari satu kerangka kerja frontend di `useFF` | `useFF must configure exactly one frontend framework` |
| klien | `useRouter` (router modular) | `useCSR requires file-based routing` |
| klien | tidak `useFF` | `useCSR requires a client framework` |

File dan folder yang dimulai dengan `_` atau `.` diabaikan oleh pemeriksaan ini.

## Yang mana

- **Konten, pemasaran, dokumen, situs yang mengutamakan SEO**: mode server dengan pulau.
- **Dasbor dan aplikasi dengan navigasi klien yang kaya**: mode klien.
- **Situs konten dengan satu bagian seperti aplikasi**: mode server dengan satu grup rute CSR yang ditandai.
- **API Python dengan aplikasi klien di atas**: mode klien, dengan penangan `.py` di sebelah halaman.

## Langkah selanjutnya

- [Tata Letak](layouts/README.md)
- [Perenderan](../../rendering/README.md)
- [Konfigurasi](../../reference/config.md)
