import os
import argparse
from PIL import Image

def main():
    parser = argparse.ArgumentParser(description="Resize & convert gambar di folder saat ini.")
    parser.add_argument("-w", "--width", type=int, default=None, help="Lebar maksimal (opsional)")
    parser.add_argument("-H", "--height", type=int, default=None, help="Tinggi maksimal (opsional)")
    parser.add_argument("-f", "--format", type=str, default=None, choices=["jpg", "jpeg", "png", "webp"], help="Format output (jpg, png, webp)")
    parser.add_argument("-q", "--quality", type=int, default=85, help="Kualitas gambar 1-100 (default: 85)")
    parser.add_argument("-o", "--output", type=str, default="output_img", help="Nama folder output (default: output_img)")
    args = parser.parse_args()

    # Jika user tidak mengisi width & height, tapi tidak juga mengisi format -> pakai default resize 800x800
    if not args.width and not args.height and not args.format:
        args.width, args.height = 800, 800

    current_dir = os.getcwd()
    output_dir = os.path.join(current_dir, args.output)
    os.makedirs(output_dir, exist_ok=True)

    valid_extensions = ('.jpg', '.jpeg', '.png', '.webp')
    count = 0

    for filename in os.listdir(current_dir):
        if filename.lower().endswith(valid_extensions):
            input_path = os.path.join(current_dir, filename)
            base_name, orig_ext = os.path.splitext(filename)

            # Tentukan format & nama file baru
            target_ext = f".{args.format.lower()}" if args.format else orig_ext.lower()
            output_filename = f"{base_name}{target_ext}"
            output_path = os.path.join(output_dir, output_filename)

            with Image.open(input_path) as img:
                # 1. Proses Resize (hanya jika -w atau -H diisi)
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

    if count == 0:
        print("Tidak ada gambar yang ditemukan di folder ini.")
    else:
        print(f"\nSelesai! {count} gambar disimpan di folder '{args.output}/'")

if __name__ == "__main__":
    main()
