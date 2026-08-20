import os
import time
from datetime import datetime
from utility import (
    rename_and_move_file, 
    hapus_file_lama, 
    download_excel_using_selenium, 
    cetak_pdf, 
    download_pdf_from_url
)

# Daftar laporan yang HANYA ditarik jika mode = "Mingguan"
LAPORAN_KHUSUS_MINGGUAN = [
    "BPB", "BPB BATAL", "NPB BATAL", "NPB EXCEL", 
    "SJ", "TAC", "PEMBELIAN PER HARI", "REKAP NPB PER HARI"
]

URL_TEMPLATES = {
    "lap_pembelian": { "DAFTAR PEMBELIAN": { "pdf": "{BASE_URL}/bo/laporan/daftar-pembelian/cetak?tipe=1&tgl1={tgl_awal}&tgl2={tgl_akhir}&div1=&div2=&dep1=&dep2=&kat1=&kat2=&sup1=&sup2=&mtr=&sort=1" }},
    "lap_pembelian_excel_rinci": { "DAFTAR PEMBELIAN RINCI": { "excel": "{BASE_URL}/bo/laporan/daftar-pembelian/cetak?tipe=3&tgl1={tgl_awal}&tgl2={tgl_akhir}&div1=&div2=&dep1=&dep2=&kat1=&kat2=&sup1=&sup2=&mtr=&sort=1" }},
    "lap_pemusnahan_barang": { "PEMUSNAHAN BARANG": { "pdf": "{BASE_URL}/bo/laporan/daftar-pemusnahan-barang/cetak?tipe=1&tgl1={tgl_awal}&tgl2={tgl_akhir}&div1=&div2=&dep1=&dep2=&kat1=&kat2=&sup1=&sup2=" }},
    "lap_penerimaan_antar_cabang": { "PENERIMAAN CABANG": { "pdf": "{BASE_URL}/bo/laporan/penerimaan/cetak?tipe=1&tgl1={tgl_awal}&tgl2={tgl_akhir}&div1=0&div2=9&dep1=00&dep2=99&kat1=00&kat2=99" }},
    "lap_pengiriman_antar_cabang": { "PENGIRIMAN CABANG": { "pdf": "{BASE_URL}/bo/laporan/pengiriman/cetak?tipe=1&tgl1={tgl_awal}&tgl2={tgl_akhir}&div1=0&div2=9&dep1=00&dep2=99&kat1=00&kat2=99" }},
    "lap_penyesuaian_persediaan": { "PENYESUAIAN STOCK": { "pdf": "{BASE_URL}/bo/laporan/penyesuaian/cetak?tipe=1&tgl1={tgl_awal}&tgl2={tgl_akhir}&div1=&div2=&dep1=&dep2=&kat1=&kat2=" }},
    "lap_retur_pembelian": { "RETUR PEMBELIAN": { "pdf": "{BASE_URL}/bo/laporan/daftar-retur-pembelian/cetak?tipe=1&tgl1={tgl_awal}&tgl2={tgl_akhir}&div1=&div2=&dep1=&dep2=&kat1=&kat2=&sup1=&sup2=" }},
    "lap_retur_pembelian_rinci": { "RETUR PEMBELIAN RINCI": { "pdf": "{BASE_URL}/bo/laporan/daftar-retur-pembelian/cetak?tipe=2&tgl1={tgl_awal}&tgl2={tgl_akhir}&div1=&div2=&dep1=&dep2=&kat1=&kat2=&sup1=&sup2=" }},
    "register_bapb": {
        "BAPB": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=F2&tgl1={tgl_awal}&tgl2={tgl_akhir}" },
        "BAPB BATAL": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=F&tgl1={tgl_awal}&tgl2={tgl_akhir}" }
    },
    "register_baik_retur_rusak": {
        "BARANG BAIK RETUR": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=Z1&tgl1={tgl_awal}&tgl2={tgl_akhir}" },
        "BARANG BAIK RUSAK": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=Z2&tgl1={tgl_awal}&tgl2={tgl_akhir}" }
    },
     "register_bpb": {
        "BPB BATAL": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=B2&tgl1={tgl_awal}&tgl2={tgl_akhir}&jenis=B" },
        "BPB": { "excel": "{BASE_URL}/bo/cetak-register/print?register=B&tgl1={tgl_awal}&tgl2={tgl_akhir}&jenis=B" },
        "BPB LAIN": { "excel": "{BASE_URL}/bo/cetak-register/print?register=L&tgl1={tgl_awal}&tgl2={tgl_akhir}" }
    },
    "register_mpp": {
        "MPP": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=X&tgl1={tgl_awal}&tgl2={tgl_akhir}" },
        "MPP BATAL": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=X1&tgl1={tgl_awal}&tgl2={tgl_akhir}&ukuran=besar" }
    },
    "register_nbh": {
        "NBH": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=H&tgl1={tgl_awal}&tgl2={tgl_akhir}" },
        "NBH BATAL": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=H1&tgl1={tgl_awal}&tgl2={tgl_akhir}" }
    },
    "register_npb": {
        "NPB": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=K&tgl1={tgl_awal}&tgl2={tgl_akhir}&ukuran=besar" },
        "NPB BATAL": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=K2&tgl1={tgl_awal}&tgl2={tgl_akhir}" },
        "NPB EXCEL": { "excel": "{BASE_URL}/bo/cetak-register/print-excel?register=K&tgl1={tgl_awal}&tgl2={tgl_akhir}&ukuran=besar" }
    },
    "register_repacking": { "REPACKING": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=P&tgl1={tgl_awal}&tgl2={tgl_akhir}" }},
    "register_rubah_status": { "RUBAH STATUS": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=Z3&tgl1={tgl_awal}&tgl2={tgl_akhir}" }},
    "register_sj": {
        "SJ": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=O&tgl1={tgl_awal}&tgl2={tgl_akhir}&cabang=ALL" },
        "SJ BATAL": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=O2&tgl1={tgl_awal}&tgl2={tgl_akhir}&cabang=ALL" }
    },
    "register_tac": {
        "TAC": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=I&tgl1={tgl_awal}&tgl2={tgl_akhir}&cabang=ALL" },
        "TAC BATAL": { "pdf": "{BASE_URL}/bo/cetak-register/print?register=I2&tgl1={tgl_awal}&tgl2={tgl_akhir}&cabang=ALL" }
    },
    "register_lain": {
        "PEMBELIAN PER HARI": { "excel": "{BASE_URL}/bo/cetak-register/print?register=B1&tgl1={tgl_awal}&tgl2={tgl_akhir}&jenis=B" },
        "REKAP NPB PER HARI": { "excel": "{BASE_URL}/bo/cetak-register/print?register=K1&tgl1={tgl_awal}&tgl2={tgl_akhir}" },
        "BPB NPB PER PLU": { "excel": "{BASE_URL}/bo/cetak-register/print?register=BK&tgl1={tgl_awal}&tgl2={tgl_akhir}" }
    }
}

def lap_backoffice_ui(driver, BASE_URL, tgl_awal, tgl_akhir, config, mode="Mingguan"):
    """Fungsi utama Backoffice dengan parameter config dinamis"""
    downloads_folder = os.path.join(os.path.expanduser("~"), "Downloads")
    
    # AMBIL DARI CONFIG (Mencegah Hardcode)
    kode_cabang = config.get("KODE_CABANG", "1R")
    mode_input = mode.strip().capitalize()
    ts = datetime.now().strftime("%d%m%Y_%H%M%S")
    
    # Path Tujuan berdasarkan pilihan di GUI
    target_path = config.get("PATH_BULANAN") if mode_input == "Bulanan" else config.get("PATH_MINGGUAN")
    os.makedirs(target_path, exist_ok=True)
    
    stats = {"sukses": 0, "gagal": 0, "skip": 0}

    # 1. Mapping Penamaan Mingguan
    naming_mingguan = {
        "BPB": f"01. {kode_cabang} REGISTER BPB.xlsx",
        "BPB BATAL": f"01. {kode_cabang} REGISTER BPB (BATAL).pdf",
        "PEMBELIAN PER HARI": f"01. {kode_cabang} REGISTER BPB PER HARI.xlsx",
        "NPB BATAL": f"02. {kode_cabang} REGISTER NPB (BATAL).pdf",
        "NPB EXCEL": f"02. {kode_cabang} REGISTER NPB.xlsx",
        "REKAP NPB PER HARI": f"02. {kode_cabang} REGISTER REKAP NPB PERHARI.xlsx",
        "SJ": f"09. {kode_cabang} REGISTER SURAT JALAN.pdf",
        "TAC": f"10. {kode_cabang} REGISTER TAC.pdf"
    }

    # 2. Mapping Penamaan Bulanan
    naming_bulanan = {
        "DAFTAR PEMBELIAN": f"{kode_cabang} Daftar Pembelian Ringkasan Divisi_Departement_Kategori.pdf",
        "RETUR PEMBELIAN": f"{kode_cabang} DAFTAR RETUR PEMBELIAN.pdf",
        "BAPB": f"{kode_cabang} Register Berita Acara Pemusnahan Barang.pdf",
        "BARANG BAIK RETUR": f"{kode_cabang} Register Daftar Barang Baik ke Retur.pdf",
        "BARANG BAIK RUSAK": f"{kode_cabang} Register Daftar Barang Baik ke Rusak.pdf",
        "BPB BATAL": f"{kode_cabang} Register Bukti Pembatalan Penerimaan Barang.pdf",
        "BPB": f"{kode_cabang} Register Bukti Penerimaan Barang_{ts}.xlsx",
        "MPP": f"{kode_cabang} Register Memo Penyesuaian Persediaan.pdf",
        "MPP BATAL": f"{kode_cabang} Register Pembatalan Memo Penyesuaian Persediaan.pdf",
        "NBH": f"{kode_cabang} Register Nota NBH.pdf",
        "NBH BATAL": f"{kode_cabang} Register Pembatalan Nota NBH.pdf",
        "NPB BATAL": f"{kode_cabang} Register Pembatalan Pengeluaran Barang.pdf",
        "NPB EXCEL": f"{kode_cabang} REGISTER NOTA PENGELUARAN BARANG_{ts}.xlsx",
        "REPACKING": f"{kode_cabang} Register Repacking.pdf",
        "RUBAH STATUS": f"{kode_cabang} Register Bukti Perubahan Status.pdf",
        "SJ": f"{kode_cabang} Register Surat Jalan.pdf",
        "SJ BATAL": f"{kode_cabang} Register Pembatalan Surat Jalan.pdf",
        "TAC": f"{kode_cabang} Register Transfer Antar Cabang.pdf",
        "TAC BATAL": f"{kode_cabang} Register Pembatalan Transfer Antar Cabang.pdf",
        "PEMBELIAN PER HARI": f"{kode_cabang} Register Pembelian Per Hari_{ts}.xlsx",
        "REKAP NPB PER HARI": f"{kode_cabang} REGISTER REKAP NPB(RETUR) PERHARI_{ts}.xlsx",
        "BPB NPB PER PLU": f"{kode_cabang} Register_BPB_NPB_per_PLU_{ts}.xlsx"
    }

    for grup, lap_item in URL_TEMPLATES.items():
        for nama_laporan, tipe_dict in lap_item.items():
            
            # Logika Filter & Penamaan
            if mode_input == "Mingguan":
                if nama_laporan in LAPORAN_KHUSUS_MINGGUAN:
                    file_name = naming_mingguan.get(nama_laporan)
                else:
                    stats["skip"] += 1
                    continue
            else:
                file_name = naming_bulanan.get(nama_laporan)
            
            if not file_name: continue

            for tipe_file, template in tipe_dict.items():
                final_url = template.format(BASE_URL=BASE_URL, tgl_awal=tgl_awal, tgl_akhir=tgl_akhir)
                full_path = os.path.join(target_path, file_name)
                
                try:
                    hapus_file_lama(full_path)
                    
                    if "PENYESUAIAN STOCK" in nama_laporan:
                        download_pdf_from_url(final_url, full_path, driver)
                    elif "pdf" in tipe_file.lower():
                        main_window = driver.current_window_handle
                        driver.execute_script(f"window.open('{final_url}', '_blank');")
                        time.sleep(3)
                        cetak_pdf(driver, full_path)
                        driver.switch_to.window(main_window)
                    else: # EXCEL
                        download_excel_using_selenium(driver, final_url)
                        rename_and_move_file(downloads_folder, target_path, file_name)

                    stats["sukses"] += 1
                    time.sleep(1)
                except Exception as e:
                    print(f"Gagal menarik {nama_laporan}: {e}")
                    stats["gagal"] += 1

    return (
        f"Selesai! Mode: {mode_input} | "
        f"Sukses: {stats['sukses']}, "
        f"Gagal: {stats['gagal']}, "
        f"Skipped: {stats['skip']}"
    )