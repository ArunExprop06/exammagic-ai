"""
ExamMagic AI - Physics Diagrams & Animations
Maxwell draws diagrams, circuits, ray diagrams, animated GIFs.
"""
import os
import math
import datetime
from PIL import Image, ImageDraw, ImageFont

DIAGRAMS_DIR = os.path.join(os.path.dirname(__file__), 'static', 'diagrams')
os.makedirs(DIAGRAMS_DIR, exist_ok=True)


def _font(size=16, bold=False):
    p = 'C:/Windows/Fonts/segoeuib.ttf' if bold else 'C:/Windows/Fonts/segoeui.ttf'
    try:
        return ImageFont.truetype(p, size)
    except:
        return ImageFont.load_default()


def _arrow(draw, x1, y1, x2, y2, color=(30, 30, 30), width=2):
    """Draw line with arrowhead."""
    draw.line([(x1, y1), (x2, y2)], fill=color, width=width)
    angle = math.atan2(y2 - y1, x2 - x1)
    arrow_len = 10
    ax1 = x2 - arrow_len * math.cos(angle - 0.4)
    ay1 = y2 - arrow_len * math.sin(angle - 0.4)
    ax2 = x2 - arrow_len * math.cos(angle + 0.4)
    ay2 = y2 - arrow_len * math.sin(angle + 0.4)
    draw.polygon([(x2, y2), (ax1, ay1), (ax2, ay2)], fill=color)


# ============================================================
# CONCAVE MIRROR RAY DIAGRAM
# ============================================================
def draw_concave_mirror(object_pos='beyond_c'):
    """Draw concave mirror ray diagram with object at various positions."""
    w, h = 800, 500
    img = Image.new('RGB', (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    # Mirror (curved line on right)
    mx = 600
    draw.arc([mx - 80, 100, mx + 80, 400], start=120, end=240, fill=(50, 50, 50), width=3)

    # Principal axis
    draw.line([(50, 250), (750, 250)], fill=(100, 100, 100), width=1)

    # Points on axis
    pole = (mx, 250)
    focus = (mx - 120, 250)
    center = (mx - 240, 250)

    # Labels
    draw.text((mx - 5, 258), 'P', fill=(50, 50, 50), font=_font(14, True))
    draw.text((focus[0] - 5, 258), 'F', fill=(200, 50, 50), font=_font(14, True))
    draw.text((center[0] - 5, 258), 'C', fill=(50, 50, 200), font=_font(14, True))

    # Dots
    for p in [pole, focus, center]:
        draw.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=(50, 50, 50))

    # Object (arrow)
    if object_pos == 'beyond_c':
        obj_x = center[0] - 80
        obj_top = 150
        img_x = focus[0] + 40
        img_top = 300
        title = 'Object beyond C → Image between F and C (real, inverted, diminished)'
    elif object_pos == 'at_c':
        obj_x = center[0]
        obj_top = 150
        img_x = center[0]
        img_top = 350
        title = 'Object at C → Image at C (real, inverted, same size)'
    elif object_pos == 'between_f_c':
        obj_x = focus[0] + 50
        obj_top = 170
        img_x = center[0] - 100
        img_top = 330
        title = 'Object between F and C → Image beyond C (real, inverted, enlarged)'
    else:
        obj_x = focus[0] + 80
        obj_top = 180
        img_x = 0
        img_top = 0
        title = 'Object between P and F → Image behind mirror (virtual, erect, enlarged)'

    # Draw object (blue arrow pointing up)
    draw.line([(obj_x, 250), (obj_x, obj_top)], fill=(37, 99, 235), width=3)
    _arrow(draw, obj_x, 250, obj_x, obj_top, color=(37, 99, 235), width=3)
    draw.text((obj_x - 15, obj_top - 20), 'Object', fill=(37, 99, 235), font=_font(12))

    # Draw rays (red)
    ray_color = (220, 50, 50)

    # Ray 1: Parallel to axis → reflects through F
    _arrow(draw, obj_x, obj_top, mx, obj_top, color=ray_color, width=2)
    _arrow(draw, mx, obj_top, focus[0], 250 + (250 - obj_top) * 0.8, color=ray_color, width=2)

    # Ray 2: Through C → reflects back on itself
    _arrow(draw, obj_x, obj_top, mx, 250 + (250 - obj_top) * ((mx - obj_x) / (center[0] - obj_x + 1)), color=(50, 180, 50), width=2)

    # Draw image (green dashed arrow pointing down) if real
    if img_x > 0 and object_pos != 'between_p_f':
        draw.line([(img_x, 250), (img_x, img_top)], fill=(16, 185, 129), width=3)
        _arrow(draw, img_x, 250, img_x, img_top, color=(16, 185, 129), width=3)
        draw.text((img_x - 15, img_top + 5), 'Image', fill=(16, 185, 129), font=_font(12))

    # Title
    draw.text((20, 15), 'Concave Mirror - Ray Diagram', fill=(30, 30, 30), font=_font(18, True))
    draw.text((20, 40), title, fill=(100, 100, 100), font=_font(13))

    # Legend
    draw.rectangle([20, h - 50, 200, h - 10], outline=(200, 200, 200))
    draw.text((30, h - 45), 'Blue=Object  Red=Ray  Green=Image', fill=(100, 100, 100), font=_font(11))

    ts = datetime.datetime.now().strftime('%H%M%S')
    fname = f'concave_mirror_{object_pos}_{ts}.png'
    img.save(os.path.join(DIAGRAMS_DIR, fname))
    return fname


# ============================================================
# CONVEX LENS RAY DIAGRAM
# ============================================================
def draw_convex_lens():
    w, h = 800, 500
    img = Image.new('RGB', (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    # Lens (vertical line with curves)
    lx = 400
    draw.arc([lx - 30, 80, lx + 50, 420], start=90, end=270, fill=(50, 50, 50), width=2)
    draw.arc([lx - 50, 80, lx + 30, 420], start=270, end=90, fill=(50, 50, 50), width=2)

    # Principal axis
    draw.line([(30, 250), (770, 250)], fill=(150, 150, 150), width=1)

    # Focal points
    f1 = (lx - 150, 250)
    f2 = (lx + 150, 250)
    c2f1 = (lx - 300, 250)
    c2f2 = (lx + 300, 250)

    for p, label in [(f1, 'F1'), (f2, 'F2'), (c2f1, '2F1'), (c2f2, '2F2'), ((lx, 250), 'O')]:
        draw.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=(50, 50, 50))
        draw.text((p[0] - 10, 258), label, fill=(50, 50, 50), font=_font(12))

    # Object at 2F1
    obj_x = c2f1[0]
    obj_top = 150
    draw.line([(obj_x, 250), (obj_x, obj_top)], fill=(37, 99, 235), width=3)
    _arrow(draw, obj_x, 250, obj_x, obj_top, color=(37, 99, 235))
    draw.text((obj_x - 15, obj_top - 18), 'Object', fill=(37, 99, 235), font=_font(12))

    # Ray 1: Parallel → through F2
    _arrow(draw, obj_x, obj_top, lx, obj_top, color=(220, 50, 50), width=2)
    _arrow(draw, lx, obj_top, c2f2[0], 350, color=(220, 50, 50), width=2)

    # Ray 2: Through O (straight)
    _arrow(draw, obj_x, obj_top, c2f2[0], 350, color=(50, 180, 50), width=2)

    # Image at 2F2
    img_x = c2f2[0]
    draw.line([(img_x, 250), (img_x, 350)], fill=(16, 185, 129), width=3)
    _arrow(draw, img_x, 250, img_x, 350, color=(16, 185, 129))
    draw.text((img_x - 15, 355), 'Image', fill=(16, 185, 129), font=_font(12))

    draw.text((20, 15), 'Convex Lens - Ray Diagram', fill=(30, 30, 30), font=_font(18, True))
    draw.text((20, 40), 'Object at 2F → Image at 2F (real, inverted, same size)', fill=(100, 100, 100), font=_font(13))

    ts = datetime.datetime.now().strftime('%H%M%S')
    fname = f'convex_lens_{ts}.png'
    img.save(os.path.join(DIAGRAMS_DIR, fname))
    return fname


# ============================================================
# OHM'S LAW CIRCUIT DIAGRAM
# ============================================================
def draw_circuit_ohms_law():
    w, h = 700, 450
    img = Image.new('RGB', (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    # Circuit rectangle
    x1, y1 = 150, 100
    x2, y2 = 550, 350

    # Top wire
    draw.line([(x1, y1), (x2, y1)], fill=(50, 50, 50), width=2)
    # Right wire
    draw.line([(x2, y1), (x2, y2)], fill=(50, 50, 50), width=2)
    # Bottom wire
    draw.line([(x1, y2), (x2, y2)], fill=(50, 50, 50), width=2)
    # Left wire (with gap for battery)
    draw.line([(x1, y1), (x1, 180)], fill=(50, 50, 50), width=2)
    draw.line([(x1, 270), (x1, y2)], fill=(50, 50, 50), width=2)

    # Battery (left side)
    bx = x1
    draw.line([(bx - 15, 200), (bx + 15, 200)], fill=(50, 50, 50), width=3)
    draw.line([(bx - 8, 210), (bx + 8, 210)], fill=(50, 50, 50), width=1)
    draw.line([(bx - 15, 230), (bx + 15, 230)], fill=(50, 50, 50), width=3)
    draw.line([(bx - 8, 240), (bx + 8, 240)], fill=(50, 50, 50), width=1)
    draw.text((bx - 35, 215), 'V', fill=(220, 50, 50), font=_font(16, True))
    draw.text((bx + 20, 200), '+', fill=(220, 50, 50), font=_font(14))
    draw.text((bx + 20, 230), '-', fill=(37, 99, 235), font=_font(14))

    # Resistor (top)
    rx = 350
    ry = y1
    for i in range(6):
        x_start = rx - 50 + i * 16
        if i % 2 == 0:
            draw.line([(x_start, ry), (x_start + 8, ry - 15)], fill=(50, 50, 50), width=2)
        else:
            draw.line([(x_start, ry - 15), (x_start + 8, ry)], fill=(50, 50, 50), width=2)
    draw.text((rx - 10, ry - 40), 'R', fill=(16, 185, 129), font=_font(18, True))

    # Ammeter (bottom)
    ax = 350
    ay = y2
    draw.ellipse([ax - 20, ay - 20, ax + 20, ay + 20], outline=(50, 50, 50), width=2)
    draw.text((ax - 6, ay - 10), 'A', fill=(245, 158, 11), font=_font(16, True))

    # Current direction arrows
    _arrow(draw, x2 - 50, y1 + 5, x2 - 100, y1 + 5, color=(220, 50, 50))
    draw.text((x2 - 90, y1 + 10), 'I', fill=(220, 50, 50), font=_font(14, True))

    # Formula
    draw.text((20, 15), "Ohm's Law Circuit", fill=(30, 30, 30), font=_font(18, True))
    draw.text((20, 40), 'V = IR  |  I = V/R  |  R = V/I', fill=(37, 99, 235), font=_font(15, True))
    draw.text((20, h - 35), 'V=Voltage(Volt)  I=Current(Ampere)  R=Resistance(Ohm)', fill=(100, 100, 100), font=_font(12))

    ts = datetime.datetime.now().strftime('%H%M%S')
    fname = f'circuit_ohms_law_{ts}.png'
    img.save(os.path.join(DIAGRAMS_DIR, fname))
    return fname


# ============================================================
# ELECTROMAGNETIC INDUCTION
# ============================================================
def draw_electromagnetic_induction():
    w, h = 700, 450
    img = Image.new('RGB', (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    # Coil (solenoid shape)
    cx, cy = 350, 225
    for i in range(6):
        x = cx - 80 + i * 30
        draw.arc([x, cy - 40, x + 30, cy + 40], start=90, end=270, fill=(50, 50, 50), width=2)

    # Magnet moving into coil
    mx = 120
    # N pole (red)
    draw.rectangle([mx, cy - 25, mx + 60, cy + 25], fill=(220, 50, 50))
    draw.text((mx + 18, cy - 12), 'N', fill=(255, 255, 255), font=_font(18, True))
    # S pole (blue)
    draw.rectangle([mx - 60, cy - 25, mx, cy + 25], fill=(37, 99, 235))
    draw.text((mx - 42, cy - 12), 'S', fill=(255, 255, 255), font=_font(18, True))

    # Arrow showing magnet movement
    _arrow(draw, mx + 70, cy, mx + 120, cy, color=(220, 50, 50), width=3)
    draw.text((mx + 75, cy - 25), 'Push', fill=(220, 50, 50), font=_font(13))

    # Galvanometer
    gx = 550
    draw.ellipse([gx - 25, cy - 25, gx + 25, cy + 25], outline=(50, 50, 50), width=2)
    draw.text((gx - 8, cy - 10), 'G', fill=(245, 158, 11), font=_font(16, True))

    # Wires from coil to galvanometer
    draw.line([(cx + 100, cy - 40), (gx, cy - 40), (gx, cy - 25)], fill=(50, 50, 50), width=2)
    draw.line([(cx + 100, cy + 40), (gx, cy + 40), (gx, cy + 25)], fill=(50, 50, 50), width=2)

    # Needle deflection
    draw.line([(gx, cy), (gx + 15, cy - 20)], fill=(220, 50, 50), width=2)

    draw.text((20, 15), 'Electromagnetic Induction', fill=(30, 30, 30), font=_font(18, True))
    draw.text((20, 40), 'Moving magnet into coil induces EMF (Faraday\'s Law)', fill=(100, 100, 100), font=_font(13))
    draw.text((20, h - 35), 'Galvanometer shows current when magnet moves', fill=(100, 100, 100), font=_font(12))

    ts = datetime.datetime.now().strftime('%H%M%S')
    fname = f'em_induction_{ts}.png'
    img.save(os.path.join(DIAGRAMS_DIR, fname))
    return fname


# ============================================================
# HUMAN EYE DIAGRAM
# ============================================================
def draw_human_eye():
    w, h = 700, 450
    img = Image.new('RGB', (w, h), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    cx, cy = 350, 225

    # Eyeball (outer)
    draw.ellipse([cx - 150, cy - 120, cx + 150, cy + 120], outline=(50, 50, 50), width=2)

    # Cornea (front bulge)
    draw.arc([cx - 200, cy - 80, cx - 80, cy + 80], start=300, end=60, fill=(37, 99, 235), width=3)

    # Lens
    draw.ellipse([cx - 30, cy - 50, cx + 30, cy + 50], outline=(16, 185, 129), width=2)
    draw.text((cx - 15, cy + 55), 'Lens', fill=(16, 185, 129), font=_font(11))

    # Retina (back of eye)
    draw.arc([cx + 50, cy - 100, cx + 180, cy + 100], start=270, end=90, fill=(220, 50, 50), width=3)
    draw.text((cx + 130, cy - 10), 'Retina', fill=(220, 50, 50), font=_font(11))

    # Optic nerve
    draw.line([(cx + 150, cy), (cx + 200, cy + 30)], fill=(50, 50, 50), width=4)
    draw.text((cx + 155, cy + 35), 'Optic\nNerve', fill=(50, 50, 50), font=_font(10))

    # Iris/Pupil
    draw.ellipse([cx - 55, cy - 20, cx - 35, cy + 20], fill=(100, 60, 30))
    draw.ellipse([cx - 50, cy - 10, cx - 40, cy + 10], fill=(10, 10, 10))
    draw.text((cx - 75, cy - 30), 'Iris', fill=(100, 60, 30), font=_font(11))

    # Light rays
    _arrow(draw, 50, cy - 40, cx - 55, cy - 5, color=(245, 158, 11), width=1)
    _arrow(draw, 50, cy + 40, cx - 55, cy + 5, color=(245, 158, 11), width=1)

    # Image on retina (inverted)
    draw.line([(cx + 120, cy - 15), (cx + 120, cy + 15)], fill=(220, 50, 50), width=2)
    draw.text((cx + 105, cy + 18), 'Image', fill=(220, 50, 50), font=_font(10))

    draw.text((cx - 20, cy - 65), 'Ciliary\nmuscle', fill=(100, 100, 100), font=_font(9))

    draw.text((20, 15), 'Human Eye - Structure', fill=(30, 30, 30), font=_font(18, True))
    draw.text((20, 40), 'Light → Cornea → Pupil → Lens → Retina (inverted image)', fill=(100, 100, 100), font=_font(13))

    ts = datetime.datetime.now().strftime('%H%M%S')
    fname = f'human_eye_{ts}.png'
    img.save(os.path.join(DIAGRAMS_DIR, fname))
    return fname


# ============================================================
# ANIMATED GIF - Light Reflection
# ============================================================
def animate_light_reflection():
    """Create animated GIF showing light ray bouncing off mirror."""
    frames = []
    w, h = 500, 400

    for step in range(20):
        img = Image.new('RGB', (w, h), (255, 255, 255))
        draw = ImageDraw.Draw(img)

        # Mirror (vertical line)
        draw.line([(400, 50), (400, 350)], fill=(100, 100, 100), width=4)
        # Mirror hatching
        for y in range(50, 350, 15):
            draw.line([(400, y), (415, y + 10)], fill=(150, 150, 150), width=1)

        # Normal (dashed)
        for y in range(50, 350, 10):
            if y % 20 == 0:
                draw.line([(400, y), (400 - 5, y)], fill=(200, 200, 200), width=1)

        # Horizontal normal
        draw.line([(300, 200), (400, 200)], fill=(180, 180, 180), width=1)
        draw.text((280, 190), 'Normal', fill=(150, 150, 150), font=_font(10))

        # Incident ray (animated)
        progress = min(step / 10.0, 1.0)
        start_x, start_y = 50, 80
        hit_x, hit_y = 400, 200

        if step < 10:
            # Ray moving toward mirror
            curr_x = start_x + (hit_x - start_x) * progress
            curr_y = start_y + (hit_y - start_y) * progress
            draw.line([(start_x, start_y), (curr_x, curr_y)], fill=(220, 50, 50), width=2)
            # Light dot
            draw.ellipse([curr_x - 5, curr_y - 5, curr_x + 5, curr_y + 5], fill=(255, 200, 0))
        else:
            # Incident ray (full)
            draw.line([(start_x, start_y), (hit_x, hit_y)], fill=(220, 50, 50), width=2)

            # Reflected ray (animated)
            ref_progress = (step - 10) / 10.0
            end_x, end_y = 50, 320
            ref_x = hit_x + (end_x - hit_x) * ref_progress
            ref_y = hit_y + (end_y - hit_y) * ref_progress
            draw.line([(hit_x, hit_y), (ref_x, ref_y)], fill=(37, 99, 235), width=2)
            draw.ellipse([ref_x - 5, ref_y - 5, ref_x + 5, ref_y + 5], fill=(255, 200, 0))

        # Labels
        draw.text((100, 70), 'Incident Ray', fill=(220, 50, 50), font=_font(12))
        if step >= 10:
            draw.text((100, 300), 'Reflected Ray', fill=(37, 99, 235), font=_font(12))

        # Angle labels
        draw.text((340, 160), 'i', fill=(220, 50, 50), font=_font(14, True))
        draw.text((340, 220), 'r', fill=(37, 99, 235), font=_font(14, True))

        draw.text((20, 10), 'Reflection of Light', fill=(30, 30, 30), font=_font(16, True))
        draw.text((20, 30), 'Angle of incidence = Angle of reflection', fill=(100, 100, 100), font=_font(11))

        frames.append(img)

    ts = datetime.datetime.now().strftime('%H%M%S')
    fname = f'anim_reflection_{ts}.gif'
    fpath = os.path.join(DIAGRAMS_DIR, fname)
    frames[0].save(fpath, save_all=True, append_images=frames[1:], duration=150, loop=0)
    return fname


# ============================================================
# DETECT & GENERATE DIAGRAM FROM QUESTION
# ============================================================
DIAGRAM_TRIGGERS = {
    'concave mirror': draw_concave_mirror,
    'convex lens': draw_convex_lens,
    'ohm': draw_circuit_ohms_law,
    'circuit': draw_circuit_ohms_law,
    'electromagnetic induction': draw_electromagnetic_induction,
    'faraday': draw_electromagnetic_induction,
    'human eye': draw_human_eye,
    'eye defect': draw_human_eye,
    'reflection': animate_light_reflection,
    'light reflect': animate_light_reflection,
}


def get_diagram_for_question(question):
    """Check if a diagram can be generated for this question."""
    q = question.lower()
    for trigger, func in DIAGRAM_TRIGGERS.items():
        if trigger in q:
            try:
                fname = func()
                return fname
            except Exception as e:
                print(f'[Diagram] Error: {e}')
                return None
    return None
