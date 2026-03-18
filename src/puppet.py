
# ║  puppet.py — Animated AI Coach Character     ║


import pygame
import math
import random
from collections import deque
from src.config import C_ACCENT, C_ACCENT2, C_WHITE, C_GREY, C_YELLOW, C_GREEN


class PuppetCoach:
    """
    Animated puppet that reacts to cognitive load state.

    States:
        happy   → FLOW state     — smiles, dances
        neutral → OPTIMAL state  — calm, steady
        worried → HIGH load      — frowns, shakes head
        shocked → OVERLOAD       — wide eyes, panic
    """

    def __init__(self, cx, cy):
        self.cx         = cx
        self.cy         = cy
        self.state      = "neutral"
        self.t          = 0.0
        self.blink_t    = 0.0
        self.mouth_open = 0.0
        self.nod_angle  = 0.0
        self.arm_angle  = 0.0
        self.dance_t    = 0.0
        self.speaking   = False
        self.badge      = ""
        self.badge_t    = 0.0

    # ── Public ────────────────────────────────────────────────

    def update(self, dt, cls, state_key, speaking):
        self.t       += dt
        self.blink_t += dt
        self.speaking = speaking

        # Map state
        state_map = {
            "FLOW":     "happy",
            "OPTIMAL":  "neutral",
            "HIGH":     "worried",
            "OVERLOAD": "shocked",
        }
        self.state = state_map.get(state_key, "neutral")

        # Mouth animation when speaking
        if speaking:
            self.mouth_open = 0.5 + 0.5 * math.sin(self.t * 18)
        else:
            self.mouth_open = max(0, self.mouth_open - dt * 5)

        # Dance arm swing in flow state
        if state_key == "FLOW":
            self.dance_t  += dt
            self.arm_angle = math.sin(self.dance_t * 4) * 30
        else:
            self.arm_angle *= 0.9

        # Gentle head nod
        self.nod_angle = math.sin(self.t * 1.5) * 3

        # Badge countdown
        if self.badge_t > 0:
            self.badge_t -= dt
        else:
            self.badge = ""

    def show_badge(self, text):
        self.badge   = text
        self.badge_t = 3.0

    def draw(self, surf, font_sm, font_xs):
        cx, cy = self.cx, self.cy
        t      = self.t

        body_colors = {
            "happy":   (40, 160, 80),
            "neutral": (40, 100, 180),
            "worried": (180, 140, 40),
            "shocked": (180, 50,  50),
        }
        body_col = body_colors.get(self.state, (40, 100, 180))
        dark_col = tuple(max(0, c-20) for c in body_col)

        sway = int(math.sin(t * 1.2) * 3)

        self._draw_shadow(surf, cx, cy)
        self._draw_legs(surf, cx, cy, t)
        self._draw_torso(surf, cx, cy, sway, body_col, dark_col)
        self._draw_arms(surf, cx, cy, sway, body_col)
        self._draw_neck(surf, cx, cy, sway)
        self._draw_head(surf, cx, cy, sway, t)
        self._draw_badge(surf, cx, cy, font_sm)
        self._draw_label(surf, cx, cy, font_xs)
        self._draw_speaking_indicator(surf, cx, cy)

    # ── Private drawing helpers ───────────────────────────────

    def _draw_shadow(self, surf, cx, cy):
        pygame.draw.ellipse(surf, (10, 15, 30), (cx-38, cy+70, 76, 20))

    def _draw_legs(self, surf, cx, cy, t):
        swing = int(math.sin(t * 3) * 5) if self.state == "happy" else 0
        pygame.draw.line(surf, (30,40,70), (cx-8,  cy+72), (cx-10+swing,  cy+100), 10)
        pygame.draw.line(surf, (30,40,70), (cx+8,  cy+72), (cx+10-swing,  cy+100), 10)
        pygame.draw.ellipse(surf, (20,30,55), (cx-18+swing, cy+96, 20, 8))
        pygame.draw.ellipse(surf, (20,30,55), (cx+2-swing,  cy+96, 20, 8))

    def _draw_torso(self, surf, cx, cy, sway, body_col, dark_col):
        pygame.draw.rect(surf, dark_col,
                         (cx-22+sway, cy+28, 44, 48), border_radius=10)
        pygame.draw.rect(surf, body_col,
                         (cx-20+sway, cy+26, 40, 46), border_radius=10)
        # Tie
        pygame.draw.polygon(surf, C_ACCENT2, [
            (cx+sway,    cy+30), (cx-5+sway, cy+34),
            (cx-3+sway,  cy+58), (cx+sway,   cy+62),
            (cx+3+sway,  cy+58), (cx+5+sway, cy+34),
        ])

    def _draw_arms(self, surf, cx, cy, sway, body_col):
        la  = math.radians(self.arm_angle - 30)
        lax = int(cx - 20 + sway + math.cos(la + math.pi) * 32)
        lay = int(cy + 44  + math.sin(la + math.pi) * 32)
        pygame.draw.line(surf, body_col, (cx-20+sway, cy+44), (lax, lay), 10)
        pygame.draw.circle(surf, body_col, (lax, lay), 7)

        ra  = math.radians(-self.arm_angle + 30)
        rax = int(cx + 20 + sway + math.cos(ra) * 32)
        ray = int(cy + 44  + math.sin(ra) * 32)
        pygame.draw.line(surf, body_col, (cx+20+sway, cy+44), (rax, ray), 10)
        pygame.draw.circle(surf, body_col, (rax, ray), 7)

    def _draw_neck(self, surf, cx, cy, sway):
        pygame.draw.rect(surf, (220, 180, 130),
                         (cx-7+sway, cy+8, 14, 22), border_radius=5)

    def _draw_head(self, surf, cx, cy, sway, t):
        hx = cx + sway
        hy = cy - 12 + int(self.nod_angle)

        # Shadow + head
        pygame.draw.ellipse(surf, (10,15,30), (hx-27, hy+22, 54, 14))
        pygame.draw.circle(surf, (180,140,100), (hx, hy), 30)
        pygame.draw.circle(surf, (220,180,130), (hx, hy), 28)

        # Hair
        pygame.draw.ellipse(surf, (40,25,15), (hx-28, hy-30, 56, 28))

        # Eyes
        blink = math.sin(self.blink_t * 0.3) > 0.97
        for ex_off in [-10, 10]:
            ex = hx + ex_off
            ey = hy - 6
            if blink:
                pygame.draw.ellipse(surf, (40,25,15), (ex-8, ey-1, 16, 4))
            else:
                self._draw_eye(surf, ex, ey)
                self._draw_brow(surf, ex, ey)

        # Mouth
        self._draw_mouth(surf, hx, hy)

        # Cheeks when happy
        if self.state == "happy":
            for chx in [-18, 18]:
                s = pygame.Surface((16, 10), pygame.SRCALPHA)
                s.fill((255, 140, 120, 80))
                surf.blit(s, (hx+chx-8, hy+4))

    def _draw_eye(self, surf, ex, ey):
        iris_colors = {
            "happy":   (60,  180, 80),
            "neutral": (60,  120, 200),
            "worried": (200, 160, 40),
            "shocked": (200, 60,  60),
        }
        iris_col = iris_colors.get(self.state, (60, 120, 200))
        pygame.draw.ellipse(surf, (250,250,255), (ex-9, ey-7, 18, 14))
        pygame.draw.circle(surf, iris_col,     (ex, ey), 6)
        pygame.draw.circle(surf, (10,10,20),   (ex, ey), 4)
        pygame.draw.circle(surf, (255,255,255),(ex+2, ey-2), 2)

    def _draw_brow(self, surf, ex, ey):
        brow_map = {
            "happy":   [(ex-7, ey-12), (ex, ey-14), (ex+7, ey-12)],
            "worried": [(ex-7, ey-13), (ex, ey-15), (ex+7, ey-11)],
            "shocked": [(ex-7, ey-16), (ex, ey-18), (ex+7, ey-16)],
            "neutral": [(ex-7, ey-12), (ex, ey-13), (ex+7, ey-12)],
        }
        pts = brow_map.get(self.state, brow_map["neutral"])
        pygame.draw.lines(surf, (40,25,15), False, pts, 3)

    def _draw_mouth(self, surf, hx, hy):
        mo = int(self.mouth_open * 8)
        if self.state == "happy":
            pygame.draw.arc(surf, (180,60,60),
                            (hx-10, hy+8, 20, 12+mo), math.pi, 2*math.pi, 3)
        elif self.state == "worried":
            pygame.draw.arc(surf, (150,80,60),
                            (hx-10, hy+12, 20, 10), 0, math.pi, 3)
        elif self.state == "shocked":
            pygame.draw.ellipse(surf, (180,60,60),
                                (hx-8, hy+8, 16, 12+mo))
        else:
            pygame.draw.line(surf, (160,100,80),
                             (hx-8, hy+14), (hx+8, hy+14), 3)
            if mo > 2:
                pygame.draw.ellipse(surf, (180,60,60),
                                    (hx-6, hy+11, 12, mo+4))

    def _draw_badge(self, surf, cx, cy, font_sm):
        if self.badge and self.badge_t > 0:
            alpha  = min(1.0, self.badge_t)
            b_surf = pygame.Surface((200, 36), pygame.SRCALPHA)
            b_surf.fill((255, 210, 0, int(200*alpha)))
            surf.blit(b_surf, (cx-100, cy-80))
            txt = font_sm.render(self.badge, True, (0,0,0))
            surf.blit(txt, (cx - txt.get_width()//2, cy-74))

    def _draw_label(self, surf, cx, cy, font_xs):
        lbl = font_xs.render("AI COACH", True, C_ACCENT)
        surf.blit(lbl, (cx - lbl.get_width()//2, cy+108))

    def _draw_speaking_indicator(self, surf, cx, cy):
        if not self.speaking:
            return
        hy = cy - 12 + int(self.nod_angle)
        for i in range(3):
            r = 3 + i*3
            a = int(100 - i*30)
            c_surf = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
            pygame.draw.circle(c_surf, (*C_ACCENT, a), (r, r), r)
            surf.blit(c_surf, (cx+35-r, hy-5-r))
