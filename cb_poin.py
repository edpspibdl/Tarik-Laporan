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

def laporan_cb_poin_ui(driver, BASE_URL, tgl_awal, tgl_akhir, config, mode="Mingguan"):
    """
    Fungsi utama CB Poin: Mengambil KODE_CABANG dan PATH dari objek config.
    """
    try:
        # 1. Ambil data dari config (Pasti ada karena sudah divalidasi di main.py)
        kode_cabang = config.get("KODE_CABANG")
        mode_input = mode.strip().capitalize()
        
        # Penentuan Path berdasarkan mode
        target_path = config.get("PATH_BULANAN") if mode_input == "Bulanan" else config.get("PATH_MINGGUAN")
        os.makedirs(target_path, exist_ok=True)
        
        # 2. Persiapan Parameter URL & Penamaan
        timestamp_str = datetime.now().strftime("%d%m%Y_%H%M%S")
        tgl_awal_url = tgl_awal.replace('/', '-')
        tgl_akhir_url = tgl_akhir.replace('/', '-')
        
        results = {"total": 0, "success": 0, "error": 0, "skip": 0}

        # 3. Daftar Tugas (Tasks)
        tasks = [
            (
                f"{kode_cabang} lap_trn_vcr.pdf",
                f"{BASE_URL}/fo/laporan-kasir/transaksivoucher/print?date1={tgl_awal_url}&date2={tgl_akhir_url}",
                "PDF_URL" 
            ),
            (
                f"{kode_cabang} LAPORAN POTONGAN_EVENT_ITEM.pdf",
                f"{BASE_URL}/fo/laporan-kasir/cei/printdoc?dateA={tgl_awal_url}&dateB={tgl_akhir_url}&event1=nodata&event2=nodata&dimensions=all&type_laporan=promosi",
                "PDF_PRINT" 
            ),
            (
                f"{kode_cabang} LAPORAN POTONGAN PER EVENT PROMOSI PER HARI.pdf",
                f"{BASE_URL}/fo/laporan-kasir/cei/printdoc?dateA={tgl_awal_url}&dateB={tgl_akhir_url}&event1=nodata&event2=nodata&dimensions=all&type_laporan=hari",
                "PDF_PRINT" 
            ),
            (
                f"{kode_cabang} Lap Potongan Per Event Promosi-all_{timestamp_str}.xlsx",
                f"{BASE_URL}/fo/laporan-kasir/cei/downloadExcel?dateA={tgl_awal_url}&dateB={tgl_akhir_url}&event1=nodata&event2=nodata&dimensions=all&type_laporan=promosi",
                "EXCEL" 
            ),
            (
                f"{kode_cabang} LAPORAN RINCIAN PEROLEHAN REWARD POIN_{timestamp_str}.xlsx",
                f"{BASE_URL}/fo/point-reward-member-merah/perolehan-point-reward-per-tanggal/cetak?menu=detail&tgl1={tgl_awal}&tgl2={tgl_akhir}",
                "EXCEL" 
            )
        ]

        # 4. Mapping Nama Khusus Mingguan
        mapping_mingguan = {
            f"{kode_cabang} lap_trn_vcr.pdf": f"04. {kode_cabang} LAPORAN SALES VOUCHER.pdf",
            f"{kode_cabang} LAPORAN POTONGAN_EVENT_ITEM.pdf": f"05. {kode_cabang} LAPORAN POTONGAN PER EVENT PROMOSI (CASHBACK).pdf",
            f"{kode_cabang} LAPORAN RINCIAN PEROLEHAN REWARD POIN_{timestamp_str}.xlsx": f"11. {kode_cabang} LAPORAN RINCIAN PEROLEHAN REWARD POIN.xlsx"
        }

        # 5. Eksekusi
        for filename_orig, url, mode_type in tasks:
            try:
                # Filter Mingguan: Hanya download yang ada di mapping
                if mode_input == "Mingguan":
                    if filename_orig not in mapping_mingguan:
                        results["skip"] += 1
                        continue
                    filename_final = mapping_mingguan[filename_orig]
                else:
                    filename_final = filename_orig

                results["total"] += 1
                full_path = os.path.join(target_path, filename_final)
                hapus_file_lama(full_path)

                # --- PROSES DOWNLOAD ---
                if mode_type == "PDF_URL":
                    download_pdf_from_url(url, full_path, driver)
                
                elif mode_type == "PDF_PRINT":
                    main_window = driver.current_window_handle
                    driver.execute_script(f"window.open('{url}', '_blank');")
                    time.sleep(3)
                    cetak_pdf(driver, full_path)
                    driver.switch_to.window(main_window)
                    time.sleep(1)

                elif mode_type == "EXCEL":
                    downloads_folder = os.path.join(os.path.expanduser("~"), "Downloads")
                    download_excel_using_selenium(driver, url)
                    rename_and_move_file(downloads_folder, target_path, filename_final)

                # Cek hasil akhir
                if os.path.exists(full_path):
                    results["success"] += 1
                else:
                    results["error"] += 1
                    
            except Exception as e:
                results["error"] += 1

        return f"✅ CB Poin Selesai! Mode: {mode_input} | Sukses: {results['success']}, Skip: {results['skip']}"

    except Exception as e:
        return f"❌ Gagal CB Poin: {str(e)}"