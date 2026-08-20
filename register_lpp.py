import os
import time
from datetime import datetime
from utility import rename_and_move_file, hapus_file_lama, download_excel_using_selenium, cetak_pdf

def lpp_pdf(driver, url_1, url_2, pdf_files, download_path, type_laporan="pdf"):
    os.makedirs(download_path, exist_ok=True)
    for file in pdf_files:
        hapus_file_lama(os.path.join(download_path, file))

    main_window = driver.current_window_handle
    url_1 = url_1.replace("{type_laporan}", type_laporan)
    url_2 = url_2.replace("{type_laporan}", type_laporan)
    
    urls = [url_1, url_2]
    for i, pdf_file in enumerate(pdf_files):
        url = urls[i] if i < len(urls) else urls[0]
        full_path = os.path.join(download_path, pdf_file)
        driver.execute_script(f"window.open('{url}', '_blank');")
        time.sleep(2)
        cetak_pdf(driver, full_path)
        driver.switch_to.window(main_window)

def lpp_excel(driver, url_1, url_2, excel_files, download_path, type_laporan="excel"):
    os.makedirs(download_path, exist_ok=True)
    for file in excel_files:
        hapus_file_lama(os.path.join(download_path, file))

    url_1 = url_1.replace("{type_laporan}", type_laporan)
    url_2 = url_2.replace("{type_laporan}", type_laporan)
    
    urls = [url_1, url_2]
    downloads_folder = os.path.join(os.path.expanduser("~"), "Downloads")

    for i, excel_file in enumerate(excel_files):
        url = urls[i] if i < len(urls) else urls[0]
        download_excel_using_selenium(driver, url)
        rename_and_move_file(downloads_folder, download_path, excel_file)

def download_semua_lpp(driver, BASE_URL, tgl_awal, tgl_akhir, config, mode="Mingguan", rinci=False):
    try:
        kode_cabang = config.get("KODE_CABANG")
        mode_input = mode.strip().capitalize()
        
        # Penentuan Path
        download_path = config.get("PATH_BULANAN") if mode_input == "Bulanan" else config.get("PATH_MINGGUAN")
        os.makedirs(download_path, exist_ok=True)
        
        timestamp_str = datetime.now().strftime("%d%m%Y_%H%M%S")

        # Pilihan laporan berdasarkan mode
        if mode_input == "Bulanan":
            daftar_pilihan = ["LPP01", "LPP01RINCI", "LPP01ICC", "LPP02", "LPP02RINCI", "LPP02ICC", "LPP03", "LPP03RINCI", "LPP03ICC"]
        else:
            daftar_pilihan = ["LPP01", "LPP02", "LPP03"]

        for pilihan_menu in daftar_pilihan:
            pdf_files, excel_files, menu_param, filter_supp = [], [], "", ""

            if pilihan_menu == "LPP01":
                pdf_files = [f"{kode_cabang}__ POSISI & MUTASI PERSEDIAAN BARANG BAIK __.pdf", f"{kode_cabang} LAPORAN REKAP ADJUSTMENT STOCK OPNAME.pdf"]
                menu_param = "LPP01"
            elif pilihan_menu == "LPP01RINCI":
                excel_files = [f"{kode_cabang} POSISI & MUTASI PERSEDIAAN BARANG BAIK_{timestamp_str}.xlsx", f"{kode_cabang} LAPORAN RINCIAN ADJUSTMENT STOCK OPNAME_{timestamp_str}.xlsx"]
                menu_param = "LPP02"
            elif pilihan_menu == "LPP02":
                pdf_files = [f"{kode_cabang}__ POSISI & MUTASI PERSEDIAAN BARANG RETUR __.pdf"]
                menu_param = "LPP08"
            elif pilihan_menu == "LPP02RINCI":
                excel_files = [f"{kode_cabang} POSISI & MUTASI PERSEDIAAN BARANG RETUR_{timestamp_str}.xlsx"]
                menu_param = "LPP09"
            elif pilihan_menu == "LPP03":
                pdf_files = [f"{kode_cabang}__ POSISI & MUTASI PERSEDIAAN BARANG RUSAK __.pdf"]
                menu_param = "LPP10"
            elif pilihan_menu == "LPP03RINCI":
                excel_files = [f"{kode_cabang} POSISI & MUTASI PERSEDIAAN BARANG RUSAK_{timestamp_str}.xlsx"]
                menu_param = "LPP11"
            else: continue

            # Overwrite untuk Mingguan
            if mode_input == "Mingguan":
                pdf_files = [] 
                mapping = {"LPP01": f"06. {kode_cabang} LPP BAIK.xlsx", "LPP02": f"07. {kode_cabang} LPP RETUR.xlsx", "LPP03": f"08. {kode_cabang} LPP RUSAK.xlsx"}
                if pilihan_menu in mapping: excel_files = [mapping[pilihan_menu]]

            base_url_1 = f"{BASE_URL}/bo/lpp/register-lpp/cetak?menu={menu_param}&export_type={{type_laporan}}&periode1={tgl_awal}&periode2={tgl_akhir}{filter_supp}&tipe=3"
            base_url_2 = f"{BASE_URL}/bo/lpp/register-lpp/cetak-bagian-2?menu={menu_param}&export_type={{type_laporan}}&periode1={tgl_awal}&periode2={tgl_akhir}{filter_supp}&tipe=3"

            if pdf_files: lpp_pdf(driver, base_url_1, base_url_2, pdf_files, download_path)
            if excel_files: lpp_excel(driver, base_url_1, base_url_2, excel_files, download_path)

        return f"LPP {mode_input} Sukses"
    except Exception as e:
        return f"Gagal LPP: {str(e)}"