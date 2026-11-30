# Apa yang dikumpulkan telemetri Nexy, dan bagaimana cara mematikannya?

Nexy mencatat setiap nama perintah CLI, versi dan OS di `~/.nexy/telemetry.jsonl`; jalankan `nx telemetry disable` atau atur `NEXY_TELEMETRY_DISABLED=1` untuk menghentikannya.

## Apa yang direkam

Satu baris per perintah CLI, kecuali `nx telemetry` itu sendiri:

```json
{"command": "build", "event": "command", "os": "Linux", "version": "2.2.0"}
```

Nama perintah, versi kerangka kerja dan `platform.system()`. Tidak ada jalur, tidak ada nilai lingkungan, tidak ada konten file, tidak ada nama proyek, tidak ada pengidentifikasi pengguna atau mesin.

## Matikan

```bash
nx telemetry status
nx telemetry disable
nx telemetry enable
```

`disable` menulis `{"enabled": false}` ke `~/.nexy/telemetry.json`; `enable` menghapus pilihan. Variabel lingkungan memenangkan pilihan yang disimpan:

```bash
NEXY_TELEMETRY_DISABLED=1 nx build
```

`1`, `true` dan `yes` semuanya menonaktifkan telemetri. Perintah yang dinonaktifkan tidak menulis peristiwa apa pun dan tidak mengirimkan apa pun.

## Lihat suatu peristiwa sebelum ditulis

```bash
NEXY_TELEMETRY_DEBUG=1 nx build
```

Debug mencetak `[telemetry] {...}` ke stderr dan tidak menulis apa pun. Tidak ada file acara yang dibuat.

## Kirim acara ke kolektor Anda sendiri

Tidak ada yang meninggalkan mesin secara default. Tetapkan URL http(s) eksplisit untuk juga memposting setiap acara:

```bash
NEXY_TELEMETRY_ENDPOINT=https://example.com/nexy-events nx build
```

Hanya `http://` dan `https://` yang diterima; nilai lainnya diabaikan. Acara ini ditulis ke file lokal terlebih dahulu, kemudian diposting sebagai JSON dari thread daemon latar belakang dengan batas waktu 2 detik. Kegagalan jaringan tidak pernah menggagalkan perintah. Gunakan mode debug untuk menguji titik akhir tanpa menulis atau mengirim apa pun.

## Langkah selanjutnya

- [CLI](../reference/cli.md): setiap perintah
- [Konfigurasi](../reference/config.md): opsi `usePoweredByHeader` dan setiap bidang lainnya
