"""Create edited test images in the `images` folder:
  - blur.jpg : a monument photo heavily blurred (unidentifiable)
  - dark.jpg : a monument photo darkened almost to black
Uses Pillow.
"""
import os
from PIL import Image, ImageFilter, ImageEnhance

IMGDIR = r"c:\deep\ws\bits_pilani\conversational_genai\heritage-tour-guide\images"


def main() -> None:
    # --- Heavy blur of a monument photo (Taj Mahal) ---
    src_blur = os.path.join(IMGDIR, "taj1.jpg")
    im = Image.open(src_blur).convert("RGB")
    blurred = im.filter(ImageFilter.GaussianBlur(radius=30))   # heavy blur
    blurred = blurred.filter(ImageFilter.GaussianBlur(radius=30))  # 2nd pass = very smooth
    out_blur = os.path.join(IMGDIR, "blur.jpg")
    blurred.save(out_blur, "JPEG", quality=90)

    # --- Darken a monument photo almost to black (Red Fort) ---
    src_dark = os.path.join(IMGDIR, "red1.jpg")
    im2 = Image.open(src_dark).convert("RGB")
    darkened = ImageEnhance.Brightness(im2).enhance(0.07)     # ~7% brightness
    out_dark = os.path.join(IMGDIR, "dark.jpg")
    darkened.save(out_dark, "JPEG", quality=90)

    for p in (out_blur, out_dark):
        im_chk = Image.open(p)
        print(f"{os.path.basename(p)}: {os.path.getsize(p)} bytes, {im_chk.size[0]}x{im_chk.size[1]}")


if __name__ == "__main__":
    main()
