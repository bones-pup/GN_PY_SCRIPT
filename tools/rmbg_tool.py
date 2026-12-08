import os
import argparse
from collections import Counter
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from PIL import Image, ImageTk, ImageDraw


def flood_fill_transparent(img, start_xy, tolerance=30):
    """Menghapus area warna yang terhubung menjadi transparan (Magic Wand)."""
    img = img.convert("RGBA")
    w, h = img.size
    sx, sy = start_xy
    if not (0 <= sx < w and 0 <= sy < h):
        return img

    pixels = img.load()
    target_r, target_g, target_b, target_a = pixels[sx, sy]
    if target_a == 0:
        return img

    visited = bytearray(w * h)
    stack = [(sx, sy)]
    visited[sy * w + sx] = 1
    tol_sq = (tolerance * 1.732) ** 2

    while stack:
        x, y = stack.pop()
        r, g, b, a = pixels[x, y]
        dist_sq = (r - target_r) ** 2 + (g - target_g) ** 2 + (b - target_b) ** 2

        if dist_sq <= tol_sq:
            pixels[x, y] = (r, g, b, 0)
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < w and 0 <= ny < h:
                    idx = ny * w + nx
                    if not visited[idx]:
                        visited[idx] = 1
                        stack.append((nx, ny))

    return img


def auto_remove_solid_bg(img, tolerance=30):
    """Mendeteksi warna mayoritas dari 4 sudut gambar dan menghapusnya dari setiap sudut yang cocok."""
    img = img.convert("RGBA")
    w, h = img.size
    pixels = img.load()

    margin_x = min(2, w - 1)
    margin_y = min(2, h - 1)
    corners = [
        (margin_x, margin_y),
        (w - 1 - margin_x, margin_y),
        (margin_x, h - 1 - margin_y),
        (w - 1 - margin_x, h - 1 - margin_y),
    ]

    corner_colors = []
    for cx, cy in corners:
        r, g, b, a = pixels[cx, cy]
        if a > 0:
            quantized = (round(r / 10) * 10, round(g / 10) * 10, round(b / 10) * 10)
            corner_colors.append(((cx, cy), (r, g, b), quantized))

    if not corner_colors:
        return img

    most_common_q = Counter(item[2] for item in corner_colors).most_common(1)[0][0]
    tol_sq = (tolerance * 1.732) ** 2

    for (cx, cy), (r, g, b), _ in corner_colors:
        dist_sq = (r - most_common_q[0]) ** 2 + (g - most_common_q[1]) ** 2 + (b - most_common_q[2]) ** 2
        if dist_sq <= tol_sq:
            img = flood_fill_transparent(img, (cx, cy), tolerance)

    return img


class TransparentEditorGUI:
    def __init__(self, root, initial_file=None):
        self.root = root
        self.root.title("Hapus Background & Objek (Transparan)")
        self.root.geometry("980x700")

        self.img = None
        self.tk_img = None
        self.file_path = None
        self.history = []

        # Variabel Transformasi (Zoom & Pan)
        self.zoom = 1.0
        self.offset_x = 0.0
        self.offset_y = 0.0
        self.pan_start_x = 0
        self.pan_start_y = 0
        self.space_pressed = False

        # Variabel Tool
        self.mode = tk.StringVar(value="wand")
        self.bg_style = tk.StringVar(value="Kotak-kotak")
        self.brush_size = 20
        self.tolerance = 30

        # Toolbar Baris 1
        toolbar1 = ttk.Frame(root, padding=(8, 6))
        toolbar1.pack(fill="x")

        ttk.Button(toolbar1, text="Buka Gambar", command=self.open_image).pack(side="left", padx=2)
        ttk.Separator(toolbar1, orient="vertical").pack(side="left", fill="y", padx=6)

        ttk.Radiobutton(toolbar1, text="Magic Wand (Klik BG)", variable=self.mode, value="wand").pack(side="left", padx=3)
        ttk.Radiobutton(toolbar1, text="Kuas Penghapus (Objek)", variable=self.mode, value="brush").pack(side="left", padx=3)
        ttk.Separator(toolbar1, orient="vertical").pack(side="left", fill="y", padx=6)

        ttk.Label(toolbar1, text="Latar Preview:").pack(side="left", padx=(2, 4))
        self.cmb_bg = ttk.Combobox(
            toolbar1,
            textvariable=self.bg_style,
            values=["Kotak-kotak", "Hitam", "Putih", "Hijau"],
            state="readonly",
            width=12
        )
        self.cmb_bg.pack(side="left", padx=2)
        self.cmb_bg.bind("<<ComboboxSelected>>", lambda e: self.render_canvas())

        ttk.Button(toolbar1, text="Reset View", command=self.reset_view).pack(side="left", padx=6)
        ttk.Button(toolbar1, text="Undo (Ctrl+Z)", command=self.undo).pack(side="left", padx=2)
        ttk.Button(toolbar1, text="Simpan PNG", command=self.save_image).pack(side="right", padx=2)

        # Toolbar Baris 2 (Slider)
        toolbar2 = ttk.Frame(root, padding=(8, 2, 8, 6))
        toolbar2.pack(fill="x")

        ttk.Label(toolbar2, text="Toleransi Magic Wand:").pack(side="left")
        self.sld_tol = ttk.Scale(toolbar2, from_=5, to=100, value=30, length=120, command=self.update_tol)
        self.sld_tol.pack(side="left", padx=(4, 15))

        ttk.Label(toolbar2, text="Ukuran Kuas:").pack(side="left")
        self.sld_brush = ttk.Scale(toolbar2, from_=2, to=100, value=20, length=120, command=self.update_brush)
        self.sld_brush.pack(side="left", padx=(4, 15))

        self.lbl_zoom = ttk.Label(toolbar2, text="Zoom: 100%")
        self.lbl_zoom.pack(side="right")

        # Canvas Utama
        self.canvas = tk.Canvas(root, bg="#2b2b2b", cursor="crosshair", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # Event Mouse & Keyboard
        self.canvas.bind("<Button-1>", self.on_left_down)
        self.canvas.bind("<B1-Motion>", self.on_left_drag)
        self.canvas.bind("<Button-2>", self.on_pan_start)
        self.canvas.bind("<B2-Motion>", self.on_pan_move)
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)       # Windows/macOS
        self.canvas.bind("<Button-4>", self.on_mousewheel_linux)   # Linux scroll up
        self.canvas.bind("<Button-5>", self.on_mousewheel_linux)   # Linux scroll down
        self.canvas.bind("<Configure>", lambda e: self.render_canvas())

        self.root.bind("<Control-z>", lambda e: self.undo())
        self.root.bind("<KeyPress-space>", self.on_space_down)
        self.root.bind("<KeyRelease-space>", self.on_space_up)

        self.lbl_info = ttk.Label(
            root,
            text="Kontrol: Scroll = Zoom | Tahan Klik Tengah atau Spasi+Geser = Pan/Geser Kanvas | Ctrl+Z = Undo",
            padding=5
        )
        self.lbl_info.pack(fill="x")

        if initial_file and os.path.isfile(initial_file):
            self.root.after(100, lambda: self.load_file(initial_file))

    def update_tol(self, val):
        self.tolerance = int(float(val))

    def update_brush(self, val):
        self.brush_size = int(float(val))

    def on_space_down(self, event):
        self.space_pressed = True
        self.canvas.config(cursor="fleur")

    def on_space_up(self, event):
        self.space_pressed = False
        self.canvas.config(cursor="crosshair")

    def create_bg_layer(self, w, h, cell=12):
        style = self.bg_style.get()
        if style == "Hitam":
            return Image.new("RGBA", (w, h), (15, 15, 15, 255))
        elif style == "Putih":
            return Image.new("RGBA", (w, h), (255, 255, 255, 255))
        elif style == "Hijau":
            return Image.new("RGBA", (w, h), (0, 210, 80, 255))

        # Default: Kotak-kotak transparan
        bg = Image.new("RGBA", (w, h), (255, 255, 255, 255))
        draw = ImageDraw.Draw(bg)
        for y in range(0, h, cell):
            for x in range(0, w, cell):
                if (x // cell + y // cell) % 2 == 1:
                    draw.rectangle([x, y, x + cell, y + cell], fill=(210, 210, 210, 255))
        return bg

    def load_file(self, path):
        self.file_path = path
        self.img = Image.open(path).convert("RGBA")
        self.history = [self.img.copy()]
        self.reset_view()

    def open_image(self):
        path = filedialog.askopenfilename(filetypes=[("Image Files", "*.jpg *.jpeg *.png *.webp")])
        if path:
            self.load_file(path)

    def reset_view(self):
        if not self.img:
            return
        cw = self.canvas.winfo_width() or 960
        ch = self.canvas.winfo_height() or 580
        iw, ih = self.img.size

        self.zoom = min((cw - 40) / iw, (ch - 40) / ih, 1.0)
        self.zoom = max(0.05, self.zoom)
        self.offset_x = (cw - iw * self.zoom) / 2
        self.offset_y = (ch - ih * self.zoom) / 2
        self.render_canvas()

    def render_canvas(self):
        if not self.img:
            return
        cw = self.canvas.winfo_width() or 960
        ch = self.canvas.winfo_height() or 580
        iw, ih = self.img.size

        self.lbl_zoom.config(text=f"Zoom: {int(self.zoom * 100)}%")

        # Hitung area gambar yang terlihat di layar agar tetap ringan saat zoom besar
        x0 = max(0, int(-self.offset_x / self.zoom))
        y0 = max(0, int(-self.offset_y / self.zoom))
        x1 = min(iw, int((cw - self.offset_x) / self.zoom) + 2)
        y1 = min(ih, int((ch - self.offset_y) / self.zoom) + 2)

        self.canvas.delete("all")
        if x1 <= x0 or y1 <= y0:
            return

        cropped = self.img.crop((x0, y0, x1, y1))
        disp_w = max(1, int((x1 - x0) * self.zoom))
        disp_h = max(1, int((y1 - y0) * self.zoom))

        resample_mode = Image.Resampling.NEAREST if self.zoom >= 3.0 else Image.Resampling.BILINEAR
        resized_fg = cropped.resize((disp_w, disp_h), resample_mode)
        bg_layer = self.create_bg_layer(disp_w, disp_h)
        composed = Image.alpha_composite(bg_layer, resized_fg)

        self.tk_img = ImageTk.PhotoImage(composed)
        draw_x = self.offset_x + x0 * self.zoom
        draw_y = self.offset_y + y0 * self.zoom
        self.canvas.create_image(draw_x, draw_y, anchor="nw", image=self.tk_img)

    # --- Kontrol Zoom & Pan ---
    def on_mousewheel(self, event):
        if not self.img:
            return
        factor = 1.15 if event.delta > 0 else 1 / 1.15
        self.apply_zoom(factor, event.x, event.y)

    def on_mousewheel_linux(self, event):
        if not self.img:
            return
        factor = 1.15 if event.num == 4 else 1 / 1.15
        self.apply_zoom(factor, event.x, event.y)

    def apply_zoom(self, factor, cx, cy):
        new_zoom = max(0.05, min(25.0, self.zoom * factor))
        actual_factor = new_zoom / self.zoom
        self.offset_x = cx - (cx - self.offset_x) * actual_factor
        self.offset_y = cy - (cy - self.offset_y) * actual_factor
        self.zoom = new_zoom
        self.render_canvas()

    def on_pan_start(self, event):
        self.pan_start_x = event.x
        self.pan_start_y = event.y

    def on_pan_move(self, event):
        if not self.img:
            return
        self.offset_x += event.x - self.pan_start_x
        self.offset_y += event.y - self.pan_start_y
        self.pan_start_x = event.x
        self.pan_start_y = event.y
        self.render_canvas()

    # --- Kontrol Editing ---
    def canvas_to_img(self, cx, cy):
        ix = int((cx - self.offset_x) / self.zoom)
        iy = int((cy - self.offset_y) / self.zoom)
        return ix, iy

    def save_history(self):
        if self.img:
            self.history.append(self.img.copy())
            if len(self.history) > 25:
                self.history.pop(0)

    def on_left_down(self, event):
        if not self.img:
            return
        if self.space_pressed:
            self.on_pan_start(event)
            return

        ix, iy = self.canvas_to_img(event.x, event.y)
        if not (0 <= ix < self.img.width and 0 <= iy < self.img.height):
            return

        if self.mode.get() == "wand":
            self.save_history()
            self.img = flood_fill_transparent(self.img, (ix, iy), self.tolerance)
            self.render_canvas()
        else:
            self.save_history()
            self.erase_brush(ix, iy)

    def on_left_drag(self, event):
        if not self.img:
            return
        if self.space_pressed:
            self.on_pan_move(event)
            return
        if self.mode.get() == "brush":
            ix, iy = self.canvas_to_img(event.x, event.y)
            self.erase_brush(ix, iy)

    def erase_brush(self, ix, iy):
        r = max(1, int((self.brush_size / 2) / self.zoom))
        alpha = self.img.getchannel("A")
        draw = ImageDraw.Draw(alpha)
        draw.ellipse([ix - r, iy - r, ix + r, iy + r], fill=0)
        self.img.putalpha(alpha)
        self.render_canvas()

    def undo(self):
        if len(self.history) > 1:
            self.history.pop()
            self.img = self.history[-1].copy()
            self.render_canvas()

    def save_image(self):
        if not self.img:
            return
        default_name = "hasil_transparan.png"
        if self.file_path:
            base = os.path.splitext(os.path.basename(self.file_path))[0]
            default_name = f"{base}_transparan.png"

        save_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            initialfile=default_name,
            filetypes=[("PNG Transparan", "*.png")]
        )
        if save_path:
            self.img.save(save_path, "PNG")
            messagebox.showinfo("Sukses", f"Gambar transparan disimpan di:\n{save_path}")


def main():
    parser = argparse.ArgumentParser(description="Hapus background & objek menjadi PNG transparan (tanpa AI).")
    parser.add_argument("files", nargs="*", help="Nama file gambar")
    parser.add_argument("--auto-bg", action="store_true", help="Otomatis hapus warna background dari 4 sudut gambar (mode CLI)")
    parser.add_argument("-t", "--tolerance", type=int, default=30, help="Toleransi kemiripan warna untuk --auto-bg (default: 30)")
    parser.add_argument("-o", "--output", type=str, default="output_nobg", help="Folder output untuk mode --auto-bg")
    args = parser.parse_args()

    if args.auto_bg:
        current_dir = os.getcwd()
        output_dir = os.path.join(current_dir, args.output)
        valid_ext = ('.jpg', '.jpeg', '.png', '.webp')
        target_files = args.files if args.files else [f for f in os.listdir(current_dir) if f.lower().endswith(valid_ext)]

        if not target_files:
            print("Tidak ada gambar ditemukan.")
            return

        os.makedirs(output_dir, exist_ok=True)
        for file_item in target_files:
            input_path = file_item if os.path.isabs(file_item) else os.path.join(current_dir, file_item)
            if not os.path.isfile(input_path):
                print(f"Lewati (file tidak ditemukan): {file_item}")
                continue
            filename = os.path.basename(input_path)
            base_name = os.path.splitext(filename)[0]
            out_path = os.path.join(output_dir, f"{base_name}_nobg.png")

            with Image.open(input_path) as img:
                res = auto_remove_solid_bg(img, args.tolerance)
                res.save(out_path, "PNG")
                print(f"Sukses: {filename} -> {base_name}_nobg.png")
        return

    initial = args.files[0] if args.files else None
    root = tk.Tk()
    app = TransparentEditorGUI(root, initial_file=initial)
    root.mainloop()


if __name__ == "__main__":
    main()
