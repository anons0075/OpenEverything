"""
Создаёт иконку .ico для приложения OpenEverything.
"""

from PIL import Image
import os

def create_icon(output_path: str, size: int = 256):
    """Создать иконку с градиентом и буквой O."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    pixels = img.load()

    cx, cy = size // 2, size // 2
    r = size // 2 - 4

    for y in range(size):
        for x in range(size):
            dx = x - cx
            dy = y - cy
            dist = (dx*dx + dy*dy) ** 0.5

            if dist <= r:
                # Градиент от синего к тёмно-синему
                t = dist / r
                red = int(14 * (1 - t) + 5 * t)
                green = int(99 * (1 - t) + 30 * t)
                blue = int(156 * (1 - t) + 80 * t)
                alpha = 255
                pixels[x, y] = (red, green, blue, alpha)
            elif dist <= r + 8:
                # Обводка
                t = (dist - r) / 8
                alpha = int(255 * (1 - t))
                pixels[x, y] = (0, 150, 255, alpha)

    # Буква "O" в центре
    letter_size = int(size * 0.5)
    letter_offset = (size - letter_size) // 2
    for y in range(size):
        for x in range(size):
            if letter_offset <= x < letter_offset + letter_size and \
               letter_offset <= y < letter_offset + letter_size:
                dx = x - (letter_offset + letter_size // 2)
                dy = y - (letter_offset + letter_size // 2)
                inner_r = letter_size // 3
                outer_r = letter_size // 2
                dist = (dx*dx + dy*dy) ** 0.5
                if outer_r >= dist >= inner_r:
                    pixels[x, y] = (255, 255, 255, 255)

    img.save(output_path)
    print(f"Иконка создана: {output_path}")


if __name__ == "__main__":
    icon_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
    os.makedirs(icon_dir, exist_ok=True)
    create_icon(os.path.join(icon_dir, "icon.ico"))
    create_icon(os.path.join(icon_dir, "icon.png"), 256)
