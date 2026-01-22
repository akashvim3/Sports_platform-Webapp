from PIL import Image, ImageDraw, ImageFont
import os

# Create images directory if it doesn't exist
os.makedirs('static/images', exist_ok=True)

# Create logo.png (blue circle with white 'S')
logo = Image.new('RGB', (100, 100), color='white')
draw = ImageDraw.Draw(logo)
# Draw blue circle
draw.ellipse([10, 10, 90, 90], fill='#3B82F6')
# Draw white 'S'
try:
    font = ImageFont.truetype('arial.ttf', 60)
except:
    font = ImageFont.load_default()
draw.text((35, 20), 'S', fill='white', font=font)
logo.save('static/images/logo.png')

# Create hero-bg.jpg (gradient sports field)
hero = Image.new('RGB', (800, 400), color='#10B981')
draw = ImageDraw.Draw(hero)
# Draw green field pattern
for i in range(0, 800, 40):
    draw.line([(i, 0), (i, 400)], fill='#059669', width=2)
for i in range(0, 400, 40):
    draw.line([(0, i), (800, i)], fill='#059669', width=2)
# Add some sports balls
draw.ellipse([100, 100, 150, 150], fill='#EF4444')  # Red ball
draw.ellipse([600, 250, 650, 300], fill='#F59E0B')  # Orange ball
hero.save('static/images/hero-bg.jpg')

# Create football.jpg (simple football image)
football = Image.new('RGB', (600, 400), color='#6B7280')
draw = ImageDraw.Draw(football)
# Draw football pattern
draw.ellipse([150, 100, 450, 300], fill='#1F2937')
# Draw pentagon patterns
pentagon_points = [(250, 150), (300, 140), (330, 180), (300, 220), (250, 210)]
draw.polygon(pentagon_points, fill='#FFFFFF')
draw.polygon([(350, 160), (400, 150), (430, 190), (400, 230), (350, 220)], fill='#FFFFFF')
football.save('static/images/football.jpg')

print("Placeholder images created successfully!")
print("- logo.png (100x100)")
print("- hero-bg.jpg (800x400)") 
print("- football.jpg (600x400)")