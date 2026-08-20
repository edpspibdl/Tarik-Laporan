# Automation Laporan - EDP 1R

Aplikasi desktop berbasis GUI (menggunakan **CustomTkinter**) untuk melakukan otomatisasi penarikan dan pengunduhan laporan (seperti LPP, Backoffice, CB Poin, LPT) menggunakan **Selenium WebDriver**. Aplikasi ini dirancang khusus untuk mempermudah tugas EDP dalam menarik laporan Mingguan maupun Bulanan secara otomatis.

---

## 🚀 Fitur Utama

- **Otomatisasi Penuh**: Mengurangi proses penarikan laporan manual menggunakan browser otomatis (Selenium).
- **Multi-Laporan**: Mendukung penarikan berbagai macam laporan:
  - **Register LPP** (`register_lpp.py`)
  - **Backoffice** (`backoffice.py`)
  - **CB Poin** (`cb_poin.py`)
  - **LPT** (`lpt.py`)
- **Mode Fleksibel**: Pilihan penarikan laporan skala **Mingguan** atau **Bulanan**.
- **Database Target**: Mendukung opsi koneksi target database **SIM** (Simulator/Testing) dan **PROD** (Production).
- **Pengaturan Mudah**: Menu konfigurasi langsung dari aplikasi GUI yang disimpan otomatis ke berkas `config.txt`.

---

## 🛠️ Persyaratan Sistem

Sebelum menjalankan aplikasi, pastikan sistem Anda memiliki:

1. **Python 3.8 - 3.11**
2. **Google Chrome** (versi terbaru)
3. **Chrome WebDriver** (biasanya diatur otomatis oleh WebDriver Manager, namun pastikan koneksi internet aktif pada saat instalasi pertama)

---

## 💻 Cara Instalasi dan Menjalankan

1. **Kloning Repositori**:
   ```bash
   git clone https://github.com/edpspibdl/Tarik-Laporan.git
   cd Tarik-Laporan
   ```

2. **Pasang Dependensi**:
   Gunakan file `requirements.txt` yang sudah disediakan:
   ```bash
   pip install -r requirements.txt
   ```

3. **Jalankan Aplikasi**:
   ```bash
   python main.py
   ```

---

## ⚙️ Konfigurasi (`config.txt`)

Aplikasi menggunakan file `config.txt` untuk menyimpan kredensial dan preferensi path pengunduhan. File ini dibuat secara otomatis jika belum ada. 

Berikut parameter yang dikonfigurasi:
- **KODE_CABANG**: Kode cabang target (contoh: `BDL 1R`).
- **BASE_URL**: URL dasar portal laporan (contoh: `http://172.31.146.190`).
- **RST_USER & RST_PASS**: Kredensial untuk login SIM.
- **ADM_USER & ADM_PASS**: Kredensial untuk login PROD.
- **PATH_MINGGUAN**: Folder penyimpanan untuk laporan Mingguan.
- **PATH_BULANAN**: Folder penyimpanan untuk laporan Bulanan.

*Catatan: Parameter di atas dapat diedit secara langsung melalui tombol **SETTINGS** di dalam aplikasi GUI.*

---

## 📂 Struktur File Proyek

- **[`main.py`](file:///d:/Projek/AUTOMATION%20REPORT%20REV/main.py)**: File utama aplikasi untuk memuat antarmuka pengguna (GUI).
- **[`login.py`](file:///d:/Projek/AUTOMATION%20REPORT%20REV/login.py)**: Mengatur otentikasi/login otomatis pada portal.
- **[`register_lpp.py`](file:///d:/Projek/AUTOMATION%20REPORT%20REV/register_lpp.py)**: Otomatisasi pengunduhan laporan LPP.
- **[`backoffice.py`](file:///d:/Projek/AUTOMATION%20REPORT%20REV/backoffice.py)**: Otomatisasi pengunduhan laporan Backoffice.
- **[`cb_poin.py`](file:///d:/Projek/AUTOMATION%20REPORT%20REV/cb_poin.py)**: Otomatisasi pengunduhan laporan CB Poin.
- **[`lpt.py`](file:///d:/Projek/AUTOMATION%20REPORT%20REV/lpt.py)**: Otomatisasi pengunduhan laporan LPT.
- **[`utility.py`](file:///d:/Projek/AUTOMATION%20REPORT%20REV/utility.py)**: Fungsi pembantu (helper functions) pendukung otomatisasi.
- **[`config.txt`](file:///d:/Projek/AUTOMATION%20REPORT%20REV/config.txt)**: Berkas konfigurasi lokal sistem.
