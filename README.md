# AWS Tech Job Intelligence

<p>
  <img src="https://img.shields.io/badge/Python-100%25-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Cloud-AWS-FF9900?logo=amazon-aws&logoColor=white" alt="AWS">
  <img src="https://img.shieldsields.io/badge/Data-Remotive-blue" alt="Remotive API">
  <img src="https://img.shields.io/badge/Status-Active-success" alt="Status Aktif">
</p>

**AWS Tech Job Intelligence** adalah pipeline ETL berbasis **AWS Lambda** untuk mengumpulkan lowongan kerja remote, menganalisis keterampilan yang dibutuhkan, menyimpan hasil di Amazon S3, dan mengirimkan rekomendasi lowongan terbaik melalui Telegram.

Proyek ini menggunakan arsitektur data **Bronze–Silver** dan dapat dipasang sebagai proses otomatis melalui GitHub Actions.

---

## Daftar Isi

- [Tujuan](#tujuan)
- [Fitur Utama](#fitur-utama)
- [Alur Sistem](#alur-sistem)
- [Struktur Data](#struktur-data)
- [Teknologi](#teknologi)
- [Struktur Repository](#struktur-repository)
- [Persyaratan](#persyaratan)
- [Konfigurasi AWS](#konfigurasi-aws)
- [Deployment](#deployment)
- [Menjalankan secara Lokal](#menjalankan-secara-lokal)
- [Variabel Lingkungan](#variabel-lingkungan)
- [Contoh S3 Output](#contoh-s3-output)
- [Keamanan](#keamanan)
- [Pengembangan](#pengembangan)
- [Kontribusi](#kontribusi)

---

## Tujuan

Proyek ini dibuat untuk:

- Mengumpulkan lowongan kerja dari API publik Remotive.
- Memfilter lowongan berdasarkan keterampilan teknologi tertentu.
- Menyediakan data mentah untuk kebutuhan audit atau analisis lanjutan.
- Menyimpan data terolah dalam format yang mudah diproses.
- Mengirimkan notifikasi Telegram berisi lowongan yang memiliki kecocokan paling tinggi.

---

## Fitur Utama

- ✅ Pengambilan hingga 50 lowongan dari Remotive API.
- ✅ Ekstraksi skill dari judul, kategori, dan deskripsi pekerjaan.
- ✅ Perhitungan skor kecocokan berdasarkan jumlah skill yang ditemukan.
- ✅ Pembersihan elemen HTML pada deskripsi pekerjaan.
- ✅ Penyimpanan data mentah ke layer **Bronze** di Amazon S3.
- ✅ Penyimpanan data terolah ke layer **Silver** di Amazon S3.
- ✅ Notifikasi Telegram untuk lowongan dengan minimal 2 skill yang cocok.
- ✅ Penjadwalan waktu pada zona Asia/Jakarta.
- ✅ Deployment AWS Lambda otomatis melalui GitHub Actions.

---

## Alur Sistem

```text
Remotive API
     │
     ▼
AWS Lambda: lambda_handler
     │
     ├──► Bronze Layer ──► Amazon S3
     │    Data mentah dalam JSON
     │
     └──► Data Processing
          • Membersihkan HTML
          • Mengekstrak skill
          • Menghitung match score
          │
          ├──► Silver Layer ──► Amazon S3
          │
          └──► Telegram Alert
               Untuk lowongan dengan skor ≥ 2
```

Sistem diluncurkan sebagai fungsi AWS Lambda bernama **`TechJobMarketETL`**.

---

## Struktur Data

Setiap data lowongan yang diproses memiliki struktur berikut:

| Field | Deskripsi |
|---|---|
| `snapshot_date` | Tanggal snapshot dalam format `YYYY-MM-DD` |
| `job_id` | ID lowongan dari Remotive |
| `title` | Nama atau judul pekerjaan |
| `company` | Nama perusahaan |
| `category` | Kategori lowongan |
| `job_type` | Tipe pekerjaan |
| `location` | Lokasi atau ketentuan kandidat |
| `matched_skills` | Skill yang berhasil ditemukan |
| `match_score` | Jumlah skill yang cocok |
| `url` | Tautan lowongan |

Contoh output:

```json
{
  "snapshot_date": "2026-12-01",
  "job_id": "123456",
  "title": "Python Backend Engineer",
  "company": "Example Company",
  "category": "Software Development",
  "job_type": "full_time",
  "location": "Worldwide",
  "matched_skills": ["python", "aws", "api"],
  "match_score": 3,
  "url": "https://example.com/job/123456"
}
```

---

## Teknologi

- **Python** — logika Lambda ETL
- **AWS Lambda** — pemrosesan serverless
- **Amazon S3** — penyimpanan data Bronze dan Silver
- **Boto3** — integrasi AWS SDK untuk Python
- **Remotive API** — sumber lowongan kerja
- **Telegram Bot API** — pengiriman notifikasi
- **GitHub Actions** — deployment otomatis
- **AWS CLI** — pembaruan kode Lambda

---

## Struktur Repository

```text
aws-tech-job-intelligence/
├── .github/
│   └── workflows/
│       └── deploy.yml
├── src/
│   └── lambda_function.py
└── README.md
```

### `src/lambda_function.py`

File utama yang berisi:

- fungsi `clean_html()`;
- fungsi `extract_skills()`;
- fungsi `send_telegram_alert()`;
- fungsi `lambda_handler()` sebagai entry point Lambda.

### `.github/workflows/deploy.yml`

Workflow GitHub Actions yang:

1. berjalan ketika ada perubahan pada branch `main`;
2. mengonfigurasi credential AWS;
3. membuat `function.zip` dari kode Lambda;
4. memperbarui fungsi AWS Lambda `TechJobMarketETL`.

---

## Persyaratan

### Untuk menjalankan atau mengembangkan kode

- Python 3.10 atau lebih baru
- AWS CLI
- Akun AWS
- Bucket Amazon S3
- Telegram Bot, bersifat opsional
- Telegram Chat ID, bersifat opsional

### Permission AWS minimum

Fungsi Lambda membutuhkan permission untuk:

```text
s3:PutObject
```

pastikan bucket S3 yang dipilih sesuai dengan IAM role fungsi Lambda.

---

## Konfigurasi AWS

Konfigurasi bucket default berada pada kode:

```python
BUCKET_NAME = os.environ.get(
    'BUCKET_NAME',
    'reno_job_market_datalake_2026'
)
```

Anda dapat mengubahnya melalui environment variable Lambda:

```text
BUCKET_NAME=nama-bucket-anda
```

Pastikan Lambda memiliki IAM role yang dapat menulis object ke bucket tersebut.

---

## Variabel Lingkungan

| Variabel | Wajib | Deskripsi |
|---|---:|---|
| `BUCKET_NAME` | Tidak | Nama bucket S3. Default: `reno_job_market_datalake_2026` |
| `TELEGRAM_BOT_TOKEN` | Tidak | Token bot Telegram |
| `TELEGRAM_CHAT_ID` | Tidak | Chat atau channel ID penerima notifikasi |

Contoh konfigurasi Telegram:

```text
TELEGRAM_BOT_TOKEN=123456789:example-token
TELEGRAM_CHAT_ID=123456789
```

Jika kedua variabel Telegram tidak tersedia, fungsi tetap dapat berjalan dan notifikasi dilewati.

---

## Deployment

Deployment dilakukan otomatis ketika ada push ke branch `main`.

Workflow `.github/workflows/deploy.yml` membutuhkan GitHub Actions secrets berikut:

| Secret | Deskripsi |
|---|---|
| `AWS_ACCESS_KEY_ID` | Access key AWS IAM |
| `AWS_SECRET_ACCESS_KEY` | Secret key AWS IAM |
| `AWS_REGION` | Region AWS, misalnya `ap-southeast-1` |

### Menambahkan Secret GitHub

1. Buka repository GitHub.
2. Pilih **Settings**.
3. Pilih **Secrets and variables**.
4. Pilih **Actions**.
5. Tambahkan ketiga secret di atas.

### Memulai Deployment

```bash
git add .
git commit -m "Update Lambda ETL"
git push origin main
```

GitHub Actions akan membuat package ZIP dan menjalankan:

```bash
aws lambda update-function-code \
  --function-name TechJobMarketETL \
  --zip-file fileb://function.zip
```

> Fungsi Lambda `TechJobMarketETL` harus sudah ada pada akun AWS.

---

## Menjalankan secara Lokal

Paket `boto3` diperlukan untuk menguji integrasi S3 secara lokal:

```bash
python -m pip install boto3
```

Konfigurasi AWS CLI:

```bash
aws configure
```

Set environment variable:

```bash
export BUCKET_NAME=nama-bucket-anda
export TELEGRAM_BOT_TOKEN=token-bot
export TELEGRAM_CHAT_ID=chat-id
```

Kemudian jalankan fungsi melalui Python:

```python
from src.lambda_function import lambda_handler

result = lambda_handler({}, None)
print(result)
```

Contoh Windows PowerShell:

```powershell
$env:BUCKET_NAME="nama-bucket-anda"
$env:TELEGRAM_BOT_TOKEN="token-bot"
$env:TELEGRAM_CHAT_ID="chat-id"

python -c "from src.lambda_function import lambda_handler; print(lambda_handler({}, None))"
```

---

## Contoh S3 Output

### Bronze — data mentah

```text
bronze-raw/
└── year=2026/
    └── month=12/
        └── jobs_2026-12-01_0815.json
```

Data mentah disimpan sebagai satu respons JSON dari Remotive API.

### Silver — data terolah

```text
silver-processed/
└── dt=2026-12-01/
    └── jobs_0815.json
```

Data Silver disimpan sebagai JSON Lines. Setiap baris merupakan satu record lowongan.

---

## Daftar Skill yang Dipantau

Sistem saat ini mencari skill berikut:

```text
python
sql
react
typescript
javascript
tailwind
aws
docker
laravel
mysql
etl
data
frontend
api
```

Perubahan daftar skill dapat dilakukan pada variabel:

```python
TARGET_SKILLS = [
    'python',
    'sql',
    'react',
    'typescript',
    # tambahkan skill lain di sini
]
```

Penanganan pencocokan menggunakan regular expression berbasis kata agar skill tidak cocok secara parsial.

---

## Keamanan

- Jangan memasukkan token Telegram langsung ke source code.
- Jangan menyimpan AWS Access Key pada repository.
- Gunakan GitHub Actions Secrets untuk credential deployment.
- Gunakan IAM role dengan permission `s3:PutObject` yang dibatasi pada bucket yang diperlukan.
- Batasi webhook atau bot Telegram agar hanya menerima pesan dari chat yang ditentukan.
- Jangan mengubah `TELEGRAM_BOT_TOKEN` menjadi nilai publik.

Jika credential AWS atau Telegram pernah dipublikasikan, segera lakukan rotasi credential tersebut.

---

## Pengembangan

Beberapa pengembangan yang dapat ditambahkan:

- [ ] Menambah scheduler AWS EventBridge.
- [ ] Menambahkan Amazon Athena untuk query data Silver.
- [ ] Menambahkan AWS Glue Data Catalog.
- [ ] Menambahkan unit test.
- [ ] Menambahkan logging terstruktur.
- [ ] Menambahkan retry dan error handling API.
- [ ] Menambahkan deduplikasi lowongan.
- [ ] Menambahkan notifikasi Slack atau email.
- [ ] Menambahkan dashboard visualisasi.
- [ ] Menambahkan konfigurasi skill melalui environment variable.
- [ ] Menambahkan pagination API yang lebih fleksibel.
- [ ] Menambahkan monitoring melalui Amazon CloudWatch.

---

## Kontribusi

Kontribusi sangat diterima.

1. Fork repository.
2. Buat branch baru:

```bash
git checkout -b feature/nama-fitur
```

3. Lakukan perubahan.
4. Pastikan tidak ada credential yang tersimpan dalam kode.
5. Commit perubahan:

```bash
git commit -m "feat: tambahkan fitur baru"
```

6. Push branch:

```bash
git push origin feature/nama-fitur
```

7. Buat Pull Request ke branch `main`.

---

## Lisensi

Repository saat ini belum menyertakan file lisensi. Jika proyek akan digunakan oleh publik atau organisasi lain, tambahkan file `LICENSE` dan definisikan lisensi yang sesuai.

---

## Informasi Repository

- Pemilik: [renoabdii](https://github.com/renoabdii)
- Repository: [renoabdii/aws-tech-job-intelligence](https://github.com/renoabdii/aws-tech-job-intelligence)
- Branch utama: `main`
- Bahasa utama: Python
- Deployment: AWS Lambda melalui GitHub Actions
