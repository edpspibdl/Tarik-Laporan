import os
import time
from datetime import datetime
from utility import (
    rename_and_move_file, hapus_file_lama,
    download_excel_using_selenium, cetak_pdf, download_pdf_from_url
)

def download_pdf_lpt(driver, url, file_name, target_path): 
    os.makedirs(target_path, exist_ok=True)
    full_path = os.path.join(target_path, file_name)
    hapus_file_lama(full_path)

    # Laporan tertentu butuh render PDF via print window
    cetak_pdf_files = ["Evaluasi Langganan Per Member", "LAPORAN PERHITUNGAN PPN OUT SALES"]

    if any(keyword in file_name for keyword in cetak_pdf_files):
        main_window = driver.current_window_handle
        driver.execute_script(f"window.open('{url}', '_blank');")
        time.sleep(3)
        cetak_pdf(driver, full_path)
        driver.switch_to.window(main_window)
    else:
        download_pdf_from_url(url, full_path, driver)

def download_excel_lpt(driver, url, file_name, target_path):
    downloads_folder = os.path.join(os.path.expanduser("~"), "Downloads")
    os.makedirs(target_path, exist_ok=True)
    full_path = os.path.join(target_path, file_name)
    hapus_file_lama(full_path)
    
    download_excel_using_selenium(driver, url)
    rename_and_move_file(downloads_folder, target_path, file_name)

def laporan_lpt_ui(driver, BASE_URL, tgl_awal, tgl_akhir, config, mode="Mingguan"):
    """
    Fungsi LPT: Menggunakan data KODE_CABANG dan PATH dari config.
    Validasi sudah dilakukan di main.py.
    """
    try:
        kode_cabang = config.get("KODE_CABANG")
        mode_input = mode.strip().capitalize()
        
        # Penentuan Path
        target_path = config.get("PATH_BULANAN") if mode_input == "Bulanan" else config.get("PATH_MINGGUAN")
        os.makedirs(target_path, exist_ok=True)
        
        timestamp_str = datetime.now().strftime("%d%m%Y_%H%M%S")
        tgl1_fmt, tgl2_fmt = tgl_awal.replace('/', '-'), tgl_akhir.replace('/', '-')
        # 2. Periode untuk nama file PDF (Contoh: 01_03_2026 - 31_03_2026)
        periode_file = f"{tgl_awal.replace('/', '_')} - {tgl_akhir.replace('/', '_')}"
        
        # Logika Penamaan File
        if mode_input == "Bulanan":
            nama_lpt_excel = f"{kode_cabang} lap_jual_perhari-excel-{timestamp_str}.xlsx"
        else:
            nama_lpt_excel = f"03. {kode_cabang} LPT PER HARI.xlsx"

        # 4. DAFTAR LAPORAN LPT
        laporan_list = [
            # LPT PER HARI
            {
                "nama": nama_lpt_excel,
                "url": f"{BASE_URL}/fo/laporan-kasir/penjualan/printdocumentmenu4?date1={tgl1_fmt}&date2={tgl2_fmt}&export_type=excel&ekspor=T&lst_print=INDOGROSIR",
                "tipe": "EXCEL",
                "is_wajib_mingguan": True 
            },
            # PPN OUT SALES
            {
                "nama": f"{kode_cabang} LAPORAN PERHITUNGAN PPN OUT SALES.pdf",
                "url": f"{BASE_URL}/fo/laporan-kasir/penjualan/printdocumentmenu6?date1={tgl1_fmt}&date2={tgl2_fmt}&cetak=1&export_type=pdf",
                "tipe": "PDF"
            },
        
            {
                "nama": f"{kode_cabang} lap_jual_perdept-excel-{timestamp_str}.xlsx",
                "url": f"{BASE_URL}/fo/laporan-kasir/penjualan/printdocumentmenu2?date1={tgl1_fmt}&date2={tgl2_fmt}&grosira=T&export=T&export_type=excel&lst_print=INDOGROSIR%20ALL%20[IGR%20+%20(OMI/IDM)]",
                "tipe": "EXCEL"
            },
            {
                "nama": f"{kode_cabang} Evaluasi Langganan Per Member {periode_file}.pdf",
                "url": f"{BASE_URL}/fo/laporan-kasir/rekap-evaluasi/print-rekap?tgl1={tgl_awal}&tgl2={tgl_akhir}&member1=&member2=&outlet1=&outlet2=&suboutlet1=&suboutlet2=&jenis_customer=ALL&monitoring=ALL",
                "tipe": "PDF"
            },
        ]

        stats = {"total": 0, "success": 0}
        for item in laporan_list:
            if mode_input == "Mingguan" and not item.get("is_wajib_mingguan"):
                continue
                
            stats["total"] += 1
            if item["tipe"] == "EXCEL":
                download_excel_lpt(driver, item["url"], item["nama"], target_path)
            else:
                download_pdf_lpt(driver, item["url"], item["nama"], target_path)
            stats["success"] += 1
            
        return f"LPT Berhasil ({mode_input}): {stats['success']}/{stats['total']}"

    except Exception as e:
        return f"Gagal LPT: {str(e)}"