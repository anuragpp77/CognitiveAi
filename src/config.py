# ╔══════════════════════════════════════╗
# ║  config.py — All constants & settings ║
# ╚══════════════════════════════════════╝

# ── Screen ────────────────────────────────────────────────────
SW, SH   = 1280, 740
FPS      = 30

# ── Camera ────────────────────────────────────────────────────
CAM_INDEX = 0
CAM_W     = 640
CAM_H     = 480

# ── Colors ────────────────────────────────────────────────────
C_BG      = (6,   10,  20)
C_PANEL   = (12,  18,  35)
C_PANEL2  = (18,  26,  50)
C_ACCENT  = (0,   210, 255)
C_ACCENT2 = (255, 80,  160)
C_GREEN   = (0,   230, 120)
C_YELLOW  = (255, 200, 0)
C_RED     = (255, 60,  60)
C_WHITE   = (235, 240, 255)
C_GREY    = (70,  85,  115)
C_DARK    = (8,   14,  28)
C_ORANGE  = (255, 140, 0)

# ── Cognitive Load States ─────────────────────────────────────
STATES = {
    "FLOW":     {"label": "FLOW STATE",   "color": C_GREEN,  "range": (0,  25)},
    "OPTIMAL":  {"label": "OPTIMAL LOAD", "color": C_ACCENT, "range": (25, 50)},
    "HIGH":     {"label": "HIGH LOAD",    "color": C_YELLOW, "range": (50, 75)},
    "OVERLOAD": {"label": "OVERLOAD",     "color": C_RED,    "range": (75, 100)},
}

# ── Biomarker Weights (must sum to 1.0) ───────────────────────
WEIGHTS = {
    "blink":     0.22,
    "brow":      0.18,
    "lip":       0.15,
    "head":      0.15,
    "saccade":   0.13,
    "microexp":  0.10,
    "asymmetry": 0.07,
}

# ── Coaching Messages per State ───────────────────────────────
MESSAGES = {
    "FLOW": [
        "Perfect focus. You are in flow state.",
        "Peak performance detected. Keep going!",
        "Your brain is operating optimally.",
        "Excellent! Deep concentration achieved.",
    ],
    "OPTIMAL": [
        "Good cognitive engagement.",
        "You are learning effectively.",
        "Steady focus. Well done.",
        "Optimal load — this is ideal.",
    ],
    "HIGH": [
        "Stress rising. Take a slow breath.",
        "High load detected — consider a break.",
        "Brow tension increasing. Relax your face.",
        "Try the 4-7-8 breathing technique now.",
    ],
    "OVERLOAD": [
        "Cognitive overload! Stop and breathe.",
        "Your brain needs a break right now.",
        "Close your eyes for 30 seconds.",
        "Overload detected — step away briefly.",
    ],
}

BADGES = {
    "FLOW":     ["FLOW STATE!", "PEAK FOCUS!", "IN THE ZONE!"],
    "OVERLOAD": ["TAKE A BREAK", "OVERLOADED"],
}

# ── Helper ────────────────────────────────────────────────────
def score_color(s):
    """Return color based on performance score (higher = better)."""
    if s >= 80: return C_GREEN
    if s >= 55: return C_YELLOW
    return C_RED

def cls_to_state(cls):
    """Convert Cognitive Load Score to state key."""
    if cls < 25:  return "FLOW"
    if cls < 50:  return "OPTIMAL"
    if cls < 75:  return "HIGH"
    return "OVERLOAD"
