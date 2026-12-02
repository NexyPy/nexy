# Bagaimana cara menyebarkan aplikasi Nexy di Dockhold?

Gunakan Dockerfile dari [Penerapan](README.md#docker) dengan dua perubahan, setel `useWorkers`, dorong proyek ke GitHub, dan buat aplikasi dari repositori. Dockhold membuat gambar dan menyajikannya di URL HTTPS.

## Siapkan Dockerfilenya

Dockhold membangun `Dockerfile` di root repositori dan tidak memulai container sebagai root. Ketika `nx start` berjalan, Nexy menulis ke `__nexy__/` dan membuat folder `.nexy` di direktori home, sehingga keduanya harus dapat ditulis oleh pengguna lain. Buat dua perubahan pada Dockerfile dari [Penerapan](README.md#docker):

```dockerfile filename="file buruh pelabuhan"
# build stage: give the group the owner's permissions on /app
RUN uv sync --frozen && uv run nx build && rm -rf node_modules && chmod -R g=u /app

# runtime stage, after ENV PATH: a home directory the server can write to
ENV HOME=/tmp
```

Tanpa mereka, server berhenti saat startup dengan `PermissionError: [Errno 13] Permission denied: '/.nexy'`.

Dockhold menyetel `PORT`, dan perintah start dari Dockerfile membacanya.

## Tetapkan jumlah pekerja

`nx start` menjalankan satu proses per CPU mesin secara default. Dalam sebuah container, itu adalah jumlah CPU dari host, bukan pembagian yang diberikan kepada aplikasi, dan setiap proses memuat seluruh aplikasi. Tetapkan nomor di `nexyconfig.py`:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useWorkers = 1
```

Naikkan ketika Anda memberi aplikasi lebih banyak memori.

## Buat aplikasinya

Dorong proyek dengan `Dockerfile`, `uv.lock` dan `package-lock.json`. Kemudian buka formulir penerapan dengan repositori yang sudah diisi, tinjau bidangnya dan buat aplikasi:

```text
https://app.dockhold.eu/new?repo=https://github.com/<owner>/<repo>&ref=oss-nexy
```

File yang ditulis saat runtime tidak dapat bertahan saat diterapkan. Lihat [penyimpanan aplikasi](https://dockhold.eu/docs/concepts/app-storage) untuk menyimpannya.

## Periksa penerapannya

Sebelum mendorong, buat image dan jalankan sebagai pengguna selain root:

```bash
docker build -t my-app .
docker run --rm -p 8000:8000 --user 12345:0 my-app
```

Buka `http://localhost:8000/`. Halaman tersebut harus menjawab 200 dan menyertakan stylesheet dan tag skripnya. Kemudian bandingkan dengan halaman di URL Dockhold.
