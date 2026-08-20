import threading
import customtkinter as ctk
import os
import time
import shutil
from datetime import datetime
from tkinter import messagebox, filedialog
from tkcalendar import Calendar
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

# === IMPORT INTERNAL MODULES ===
try:
    from login import login
    from register_lpp import download_semua_lpp
    from backoffice import lap_backoffice_ui
    from cb_poin import laporan_cb_poin_ui
    from lpt import laporan_lpt_ui
except ImportError as e:
    print(f"Warning: Internal modules missing! {e}")

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class AutomationApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.calendar_window = None
        
        # --- 1. INITIAL DATA ---
        self.config = self.load_config()
        self.kode_cabang = self.config.get("KODE_CABANG", "BDL 1R")
        self.base_url = self.config.get("BASE_URL")
        self.save_path = "" 
        
        # --- 2. WINDOW SETUP ---
        self.window_width = 1100
        self.window_height = 750
        self.title("Automation Laporan - EDP 1R")
        
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{self.window_width}x{self.window_height}+{(sw-self.window_width)//2}+{(sh-self.window_height)//2}")
        self.resizable(False, False)
        
        self.driver = None
        self.report_mode = ""      
        self.connection_type = "sim"  

        self.container = ctk.CTkFrame(self, fg_color="#0f172a", corner_radius=0) 
        self.container.pack(expand=True, fill="both")

        self.show_selection_menu()

    # ==========================================================
    # CONFIGURATION ENGINE
    # ==========================================================
    def load_config(self):
        path = os.path.join(os.path.dirname(__file__), "config.txt")
        defaults = {
            "KODE_CABANG": "", "BASE_URL": "http://172.31.146.190",
            "RST_USER": "RST", "RST_PASS": "RST",
            "ADM_USER": "ADM", "ADM_PASS": "ADMINSP1",
            "PATH_MINGGUAN": "", "PATH_BULANAN": ""
        }
        if os.path.exists(path):
            cfg = {}
            with open(path, "r") as f:
                for line in f:
                    if "=" in line:
                        k, v = line.strip().split("=", 1)
                        cfg[k.strip()] = v.strip()
            return {**defaults, **cfg}
        return defaults

    def save_config(self, new_cfg):
        path = os.path.join(os.path.dirname(__file__), "config.txt")
        try:
            with open(path, "w") as f:
                for k, v in new_cfg.items(): f.write(f"{k}={v}\n")
            self.config = new_cfg
            messagebox.showinfo("Success", "Configuration saved!")
        except Exception as e: messagebox.showerror("Error", str(e))

    # ==========================================================
    # UI: NAVIGATION & VALIDATION
    # ==========================================================
    def clear_container(self):
        for widget in self.container.winfo_children(): widget.destroy()

    def start_dashboard(self, mode):
        k_cabang = self.config.get("KODE_CABANG")
        p_mingguan = self.config.get("PATH_MINGGUAN")
        p_bulanan = self.config.get("PATH_BULANAN")

        if not k_cabang or not p_mingguan or not p_bulanan:
            messagebox.showwarning("Data Tidak Lengkap", 
                                 "Harap lengkapi Kode Cabang dan Path Laporan di menu Settings!")
            self.show_settings_frame()
            return

        self.report_mode = mode
        self.connection_type = self.conn_select.get()
        self.save_path = p_mingguan if mode == "Mingguan" else p_bulanan
        
        self.setup_main_dashboard()
        self.safe_run(self.init_browser_and_login)

    # ==========================================================
    # UI: MAIN SCREENS
    # ==========================================================
    def show_selection_menu(self):
        self.clear_container()
        menu_frame = ctk.CTkFrame(self.container, width=450, height=550, corner_radius=25, 
                                  fg_color="#1e293b", border_width=1, border_color="#334155")
        menu_frame.place(relx=0.5, rely=0.5, anchor="center")
        menu_frame.pack_propagate(False)

        ctk.CTkLabel(menu_frame, text="Automation Laporan", font=("Inter", 28, "bold"), text_color="#38bdf8").pack(pady=(40, 5))
        ctk.CTkLabel(menu_frame, text=f"Development By EDP 1R", font=("Inter", 12), text_color="#64748b").pack(pady=(0, 30))

        ctk.CTkLabel(menu_frame, text="DATABASE TARGET", font=("Inter", 10, "bold"), text_color="#64748b").pack()
        self.conn_select = ctk.CTkSegmentedButton(menu_frame, values=["sim", "prod"], height=38)
        self.conn_select.set("sim")
        self.conn_select.pack(pady=10, padx=80, fill="x")

        ctk.CTkButton(menu_frame, text="LAPORAN MINGGUAN", fg_color="#10b981", height=50, corner_radius=12,
                     font=("Inter", 14, "bold"), command=lambda: self.start_dashboard("Mingguan")).pack(pady=8, padx=80, fill="x")
        
        ctk.CTkButton(menu_frame, text="LAPORAN BULANAN", fg_color="#3b82f6", height=50, corner_radius=12,
                     font=("Inter", 14, "bold"), command=lambda: self.start_dashboard("Bulanan")).pack(pady=8, padx=80, fill="x")

        ctk.CTkButton(menu_frame, text="SETTINGS", fg_color="#475569", height=40, corner_radius=12,
                     command=self.show_settings_frame).pack(pady=(20, 0), padx=80, fill="x")

    def setup_main_dashboard(self):
        self.clear_container()
        self.container.grid_columnconfigure(1, weight=1)
        self.container.grid_rowconfigure(0, weight=1)
        
        self.sidebar = ctk.CTkFrame(self.container, width=320, corner_radius=0, fg_color="#1e293b")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.pack_propagate(False)
        
        ctk.CTkLabel(self.sidebar, text=f"{self.report_mode.upper()} REPORT", font=("Inter", 20, "bold"), text_color="#38bdf8").pack(pady=(30, 20))

        d_f = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        d_f.pack(fill="x", padx=30)
        self.entry_tgl_awal = self.create_styled_entry(d_f, "📅 Tanggal Awal")
        self.entry_tgl_awal.bind("<Button-1>", lambda e: self.show_calendar(self.entry_tgl_awal))
        self.entry_tgl_akhir = self.create_styled_entry(d_f, "📅 Tanggal Akhir")
        self.entry_tgl_akhir.bind("<Button-1>", lambda e: self.show_calendar(self.entry_tgl_akhir))

        s_f = ctk.CTkFrame(self.sidebar, fg_color="#0f172a", corner_radius=10, height=80)
        s_f.pack(fill="x", padx=30, pady=20)
        self.status_indicator = ctk.CTkLabel(s_f, text="● CONNECTING...", font=("Inter", 12, "bold"), text_color="#f59e0b")
        self.status_indicator.pack(expand=True)

        self.download_container = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.download_container.pack(fill="x", padx=30)

        # === FOOTER SECTION ===
        # 3. Footer "Menyala" (Ditaruh setelah tombol agar berada di posisi terbawah sidebar)
        footer_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        footer_frame.pack(side="bottom", fill="x", pady=(0, 10))
        
        ctk.CTkLabel(
            footer_frame, 
            text="DEVELOPMENT BY EDP SPI 1R", 
            font=("Inter", 11, "bold"), 
            text_color="#38bdf8"
        ).pack()
        # ======================

        f_n = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        f_n.pack(side="bottom", fill="x", pady=(0, 25), padx=30)
        ctk.CTkButton(f_n, text="Buka Folder", height=38, fg_color="#334155", command=self.open_folder).pack(fill="x", pady=5)
        ctk.CTkButton(f_n, text="Menu Utama", height=32, fg_color="transparent", border_width=1, command=self.show_selection_menu).pack(fill="x")

        self.main_area = ctk.CTkFrame(self.container, corner_radius=15, fg_color="#020617")
        self.main_area.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")
        
        self.log_view = ctk.CTkTextbox(self.main_area, font=("Consolas", 12), fg_color="#0a0f1e", border_color="#1e293b", border_width=1)
        self.log_view.pack(expand=True, fill="both", padx=20, pady=20)
        self.progress_bar = ctk.CTkProgressBar(self.main_area, height=4, progress_color="#38bdf8")

    # ==========================================================
    # LOGIC: AUTOMATION ENGINE
    # ==========================================================
    def init_browser_and_login(self):
        # Update status saat proses dimulai
        mode_str = self.connection_type.upper()
        self.status_indicator.configure(
            text=f"● CONNECTING... ({mode_str})", 
            text_color="#f59e0b"
        )
        
        self.progress_bar.pack(fill="x", padx=20, pady=(0, 10))
        self.progress_bar.start()
        
        try:
            opt = Options()
            opt.add_argument("--headless=new") 
            opt.add_argument("--disable-gpu")
            opt.add_argument("--no-sandbox")
            opt.add_argument("--disable-dev-shm-usage")
            opt.add_argument("--blink-settings=imagesEnabled=false") 
            opt.page_load_strategy = 'eager'

            self.driver = webdriver.Chrome(service=Service(), options=opt)
            self.driver.set_page_load_timeout(60)
            self.driver.implicitly_wait(10)

            self.driver.get(self.base_url)
            wait = WebDriverWait(self.driver, 15)

            def do_login(user, pwd):
                for _ in range(2):
                    try:
                        login(self.driver, wait, user, pwd, self.connection_type)
                        return True
                    except Exception:
                        time.sleep(2)
                return False

            if not do_login(self.config["RST_USER"], self.config["RST_PASS"]):
                raise Exception("Login RST gagal")

            if not do_login(self.config["ADM_USER"], self.config["ADM_PASS"]):
                raise Exception("Login ADM gagal")

            self.log("✅ LOGIN OTOMATIS BERHASIL.")
            
            # Update status setelah berhasil login
            self.status_indicator.configure(
                text=f"● CONNECTED ({mode_str})", 
                text_color="#10b981"
            )
            
            self.after(0, self.show_download_button)

        except Exception as e:
            self.log(f"❌ Error: {e}")
            self.status_indicator.configure(text="● FAILED", text_color="#ef4444")
        finally:
            self.progress_bar.stop()
            self.progress_bar.pack_forget()

    def show_download_button(self):
        for widget in self.download_container.winfo_children(): widget.destroy()
        
        ctk.CTkButton(self.download_container, text="START DOWNLOAD ALL", fg_color="#10b981", 
                      height=45, font=("Inter", 13, "bold"), command=self.run_all_process).pack(fill="x", pady=(5, 12))
        
        ctk.CTkLabel(self.download_container, text="DOWNLOAD SUB LAPORAN", font=("Inter", 10, "bold"), text_color="#64748b").pack(pady=(0, 5))
        
        menu_items = [
            ("DOWNLOAD LPP", [(download_semua_lpp, "LPP")], "#3b82f6"),
            ("DOWNLOAD LPT", [(laporan_lpt_ui, "LPT")], "#475569"),
            ("DOWNLOAD CB POIN", [(laporan_cb_poin_ui, "CB POIN")], "#475569"),
            ("DOWNLOAD BACKOFFICE", [(lap_backoffice_ui, "BACKOFFICE")], "#475569")
        ]
        
        for text, task_list, color in menu_items:
            ctk.CTkButton(
                self.download_container, 
                text=text, 
                fg_color=color, 
                height=35, 
                font=("Inter", 11, "bold"),
                command=lambda t=task_list: self.run_process(t)
            ).pack(fill="x", pady=3)

    # ==========================================================
    # LOGIC: WORKFLOW HANDLERS
    # ==========================================================
    def run_all_process(self):

        tgl_a, tgl_k = self.entry_tgl_awal.get(), self.entry_tgl_akhir.get()
        if not tgl_a or not tgl_k or "📅" in tgl_a:
            messagebox.showerror("Error", "Pilih rentang tanggal terlebih dahulu!")
            return
            
        threading.Thread(target=self._workflow_all, args=(tgl_a, tgl_k), daemon=True).start()

    def _workflow_all(self, tgl_a, tgl_k):

        try:
            if self.driver is None:
                self.init_browser_and_login()
                time.sleep(2)
            
            if self.driver:
                # Jalankan download massal
                self._execute_automation(tgl_a, tgl_k, tasks=None)

                # Jika mode bulanan, jalankan arsip
                if self.report_mode == "Bulanan":
                    self.archive_and_clean_bulanan()
                
                self.after(0, lambda: messagebox.showinfo("Done", "Seluruh laporan berhasil diproses!"))
        except Exception as e:
            self.log(f"⚠️ Workflow Error: {e}")

    def run_process(self, custom_tasks=None):

        tgl_a, tgl_k = self.entry_tgl_awal.get(), self.entry_tgl_akhir.get()
        if not tgl_a or not tgl_k or "📅" in tgl_a:
            messagebox.showerror("Error", "Pilih rentang tanggal terlebih dahulu!")
            return

        if self.driver is None:
            threading.Thread(target=self._restart_and_run, args=(tgl_a, tgl_k, custom_tasks), daemon=True).start()
        else:
            threading.Thread(target=self._execute_automation, args=(tgl_a, tgl_k, custom_tasks), daemon=True).start()

    def _restart_and_run(self, tgl_a, tgl_k, tasks=None):
        try:
            self.init_browser_and_login()
            time.sleep(2) 
            if self.driver:
                self._execute_automation(tgl_a, tgl_k, tasks)
        except Exception as e:
            self.log(f"Gagal memulai ulang sesi: {e}")

    def _execute_automation(self, tgl_a, tgl_k, tasks=None):
        try:
            self.log(f"--- START PROCESS ({self.report_mode}) ---")
            start_time = time.time() # Catat waktu mulai
            
            if tasks is None:
                tasks = [
                    (download_semua_lpp, "LPP"),
                    (laporan_lpt_ui, "LPT"),
                    (laporan_cb_poin_ui, "CB POIN"),
                    (lap_backoffice_ui, "BACKOFFICE"),
                ]

            total = len(tasks)
            self.after(0, lambda: self.progress_bar.pack(fill="x", padx=20, pady=(0, 10)))
            self.after(0, lambda: self.progress_bar.set(0))

            for i, (func, name) in enumerate(tasks):
                try:
                    if not self.driver: break
                    self.log(f"Memproses {name}...")
                    
                    # Eksekusi fungsi
                    func(self.driver, self.base_url, tgl_a, tgl_k, self.config, mode=self.report_mode)
                    
                    self.log(f"✅ {name} SELESAI")
                    prog = (i + 1) / total
                    self.after(0, lambda p=prog: self.progress_bar.set(p))
                    time.sleep(1) 
                except Exception as e:
                    self.log(f"❌ {name} ERROR: {str(e)}")

            # --- PERHITUNGAN DURASI ---
            end_time = time.time()
            elapsed_minutes = (end_time - start_time) / 60
            self.log(f"--- DOWNLOAD SELESAI ---")
            self.log(f"⏱ Total waktu yang diperlukan: {elapsed_minutes:.2f} menit.")
            
        except Exception as e:
            self.log(f"⚠️ SYSTEM ERROR: {str(e)}")
        finally:
            self.after(0, lambda: self.progress_bar.pack_forget())

    # ==========================================================
    # LOGIC: ARCHIVING SYSTEM (DYNAMIC)
    # ==========================================================
    def archive_and_clean_bulanan(self):

        try:
            source_dir = self.config.get("PATH_BULANAN")
            if not source_dir or not os.path.exists(source_dir):
                self.log("⚠️ Skip Arsip: Path Bulanan tidak ditemukan.")
                return

            if not os.listdir(source_dir):
                self.log("⚠️ Folder Bulanan kosong, tidak ada yang diarsipkan.")
                return

            # Dinamis Waktu
            now = datetime.now()
            tahun = now.strftime("%Y")
            nama_bulan = now.strftime("%B") # Januari, Februari, dst.
            
            # Setup Folder Tujuan: D:\LAP BARU\2026\Mei
            target_folder = os.path.join("D:\\LAP BARU", tahun, nama_bulan)
            if not os.path.exists(target_folder):
                os.makedirs(target_folder)
            
            zip_filename = f"LAPORAN_MONTHEND_SPIBDL1R_{nama_bulan}_{tahun}"
            target_zip_full_path = os.path.join(target_folder, zip_filename)

            self.log(f"📦 Mengarsipkan ke {target_folder}...")
            shutil.make_archive(target_zip_full_path, 'zip', source_dir)
            self.log(f"✅ Berhasil membuat {zip_filename}.zip")

            # Pembersihan Folder Asal
            self.log("🧹 Membersihkan folder Bulanan...")
            for item in os.listdir(source_dir):
                item_path = os.path.join(source_dir, item)
                try:
                    if os.path.isfile(item_path) or os.path.islink(item_path):
                        os.unlink(item_path)
                    elif os.path.isdir(item_path):
                        shutil.rmtree(item_path)
                except Exception as e:
                    self.log(f" Gagal menghapus {item}: {e}")

            self.log("✨ Folder Bulanan kembali kosong.")
        except Exception as e:
            self.log(f"❌ ARCHIVE ERROR: {e}")

    # ==========================================================
    # SETTINGS & UTILS
    # ==========================================================
    def show_settings_frame(self):
        self.clear_container()
        f = ctk.CTkFrame(self.container, width=600, height=650, corner_radius=15, 
                        fg_color="#1e293b", border_width=1, border_color="#334155")
        f.place(relx=0.5, rely=0.5, anchor="center")
        f.pack_propagate(False)

        ctk.CTkLabel(f, text="SYSTEM SETTINGS", font=("Inter", 20, "bold"), text_color="#38bdf8").pack(pady=20)
        grid = ctk.CTkFrame(f, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=30)
        grid.grid_columnconfigure((0, 1), weight=1)

        inputs = {}
        def add_in(label, key, r, c, pwd=False):
            sub = ctk.CTkFrame(grid, fg_color="transparent")
            sub.grid(row=r, column=c, padx=5, pady=4, sticky="ew")
            ctk.CTkLabel(sub, text=label, font=("Inter", 10, "bold"), text_color="#64748b").pack(anchor="w")
            e = ctk.CTkEntry(sub, height=32, corner_radius=5, fg_color="#0f172a", show="*" if pwd else "")
            e.insert(0, self.config.get(key, ""))
            e.pack(fill="x")
            inputs[key] = e

        add_in("KODE CABANG", "KODE_CABANG", 0, 0)
        add_in("BASE URL", "BASE_URL", 0, 1)
        add_in("RST USER", "RST_USER", 1, 0)
        add_in("RST PASS", "RST_PASS", 1, 1, True)
        add_in("ADM USER", "ADM_USER", 2, 0)
        add_in("ADM PASS", "ADM_PASS", 2, 1, True)

        def add_path(label, key, row):
            path_f = ctk.CTkFrame(grid, fg_color="transparent")
            path_f.grid(row=row, column=0, columnspan=2, pady=10, sticky="ew")
            ctk.CTkLabel(path_f, text=label, font=("Inter", 10, "bold"), text_color="#64748b").pack(anchor="w")
            row_f = ctk.CTkFrame(path_f, fg_color="transparent")
            row_f.pack(fill="x")
            pe = ctk.CTkEntry(row_f, height=32, fg_color="#0f172a")
            pe.insert(0, self.config.get(key, ""))
            pe.pack(side="left", fill="x", expand=True, padx=(0, 5))
            inputs[key] = pe
            ctk.CTkButton(row_f, text="📁", width=40, command=lambda: [pe.delete(0, 'end'), pe.insert(0, filedialog.askdirectory())]).pack(side="right")

        add_path("PATH MINGGUAN", "PATH_MINGGUAN", 3)
        add_path("PATH BULANAN", "PATH_BULANAN", 4)

        ctk.CTkButton(f, text="SAVE CONFIG", fg_color="#10b981", height=42, command=lambda: [self.save_config({k: v.get() for k, v in inputs.items()}), self.show_selection_menu()]).pack(pady=(20, 5), padx=35, fill="x")
        ctk.CTkButton(f, text="Cancel", fg_color="transparent", text_color="#94a3b8", command=self.show_selection_menu).pack(pady=(0, 15))

    def log(self, txt):
        self.after(0, lambda: (
            self.log_view.insert("end", f"[{time.strftime('%H:%M:%S')}] > {txt}\n"),
            self.log_view.see("end")
        ))

    def create_styled_entry(self, parent, placeholder):
        e = ctk.CTkEntry(parent, placeholder_text=placeholder, height=40, corner_radius=8, fg_color="#0f172a", border_color="#334155")
        e.pack(pady=5, fill="x")
        return e

    def show_calendar(self, target):
        # 1. Cek & Tutup kalender lama (mencegah duplikasi)
        if hasattr(self, 'calendar_window') and self.calendar_window is not None:
            if self.calendar_window.winfo_exists():
                self.calendar_window.destroy()
        
        # 2. Buat jendela kalender baru
        x, y = target.winfo_rootx(), target.winfo_rooty() + target.winfo_height() + 5
        self.calendar_window = ctk.CTkToplevel(self)
        self.calendar_window.geometry(f"+{x}+{y}")
        self.calendar_window.attributes('-topmost', True)
        
        # 3. Kunci posisi (Tidak bisa digeser)
        self.calendar_window.overrideredirect(True)
        
        cal = Calendar(self.calendar_window, selectmode='day', date_pattern='dd/mm/yyyy')
        cal.pack(padx=10, pady=10)
        
        # 4. Frame untuk tombol agar rapi
        btn_frame = ctk.CTkFrame(self.calendar_window, fg_color="transparent")
        btn_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        # Tombol Confirm
        ctk.CTkButton(
            btn_frame, 
            text="Confirm", 
            width=80,
            fg_color="#10b981",
            command=lambda: [
                target.delete(0, 'end'), 
                target.insert(0, cal.get_date()), 
                self.calendar_window.destroy()
            ]
        ).pack(side="left", padx=5)
        
        # Tombol Cancel (Menutup jendela tanpa mengubah nilai)
        ctk.CTkButton(
            btn_frame, 
            text="Cancel", 
            width=80,
            fg_color="#ef4444",
            command=self.calendar_window.destroy
        ).pack(side="right", padx=5)

    def safe_run(self, target): threading.Thread(target=target, daemon=True).start()
    
    def open_folder(self): 
        # Menggunakan self.save_path yang sudah di-set di start_dashboard
        if self.save_path and os.path.exists(self.save_path): 
            os.startfile(self.save_path)
        else: 
            messagebox.showerror("Error", "Folder tidak ditemukan!")

    def on_closing(self):
        if self.driver: 
            try: self.driver.quit()
            except: pass
        self.destroy()

if __name__ == "__main__":
    app = AutomationApp()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()