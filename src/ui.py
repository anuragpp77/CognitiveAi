# ╔══════════════════════════════════════════════╗
# ║  ui.py — All pygame drawing / UI components  ║
# ╚══════════════════════════════════════════════╝

import pygame
import math
import numpy as np
from collections import deque
from src.config import (
    SW, SH, C_BG, C_PANEL, C_PANEL2, C_ACCENT, C_ACCENT2,
    C_GREEN, C_YELLOW, C_RED, C_WHITE, C_GREY, C_DARK,
    STATES, score_color, cls_to_state
)


# ══════════════════════════════════════════════════════════════
#  TIMELINE GRAPH
# ══════════════════════════════════════════════════════════════

class TimelineGraph:
    """Scrolling real-time graph of Cognitive Load Score."""

    def __init__(self, max_pts=300):
        self.data    = deque(maxlen=max_pts)
        self.max_pts = max_pts

    def add(self, cls_value):
        self.data.append(cls_value)

    def draw(self, surf, x, y, w, h, font_xs):
        pygame.draw.rect(surf, C_PANEL2, (x, y, w, h), border_radius=6)
        pygame.draw.rect(surf, C_GREY,   (x, y, w, h), 1, border_radius=6)

        if len(self.data) < 2:
            return

        data = list(self.data)

        # Zone fills
        zones = [
            (0,  25, (*C_GREEN,  30)),
            (25, 50, (*C_ACCENT, 25)),
            (50, 75, (*C_YELLOW, 25)),
            (75, 100,(*C_RED,    25)),
        ]
        for lo, hi, col in zones:
            zy1 = y + h - int(hi  / 100 * h)
            zy2 = y + h - int(lo  / 100 * h)
            s   = pygame.Surface((w-2, zy2-zy1), pygame.SRCALPHA)
            s.fill(col)
            surf.blit(s, (x+1, zy1))

        # Grid
        for pct in [25, 50, 75]:
            gy = y + h - int(pct / 100 * h)
            pygame.draw.line(surf, (*C_GREY, 60), (x, gy), (x+w, gy), 1)

        # Data line
        pts = [
            (x + int(i / (self.max_pts-1) * w),
             y + h - int(v / 100 * h))
            for i, v in enumerate(data)
        ]
        for i in range(1, len(pts)):
            col = score_color(100 - data[i])
            pygame.draw.line(surf, col, pts[i-1], pts[i], 2)

        # Dot at latest point
        lx, ly = pts[-1]
        col = score_color(100 - data[-1])
        pygame.draw.circle(surf, col,     (lx, ly), 5)
        pygame.draw.circle(surf, C_WHITE, (lx, ly), 3)

        # Y labels
        for label, pct in [("FLOW",12),("OPT",37),("HIGH",62),("OVR",87)]:
            ly2 = y + h - int(pct / 100 * h)
            txt = font_xs.render(label, True, C_GREY)
            surf.blit(txt, (x+4, ly2-7))


# ══════════════════════════════════════════════════════════════
#  SCORE BAR
# ══════════════════════════════════════════════════════════════

def draw_score_bar(surf, font_sm, font_xs, x, y, w, h,
                   label, score, weight, desc):
    """Single biomarker progress bar with label and description."""
    col = score_color(100 - score)

    pygame.draw.rect(surf, C_PANEL2, (x, y, w, h), border_radius=5)

    lbl = font_xs.render(label, True, C_WHITE)
    wt  = font_xs.render(f"w={weight}", True, C_GREY)
    surf.blit(lbl, (x+10, y+5))
    surf.blit(wt,  (x+w-40, y+5))

    bar_x, bar_y = x+10, y+24
    bar_w, bar_h = w-20, 10
    pygame.draw.rect(surf, C_DARK, (bar_x, bar_y, bar_w, bar_h), border_radius=5)
    fill = int(bar_w * score / 100)
    if fill > 0:
        pygame.draw.rect(surf, col, (bar_x, bar_y, fill, bar_h), border_radius=5)

    val = font_sm.render(f"{score:.0f}%", True, col)
    surf.blit(val, (x+w-55, y+20))

    d_txt = font_xs.render(desc, True, C_GREY)
    surf.blit(d_txt, (x+10, y+h-16))


# ══════════════════════════════════════════════════════════════
#  CLS RADIAL DISPLAY
# ══════════════════════════════════════════════════════════════

def draw_cls_display(surf, font_big, font_sm, cx, cy, cls, state_key):
    """Circular radial gauge for Cognitive Load Score."""
    state = STATES[state_key]
    col   = state["color"]
    r     = 70

    pygame.draw.circle(surf, C_DARK,  (cx, cy), r+8)
    pygame.draw.circle(surf, C_PANEL, (cx, cy), r+4)

    # Arc fill
    start = -math.pi / 2
    end   = start + (2 * math.pi * cls / 100)
    steps = max(3, int(cls * 2))
    pts   = [(cx, cy)]
    for i in range(steps+1):
        a = start + (end - start) * i / steps
        pts.append((cx + int(math.cos(a)*r), cy + int(math.sin(a)*r)))
    if len(pts) >= 3:
        s = pygame.Surface((r*2+20, r*2+20), pygame.SRCALPHA)
        adjusted = [(p[0]-cx+r+10, p[1]-cy+r+10) for p in pts]
        pygame.draw.polygon(s, (*col, 120), adjusted)
        surf.blit(s, (cx-r-10, cy-r-10))

    pygame.draw.circle(surf, C_PANEL, (cx, cy), r-8)
    pygame.draw.circle(surf, col,     (cx, cy), r+4, 3)

    score_txt = font_big.render(f"{cls:.0f}", True, col)
    surf.blit(score_txt, (cx - score_txt.get_width()//2, cy-22))

    lbl = font_sm.render("CLS", True, C_GREY)
    surf.blit(lbl, (cx - lbl.get_width()//2, cy+10))

    state_txt = font_sm.render(state["label"], True, col)
    surf.blit(state_txt, (cx - state_txt.get_width()//2, cy+32))


# ══════════════════════════════════════════════════════════════
#  TOP BAR
# ══════════════════════════════════════════════════════════════

def draw_topbar(surf, font_title, font_xs, font_sm, session_active, session_duration):
    pygame.draw.rect(surf, C_PANEL, (0, 0, SW, 48))
    pygame.draw.line(surf, C_ACCENT, (0, 48), (SW, 48), 1)

    title = font_title.render("CognitionAI", True, C_ACCENT)
    surf.blit(title, (20, 14))

    sub = font_xs.render(
        "Real-Time Cognitive Load Analysis  |  Based on Sweller CLT (1988)",
        True, C_GREY)
    surf.blit(sub, (220, 18))

    if session_active:
        m   = int(session_duration) // 60
        s   = int(session_duration) % 60
        tim = font_sm.render(f"● REC  {m:02d}:{s:02d}", True, C_RED)
    else:
        tim = font_sm.render("■ STOPPED", True, C_GREY)
    surf.blit(tim, (SW-160, 16))


# ══════════════════════════════════════════════════════════════
#  RIGHT PANEL (puppet container + message + controls)
# ══════════════════════════════════════════════════════════════

def draw_right_panel(surf, font_sm, font_xs, rp_x, rp_y, rp_w, rp_h,
                     current_msg):
    pygame.draw.rect(surf, C_PANEL, (rp_x, rp_y, rp_w, rp_h), border_radius=8)
    pygame.draw.rect(surf, C_GREY,  (rp_x, rp_y, rp_w, rp_h), 1, border_radius=8)

    # Message box
    msg_y = rp_y + 390
    pygame.draw.rect(surf, C_DARK,   (rp_x+10, msg_y, rp_w-20, 90), border_radius=6)
    pygame.draw.rect(surf, C_ACCENT, (rp_x+10, msg_y, rp_w-20, 90), 1, border_radius=6)

    coach_lbl = font_xs.render("COACH SAYS:", True, C_ACCENT)
    surf.blit(coach_lbl, (rp_x+18, msg_y+8))

    # Word-wrap
    words, lines, line = current_msg.split(), [], ""
    for word in words:
        test = line + word + " "
        if font_xs.size(test)[0] > rp_w-40:
            lines.append(line)
            line = word + " "
        else:
            line = test
    if line:
        lines.append(line)

    for li, ln in enumerate(lines[:4]):
        t = font_xs.render(ln.strip(), True, C_WHITE)
        surf.blit(t, (rp_x+18, msg_y+24+li*16))

    # Controls
    ctrl_y = msg_y + 100
    pygame.draw.rect(surf, C_DARK, (rp_x+10, ctrl_y, rp_w-20, 90), border_radius=6)
    ctrl_lbl = font_xs.render("CONTROLS:", True, C_GREY)
    surf.blit(ctrl_lbl, (rp_x+18, ctrl_y+8))

    for ci, (key, action) in enumerate([("SPACE","Start/Stop"),("R","PDF Report"),("Q","Quit")]):
        k = font_xs.render(f"[{key}]", True, C_ACCENT2)
        a = font_xs.render(action, True, C_WHITE)
        surf.blit(k, (rp_x+18, ctrl_y+24+ci*18))
        surf.blit(a, (rp_x+70, ctrl_y+24+ci*18))


# ══════════════════════════════════════════════════════════════
#  BACKGROUND GRID
# ══════════════════════════════════════════════════════════════

def draw_background(surf):
    surf.fill(C_BG)
    for gx in range(0, SW, 60):
        pygame.draw.line(surf, (12,18,35), (gx,0), (gx,SH))
    for gy in range(0, SH, 60):
        pygame.draw.line(surf, (12,18,35), (0,gy), (SW,gy))


# ══════════════════════════════════════════════════════════════
#  PARTICLES
# ══════════════════════════════════════════════════════════════

class ParticleSystem:
    def __init__(self):
        self.particles = []

    def spawn(self, x, y, col, n=12):
        import random
        for _ in range(n):
            import math
            a   = random.uniform(0, math.pi*2)
            spd = random.uniform(1, 4)
            self.particles.append({
                "x": float(x), "y": float(y),
                "vx": math.cos(a)*spd, "vy": math.sin(a)*spd,
                "life": 1.0, "col": col,
                "r": random.randint(2, 5),
            })

    def update(self, dt):
        for p in self.particles[:]:
            p["x"]    += p["vx"]
            p["y"]    += p["vy"]
            p["life"] -= dt * 1.5
            p["vy"]   += 0.1
            if p["life"] <= 0:
                self.particles.remove(p)

    def draw(self, surf):
        for p in self.particles:
            alpha = max(0, int(p["life"] * 255))
            r     = max(1, int(p["r"] * p["life"]))
            ps    = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
            pygame.draw.circle(ps, (*p["col"], alpha), (r, r), r)
            surf.blit(ps, (int(p["x"])-r, int(p["y"])-r))
