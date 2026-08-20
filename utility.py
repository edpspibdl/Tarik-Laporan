import os
import time
import shutil
import base64
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By

def setup_driver():
    os.makedirs(download_folder, exist_ok=True)
    chrome_options = Options()
    chrome_options.add_argument("--incognito")
    prefs = {
        "download.default_directory": download_folder,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True,
        "plugins.always_open_pdf_externally": True,
        "profile.default_content_settings.popups": 0,
    }
    chrome_options.add_experimental_option("prefs", prefs)
    driver = webdriver.Chrome(options=chrome_options)
    return driver

def rename_and_move_file(source_folder, target_folder, new_name):
    while True:
        files = [f for f in os.listdir(source_folder) if f.endswith(".xlsx")]
        if files:
            newest_file = max(files, key=lambda f: os.path.getmtime(os.path.join(source_folder, f)))
            print(f"File ditemukan di {source_folder}: {newest_file}")

            old_path = os.path.join(source_folder, newest_file)
            new_path = os.path.join(target_folder, new_name)
            try:
                shutil.move(old_path, new_path)
                print(f"File berhasil dipindahkan dan diganti nama menjadi: {new_name}")
                break
            except Exception as e:
                print(f"Gagal memindahkan file: {e}")
        time.sleep(1)


def hapus_file_lama(full_path):
    if os.path.exists(full_path):
        try:
            os.remove(full_path)
            print(f"File lama berhasil dihapus: {full_path}")
        except Exception as e:
            print(f"Gagal hapus file lama: {e}")

def download_excel_using_selenium(driver, url):
    driver.get(url)
    print(f"Permintaan download Excel dari URL: {url}")
    time.sleep(10)  # Adjust jika perlu

def cetak_pdf(driver, full_path):
    import base64
    original_window = driver.current_window_handle
    timeout = 10
    for _ in range(timeout):
        if len(driver.window_handles) > 1:
            break
        time.sleep(1)
    else:
        print("Tab baru tidak ditemukan.")
        driver.quit()
        exit()

    new_window = [w for w in driver.window_handles if w != original_window][0]
    driver.switch_to.window(new_window)

    result = driver.execute_cdp_cmd("Page.printToPDF", {"printBackground": True})
    pdf_data = base64.b64decode(result['data'])
    with open(full_path, "wb") as f:
        f.write(pdf_data)
    print(f"File berhasil di-download dan disimpan di {full_path}")

    driver.close()
    driver.switch_to.window(original_window)

def download_pdf_from_url(url, save_path, driver=None):
    """
    Download PDF dari URL. Jika driver Selenium diberikan, gunakan cookies session dari Selenium.
    """
    headers = {"User-Agent": "Mozilla/5.0"}
    session = requests.Session()

    if driver:
        # Ambil cookies dari Selenium dan set ke session requests
        for cookie in driver.get_cookies():
            session.cookies.set(cookie['name'], cookie['value'])
        response = session.get(url, headers=headers)
    else:
        response = requests.get(url, headers=headers)

    if response.status_code == 200 and response.headers.get("Content-Type", "").startswith("application/pdf"):
        with open(save_path, "wb") as f:
            f.write(response.content)
        print(f"File PDF berhasil didownload dan disimpan di {save_path}")
    else:
        print(f"Gagal download file, status code: {response.status_code}, content-type: {response.headers.get('Content-Type')}")