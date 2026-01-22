import os
from pathlib import Path

# Check if image files exist
images_dir = Path('static/images')
image_files = ['logo.png', 'hero-bg.jpg', 'football.jpg']

print("Checking for image files:")
for image in image_files:
    file_path = images_dir / image
    if file_path.exists():
        size = file_path.stat().st_size
        print(f"✓ {image} - {size} bytes")
    else:
        print(f"✗ {image} - NOT FOUND")

print(f"\nImages directory contents:")
for item in images_dir.iterdir():
    if item.is_file():
        print(f"  {item.name} ({item.stat().st_size} bytes)")