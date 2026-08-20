import time
import subprocess
import os
import signal 
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Tentukan command yang akan dijalankan (skrip utama Anda)
PYTHON_COMMAND = ['python', 'main.py'] 
# Jika Anda menjalankan di Windows, 'python' sudah cukup.

class ProcessManager:
    """Mengelola proses main.py, termasuk memulai dan me-restart."""
    def __init__(self):
        self.current_process = None

    def start_script(self):
        """Memulai main.py."""
        print(">>> Memulai atau Memuat Ulang main.py...")
        try:
            # Menggunakan creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
            # Sangat PENTING di Windows agar SIGINT dapat dikirim ke proses group
            self.current_process = subprocess.Popen(PYTHON_COMMAND, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
            print(f">>> main.py berjalan dengan PID: {self.current_process.pid}")
        except FileNotFoundError:
            print(f"ERROR: Interpreter Python tidak ditemukan. Pastikan 'python' ada di PATH Anda.")
        except Exception as e:
            print(f"ERROR saat menjalankan main.py: {e}")


    def stop_script(self):
        """Menghentikan proses main.py yang sedang berjalan."""
        if self.current_process:
            print(">>> Menghentikan proses lama...")
            try:
                # Mengirim SIGINT (Ctrl+C). Handler ini harus didefinisikan di main.py 
                # untuk menutup driver Selenium secara eksplisit (driver.quit())!
                os.kill(self.current_process.pid, signal.SIGINT)
                self.current_process.wait(timeout=5) 
            except subprocess.TimeoutExpired:
                print("Peringatan: Proses tidak berhenti dalam 5 detik, paksa terminasi...")
                self.current_process.terminate()
                self.current_process.wait()
            except ProcessLookupError:
                pass # Proses sudah berakhir sendiri
            except Exception as e:
                print(f"Peringatan saat menghentikan proses: {e}")

            self.current_process = None
            print(">>> Proses dihentikan.")

    def restart_script(self):
        """Menghentikan dan memulai ulang skrip."""
        self.stop_script()
        self.start_script()

class CodeChangeHandler(FileSystemEventHandler):
    """
    Handler yang akan dipanggil saat ada event perubahan file
    """
    def __init__(self, manager):
        self.manager = manager
        # Tambahkan cooldown untuk mencegah restart berulang-ulang
        self.last_restart_time = time.time()

    def on_modified(self, event):
        # Hanya fokus pada file yang diakhiri dengan '.py'
        if not event.is_directory and event.src_path.endswith('.py'):
            current_time = time.time()
            # Cooldown 1 detik untuk mencegah multiple event (Save, Write, dll.)
            if current_time - self.last_restart_time > 1: 
                print(f"\n[Terdeteksi Perubahan]: {os.path.basename(event.src_path)}")
                self.manager.restart_script()
                self.last_restart_time = current_time

if __name__ == "__main__":
    manager = ProcessManager()
    path = "."
    
    manager.start_script()

    event_handler = CodeChangeHandler(manager)
    observer = Observer()
    # Hanya memonitor di direktori root (tidak rekursif)
    observer.schedule(event_handler, path, recursive=False) 
    observer.start()
    
    print("\n--- Hot-Reload Aktif ---")
    print("Monitor direktori '.' untuk perubahan file .py. Tekan Ctrl+C untuk keluar.")
    print("------------------------")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[PENGHENTIAN PROGRAMMMM]")
    finally:
        manager.stop_script() 
        observer.stop() 
        observer.join()
        print("Selesai.")