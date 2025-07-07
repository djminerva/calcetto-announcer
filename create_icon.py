"""Script per creare le icone dell'applicazione"""
from PIL import Image, ImageDraw
import os


def create_ball_icon():
    """Crea icona pallone da calcio"""
    size = 32
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Cerchio esterno
    draw.ellipse([2, 2, size-2, size-2], fill='white', outline='black', width=2)
    
    # Pattern esagonale semplificato
    center = size // 2
    hex_size = 8
    
    # Esagono centrale
    points = []
    for i in range(6):
        angle = i * 60
        x = center + hex_size * np.cos(np.radians(angle))
        y = center + hex_size * np.sin(np.radians(angle))
        points.append((x, y))
    
    draw.polygon(points, fill='black')
    
    os.makedirs('src/calcetto_announcer/resources', exist_ok=True)
    img.save('src/calcetto_announcer/resources/ball.png')
    
    # Crea anche icona app
    app_icon = Image.new('RGBA', (256, 256), (0, 100, 0, 255))
    draw = ImageDraw.Draw(app_icon)
    
    # Campo verde con linee bianche
    draw.rectangle([20, 20, 236, 236], fill=(0, 150, 0), outline='white', width=4)
    draw.line([128, 20, 128, 236], fill='white', width=3)
    draw.ellipse([108, 108, 148, 148], outline='white', width=3)
    
    # Salva come ICO per Windows
    app_icon.save('src/calcetto_announcer/resources/icon.ico', format='ICO', sizes=[(256, 256)])


if __name__ == "__main__":
    try:
        import numpy as np
        create_ball_icon()
        print("Icone create con successo!")
    except ImportError:
        print("Installa Pillow e numpy per creare le icone: pip install Pillow numpy")