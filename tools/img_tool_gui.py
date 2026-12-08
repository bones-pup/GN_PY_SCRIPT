import os
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from PIL import Image

class ImageToolGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Batch Image Resizer & Converter")
        self.root.geometry("430x380")
        self.root.resizable(False, False)

        self.selected_files = []

        # Frame Utama
        frame = ttk.Frame(root, padding=20)
        frame.pack(fill="both", expand=True)

        # 1. Pilih File
        ttk.Label(frame, text="1. Pilih Gambar:", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        btn_select = ttk.Button(frame, text="Pilih File Gambar...", command=self.select_files)
        btn_select.pack(fill="x", pady=(5, 2))
        self.lbl_files = ttk.Label(frame, text="Belum ada file dipilih", foreground="gray")
        self.lbl_files.pack(anchor="w", pady=(0, 12))

        # 2. Ukuran Maksimal
        ttk.Label(frame, text="2. Ukuran Maksimal (Kosongkan jika tidak resize):", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        size_frame = ttk.Frame(frame)
        size_frame.pack(fill="x", pady=(5, 12))

        ttk.Label(size_frame, text="Lebar (W):").pack(side="left")
        self.ent_width = ttk.Entry(size_frame, width=8)
        self.ent_width.insert(0, "800")
        self.ent_width.pack(side="left", padx=(5, 15))

        ttk.Label(size_frame, text="Tinggi (H):").pack(side="left")
        self.ent_height = ttk.Entry(size_frame, width=8)
        self.ent_height.insert(0, "800")
        self.ent_height.pack(side="left", padx=5)

        # 3. Format & Kualitas
        ttk.Label(frame, text="3. Format & Kualitas:", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        opt_frame = ttk.Frame(frame)
        opt_frame.pack(fill="x", pady=(5, 15))

        ttk.Label(opt_frame, text="Format:").pack(side="left")
        self.cmb_format = ttk.Combobox(opt_frame, values=["Asli (Tetap)", "jpg", "png", "webp"], state="readonly", width=12)
        self.cmb_format.current(0)
        self.cmb_format.pack(side="left", padx=(5, 15))

        ttk.Label(opt_frame, text="Kualitas:").pack(side="left")
        self.ent_quality = ttk.Entry(opt_frame, width=6)
        self.ent_quality.insert(0, "85")
        self.ent_quality.pack(side="left", padx=5)

        # 4. Tombol Proses
        self.btn_run = ttk.Button(frame, text="Proses Gambar Sekarang", command=self.process_images)
        self.btn_run.pack(fill="x", ipady=6, pady=(10, 5))

        self.lbl_status = ttk.Label(frame, text="", foreground="green")
        self.lbl_status.pack(pady=5)

    def select_files(self):
        files = filedialog.askopenfilenames(
            title="Pilih Gambar",
            filetypes=[("Image Files", "*.jpg *.jpeg *.png *.webp")]
        )
        if files:
            self.selected_files = list(files)
            self.lbl_files.config(text=f"{len(self.selected_files)} file dipilih", foreground="black")

    def process_images(self):
        if not self.selected_files:
            messagebox.showwarning("Peringatan", "Silakan pilih minimal 1 gambar terlebih dahulu!")
            return

        w_str = self.ent_width.get().strip()
        h_str = self.ent_height.get().strip()
        q_str = self.ent_quality.get().strip()

        width = int(w_str) if w_str.isdigit() else None
        height = int(h_str) if h_str.isdigit() else None
        quality = int(q_str) if q_str.isdigit() else 85
        fmt_choice = self.cmb_format.get()

        # Simpan ke folder 'output_img' di lokasi file pertama berada
        base_dir = os.path.dirname(self.selected_files[0])
        output_dir = os.path.join(base_dir, "output_img")
        os.makedirs(output_dir, exist_ok=True)

        count = 0
        for input_path in self.selected_files:
            filename = os.path.basename(input_path)
            base_name, orig_ext = os.path.splitext(filename)
            target_ext = f".{fmt_choice}" if fmt_choice != "Asli (Tetap)" else orig_ext.lower()
            output_path = os.path.join(output_dir, f"{base_name}{target_ext}")

            with Image.open(input_path) as img:
                if width or height:
                    img.thumbnail((width or 99999, height or 99999), Image.Resampling.LANCZOS)

                if target_ext in ('.jpg', '.jpeg') and img.mode in ('RGBA', 'P'):
                    bg = Image.new("RGB", img.size, (255, 255, 255))
                    bg.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                    img = bg
                elif target_ext in ('.jpg', '.jpeg') and img.mode != 'RGB':
                    img = img.convert('RGB')

                img.save(output_path, quality=quality, optimize=True)
                count += 1

        self.lbl_status.config(text=f"Selesai! {count} gambar disimpan di 'output_img/'")
        messagebox.showinfo("Berhasil", f"{count} gambar berhasil diproses!\nLokasi: {output_dir}")

def main():
    root = tk.Tk()
    app = ImageToolGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
