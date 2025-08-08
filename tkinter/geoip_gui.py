import tkinter as tk
from tkinter import ttk, messagebox
import requests
import threading
import time

class GeoIPApp:
    def __init__(self, root):
        self.root = root
        self.root.title("GeoIP Lookup")
        self.root.geometry("600x500")
        self.last_ip = None

        # IP input
        self.ip_label = ttk.Label(root, text="Enter IP address:")
        self.ip_label.pack(pady=(10, 0))

        self.ip_entry = ttk.Entry(root, width=40)
        self.ip_entry.pack(pady=5)

        self.search_button = ttk.Button(root, text="Prikaži GeoIP", command=self.fetch_geoip)
        self.search_button.pack(pady=10)

        # Final
        self.result_text = tk.Text(root, wrap="word", height=25)
        self.result_text.pack(expand=True, fill="both", padx=10, pady=10)

        # Start background thread
        self.start_background_thread()

    def fetch_geoip(self):
        ip = self.ip_entry.get().strip()
        if not ip:
            messagebox.showwarning("Upozorenje", "Unesite IP adresu.")
            return

        try:
            response = requests.get(f"http://www.geoplugin.net/json.gp?ip={ip}")
            response.raise_for_status()
            data = response.json()

            self.last_ip = ip  # Save for background auto-fetch

            # SHowing GUI
            self.result_text.delete(1.0, tk.END)
            for key, value in data.items():
                self.result_text.insert(tk.END, f"{key}: {value}\n")

        except Exception as e:
            messagebox.showerror("Greška", f"Neuspešno dohvatanje podataka: {e}")

    def background_fetch_loop(self):
        while True:
            if self.last_ip:
                try:
                    response = requests.get(f"http://www.geoplugin.net/json.gp?ip={self.last_ip}")
                    if response.ok:
                        data = response.json()
                        print(f"\n[Automatsko osvežavanje za {self.last_ip}]")
                        for k, v in data.items():
                            print(f"{k}: {v}")
                        print("-" * 40)
                except Exception as e:
                    print("Greška u pozadinskoj proveri:", e)
            time.sleep(60)

    def start_background_thread(self):
        thread = threading.Thread(target=self.background_fetch_loop, daemon=True)
        thread.start()

if __name__ == "__main__":
    root = tk.Tk()
    app = GeoIPApp(root)
    root.mainloop()
