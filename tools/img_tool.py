import os
import argparse
from PIL import Image

def main():
    parser = argparse.ArgumentParser(description="Resize & convert gambar di folder saat ini.")
    parser.add_argument("files", nargs="*", help="Nama file spesifik (kosongkan untuk memproses semua gambar di folder)")
    parser.add_argument("-w", "--width", type=int, default=None, help="Lebar maksimal (opsional)")
    parser.add_argument("-H", "--height", type=int, default=None, help="Tinggi maksimal (opsional)")
    parser.add_argument("-f", "--format", type=str, default=None, choices=["jpg", "jpeg", "png", "webp"], help="Format output (jpg, png, webp)")
    parser.add_argument("-q", "--quality", type=int, default=85, help="Kualitas gambar 1-100 (default: 85)")
    parser.add_argument("-o", "--output", type=str, default="output_img", help="Nama folder output (default: output_img)")
    args = parser.parse_args()

    # Jika width, height, dan format kosong -> pakai default resize 800x800
    if not args.width and not args.height and not args.format:
        args.width, args.height = 800, 800

    current_dir = os.getcwd()
    output_dir = os.path.join(current_dir, args.output)
    valid_extensions = ('.jpg', '.jpeg', '.png', '.webp')

    # Tentukan daftar file yang akan diproses
    if args.files:
        target_files = args.files
    else:
        target_files = [f for f in os.listdir(current_dir) if f.lower().endswith(valid_extensions)]

    if not target_files:
        print("Tidak ada gambar yang ditemukan.")
        return

    os.makedirs(output_dir, exist_ok=True)
    count = 0

    for file_item in target_files:
        input_path = file_item if os.path.isabs(file_item) else os.path.join(current_dir, file_item)

        if not os.path.isfile(input_path):
            print(f"Lewati (file tidak ditemukan): {file_item}")
            continue

        filename = os.path.basename(input_path)
        base_name, orig_ext = os.path.splitext(filename)

        if orig_ext.lower() not in valid_extensions:
            print(f"Lewati (format tidak didukung): {filename}")
            continue

        # Tentukan format & nama file baru
        target_ext = f".{args.format.lower()}" if args.format else orig_ext.lower()
        output_filename = f"{base_name}{target_ext}"
        output_path = os.path.join(output_dir, output_filename)

        with Image.open(input_path) as img:
            # 1. Proses Resize
            if args.width or args.height:
                max_w = args.width if args.width else 99999
                max_h = args.height if args.height else 99999
                img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)

            # 2. Penanganan khusus jika convert PNG transparan ke JPG
            if target_ext in ('.jpg', '.jpeg') and img.mode in ('RGBA', 'P'):
                background = Image.new("RGB", img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            elif target_ext in ('.jpg', '.jpeg') and img.mode != 'RGB':
                img = img.convert('RGB')

            # 3. Simpan hasil
            img.save(output_path, quality=args.quality, optimize=True)
            print(f"Sukses: {filename} -> {output_filename} {img.size}")
            count += 1

    if count > 0:
        print(f"\nSelesai! {count} gambar disimpan di folder '{args.output}/'")

if __name__ == "__main__":
    main()
