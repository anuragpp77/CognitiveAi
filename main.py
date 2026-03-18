
# pip install opencv-python mediapipe pygame numpy pyttsx3 reportlab

import pygame
import cv2
import time
import random
import sys
import numpy as np

from src.config    import (SW, SH, FPS, CAM_INDEX, CAM_W, CAM_H,
                            STATES, MESSAGES, BADGES,
                            C_GREEN, C_RED, C_GREY, C_ACCENT,
                            C_WHITE, C_DARK, C_PANEL,
                            score_color, cls_to_state)
from src.analyzer  import FaceAnalyzer
from src.puppet    import PuppetCoach
from src.voice     import VoiceEngine
from src.report    import generate_report
from src.ui        import (TimelineGraph, ParticleSystem,
                            draw_score_bar, draw_cls_display,
                            draw_topbar, draw_right_panel,
                            draw_background)



#  BIOMARKER BAR DEFINITIONS


BARS = [
    ("Blink Rate",    "blink",     "0.22", "Cognitive blink suppression"),
    ("Brow Furrow",   "brow",      "0.18", "Corrugator muscle tension"),
    ("Lip Compress",  "lip",       "0.15", "Orbicularis tension"),
    ("Head Stability","head",      "0.15", "Postural micro-movement"),
    ("Eye Saccade",   "saccade",   "0.13", "Rapid eye movement rate"),
    ("Micro-Expr",    "microexp",  "0.10", "Sub-200ms expression delta"),
    ("Asymmetry",     "asymmetry", "0.07", "Left-right facial divergence"),
]



#  MAIN


def main():
    pygame.init()
    surf  = pygame.display.set_mode((SW, SH))
    pygame.display.set_caption("CognitionAI — Cognitive Load Analyzer")
    clock = pygame.time.Clock()

    # Fonts
    font_title = pygame.font.SysFont("consolas", 18, bold=True)
    font_big   = pygame.font.SysFont("consolas", 36, bold=True)
    font_sm    = pygame.font.SysFont("consolas", 13, bold=True)
    font_xs    = pygame.font.SysFont("consolas", 11)

    # Modules
    analyzer  = FaceAnalyzer()
    puppet    = PuppetCoach(SW-130, 260)
    voice     = VoiceEngine()
    timeline  = TimelineGraph(max_pts=300)
    particles = ParticleSystem()

    # Camera
    cap = cv2.VideoCapture(CAM_INDEX, cv2.CAP_DSHOW)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  CAM_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_H)


    # Session state
    session_active   = False
    session_start    = 0.0
    session_duration = 0.0
    cls_history      = []
    score_history    = {k: [] for k in ["blink","brow","lip","head","saccade","microexp","asymmetry"]}
    current_msg      = "Press SPACE to begin your session"
    coach_timer      = 8.0
    prev_state       = ""

    print("=" * 55)
    print("  CognitionAI — Cognitive Load Analyzer")
    print("  SPACE=start  R=PDF report  Q=quit")
    print("=" * 55)

    voice.say("Welcome to CognitionAI. Press space to begin.")

    # ── Main loop ─────────────────────────────────────────────
    while True:
        dt = clock.tick(FPS) / 1000.0

        # ── Events ────────────────────────────────────────────
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                cap.release()
                pygame.quit()
                sys.exit()

            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_q:
                    cap.release()
                    pygame.quit()
                    sys.exit()

                if ev.key == pygame.K_SPACE:
                    session_active = not session_active
                    if session_active:
                        session_start    = time.time()
                        cls_history      = []
                        score_history    = {k: [] for k in score_history}
                        current_msg      = "Session started — analyzing..."
                        voice.say("Session started. Monitoring your cognitive load.")
                        particles.spawn(SW//2, SH//2, C_GREEN, 20)
                    else:
                        session_duration = time.time() - session_start
                        current_msg      = "Session stopped. Press R for PDF report."
                        voice.say("Session complete. Press R for your report.")

                if ev.key == pygame.K_r and not session_active and cls_history:
                    _generate_report(cls_history, score_history,
                                     session_duration, current_msg,
                                     voice, particles)
                    current_msg = "PDF report saved!"

        # ── Camera + Analysis ──────────────────────────────────
        ret, frame = cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            frame, _ = analyzer.analyze(frame)

        # ── Session logic ──────────────────────────────────────
        state_key = cls_to_state(analyzer.cls)

        if session_active:
            session_duration = time.time() - session_start
            timeline.add(analyzer.cls)
            cls_history.append(analyzer.cls)
            for k in score_history:
                score_history[k].append(analyzer.scores[k])

            # Coach messages
            coach_timer -= dt
            if coach_timer <= 0 or state_key != prev_state:
                current_msg = random.choice(MESSAGES.get(state_key, MESSAGES["OPTIMAL"]))
                voice.say(current_msg)
                coach_timer = random.uniform(8, 14)
                prev_state  = state_key

                if state_key in BADGES:
                    puppet.show_badge(random.choice(BADGES[state_key]))
                if state_key == "FLOW":
                    particles.spawn(puppet.cx, puppet.cy-50, C_GREEN, 15)

        # ── Update ─────────────────────────────────────────────
        puppet.update(dt, analyzer.cls, state_key, voice.is_speaking())
        particles.update(dt)

        # ══ DRAW ══════════════════════════════════════════════

        draw_background(surf)
        draw_topbar(surf, font_title, font_xs, font_sm,
                    session_active, session_duration)

        # Webcam
        cam_x, cam_y, cam_w, cam_h = 20, 60, 480, 360
        if ret:
            frame_rgb  = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_surf = pygame.surfarray.make_surface(
                cv2.resize(frame_rgb, (cam_w, cam_h)).transpose(1,0,2))
            surf.blit(frame_surf, (cam_x, cam_y))

        border_col = STATES[state_key]["color"] if session_active else C_GREY
        pygame.draw.rect(surf, border_col,
                         (cam_x, cam_y, cam_w, cam_h), 2, border_radius=6)

        det_col = C_GREEN if analyzer.face_detected else C_RED
        det_txt = font_xs.render(
            "● FACE DETECTED" if analyzer.face_detected else "○ NO FACE",
            True, det_col)
        surf.blit(det_txt, (cam_x+10, cam_y+cam_h-22))

        # CLS gauge
        draw_cls_display(surf, font_big, font_sm,
                         cam_x + cam_w + 110, 155,
                         analyzer.cls, state_key)

        # Biomarker bars
        bar_start_x = cam_x
        bar_start_y = cam_y + cam_h + 14
        bar_col_w   = (SW - 20 - bar_start_x - 270) // 4
        bar_h_each  = 52

        for i, (label, key, wt, desc) in enumerate(BARS):
            bx = bar_start_x + (i%4) * (bar_col_w+6)
            by = bar_start_y + (i//4) * (bar_h_each+6)
            draw_score_bar(surf, font_sm, font_xs,
                           bx, by, bar_col_w, bar_h_each,
                           label, analyzer.scores[key], wt, desc)

        # Timeline
        tl_x = bar_start_x
        tl_y = bar_start_y + 2*(bar_h_each+6) + 6
        tl_w = SW - 20 - tl_x - 270
        tl_h = SH - tl_y - 14

        tl_lbl = font_xs.render("COGNITIVE LOAD TIMELINE", True, C_GREY)
        surf.blit(tl_lbl, (tl_x, tl_y-16))
        timeline.draw(surf, tl_x, tl_y, tl_w, tl_h, font_xs)

        # Right panel
        rp_x, rp_y, rp_w, rp_h = SW-265, 58, 248, SH-70
        draw_right_panel(surf, font_sm, font_xs,
                         rp_x, rp_y, rp_w, rp_h, current_msg)
        puppet.draw(surf, font_sm, font_xs)

        # Particles
        particles.draw(surf)

        pygame.display.flip()


# ══════════════════════════════════════════════════════════════
#  REPORT HELPER
# ══════════════════════════════════════════════════════════════

def _generate_report(cls_history, score_history, duration, msg, voice, particles):
    avg_cls    = float(np.mean(cls_history))
    avg_scores = {k: float(np.mean(v)) if v else 50.0
                  for k, v in score_history.items()}

    recs = []
    if avg_scores["blink"] > 60:
        recs.append("Low blink rate — take eye breaks every 20 minutes")
    if avg_scores["brow"] > 60:
        recs.append("High brow tension — practice facial relaxation")
    if avg_scores["head"] > 60:
        recs.append("Head instability — improve ergonomic setup")
    if avg_cls > 60:
        recs.append("High average load — use Pomodoro: 25min work / 5min break")
    if avg_cls < 30:
        recs.append("Low cognitive engagement — increase task complexity")
    if not recs:
        recs.append("Excellent cognitive performance throughout session!")
    recs.append("Optimal cognitive load: CLS 25-50 for peak learning")

    ok = generate_report({
        "duration":        duration,
        "avg_cls":         avg_cls,
        "scores":          avg_scores,
        "recommendations": recs,
    })

    if ok:
        voice.say("Your cognitive load report has been generated.")
        from src.config import C_GREEN
        particles.spawn(640, 400, C_GREEN, 30)


if __name__ == "__main__":
    main()
