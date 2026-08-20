from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select, WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def login(driver, wait, username, password, pilihan_dropdown):
    try:
        # ⚡ Tunggu dropdown CEPAT (lebih strict)
        dropdown = wait.until(EC.element_to_be_clickable((By.ID, "koneksi")))
        Select(dropdown).select_by_value("igr" if pilihan_dropdown.lower() == "prod" else "sim")

        # ⚡ Ambil element SEKALI (biar gak bolak balik cari DOM)
        user_el = wait.until(EC.visibility_of_element_located((By.ID, "username")))
        pass_el = driver.find_element(By.ID, "password")

        # ⚡ Clear + send langsung (lebih cepat)
        user_el.clear()
        user_el.send_keys(username)

        pass_el.clear()
        pass_el.send_keys(password)
        pass_el.send_keys(Keys.RETURN)

        # ⚡ Handle popup (TIDAK WAJIB ADA)
        try:
            ok_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.CLASS_NAME, "swal2-confirm"))
            )
            ok_button.click()
        except:
            pass  # kalau gak ada popup, lanjut aja (biar gak nunggu lama)

        return True

    except Exception as e:
        raise Exception(f"Login gagal ({username}): {str(e)}")