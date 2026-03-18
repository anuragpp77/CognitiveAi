
# ║  report.py — Academic PDF Report Generator  ║
# ║  Based on Sweller's Cognitive Load Theory    ║


from datetime import datetime
from src.config import STATES, cls_to_state

try:
    from reportlab.pdfgen import canvas as rl_canvas
    from reportlab.lib.pagesizes import A4
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    print("[PDF] Install reportlab: pip install reportlab")


def generate_report(session_data, filename="CognitionAI_Report.pdf"):
    """
    Generate a professional academic-style PDF report.

    session_data keys:
        duration        — session length in seconds
        avg_cls         — average Cognitive Load Score
        scores          — dict of 7 biomarker averages
        recommendations — list of recommendation strings
    """
    if not PDF_AVAILABLE:
        print("[PDF] reportlab not installed")
        return False

    try:
        W, H   = A4
        c      = rl_canvas.Canvas(filename, pagesize=A4)
        margin = 50

        _draw_header(c, W, H, margin, session_data)
        _draw_research_bar(c, W, H, margin)
        y = H - 170
        y = _draw_cls_section(c, W, margin, y, session_data["avg_cls"])
        y = _draw_biomarkers(c, W, margin, y, session_data["scores"])
        y = _draw_recommendations(c, W, margin, y,
                                  session_data.get("recommendations", []))
        _draw_footer(c, W)

        c.save()
        print(f"[PDF] Report saved: {filename}")
        return True

    except Exception as e:
        print(f"[PDF] Error: {e}")
        return False


# ── Section helpers ───────────────────────────────────────────

def _draw_header(c, W, H, margin, data):
    c.setFillColorRGB(0.04, 0.07, 0.16)
    c.rect(0, H-80, W, 80, fill=1, stroke=0)

    c.setFillColorRGB(0, 0.82, 1)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(margin, H-42, "CognitionAI")

    c.setFillColorRGB(0.9, 0.95, 1)
    c.setFont("Helvetica", 11)
    c.drawString(margin, H-62, "Real-Time Cognitive Load Analysis Report")

    c.setFillColorRGB(0.6, 0.7, 0.8)
    c.setFont("Helvetica", 9)
    c.drawRightString(W-margin, H-42,
                      f"Date: {datetime.now().strftime('%d %B %Y')}")
    c.drawRightString(W-margin, H-56,
                      f"Session: {data['duration']:.0f} seconds")


def _draw_research_bar(c, W, H, margin):
    y = H - 110
    c.setFillColorRGB(0.04, 0.07, 0.16)
    c.rect(margin, y-36, W-2*margin, 36, fill=1, stroke=0)
    c.setFillColorRGB(0, 0.82, 1)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(margin+10, y-14, "Theoretical Foundation")
    c.setFillColorRGB(0.75, 0.85, 0.95)
    c.setFont("Helvetica", 8)
    c.drawString(margin+10, y-28,
        "Based on Sweller's Cognitive Load Theory (1988). "
        "7 non-invasive facial biomarkers replace $5,000+ EEG equipment.")


def _draw_cls_section(c, W, margin, y, cls):
    state     = cls_to_state(cls)
    sc_map    = {
        "FLOW":     (0, 0.9, 0.47),
        "OPTIMAL":  (0, 0.82, 1),
        "HIGH":     (1, 0.78, 0),
        "OVERLOAD": (1, 0.24, 0.24),
    }
    sc = sc_map[state]
    state_label = STATES[state]["label"]

    c.setFillColorRGB(0.07, 0.1, 0.2)
    c.rect(margin, y-70, W-2*margin, 70, fill=1, stroke=0)

    c.setFillColorRGB(*sc)
    c.setFont("Helvetica-Bold", 28)
    c.drawString(margin+20, y-42, f"{cls:.1f}")

    c.setFont("Helvetica-Bold", 10)
    c.drawString(margin+80, y-26, "/ 100")

    c.setFillColorRGB(0.85, 0.9, 1)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(margin+80, y-42, "AVERAGE COGNITIVE LOAD SCORE")

    c.setFillColorRGB(0.7, 0.8, 0.9)
    c.setFont("Helvetica", 9)
    c.drawString(margin+80, y-56, f"State: {state_label}")

    # Bar
    bx, bw = margin+20, W-2*margin-40
    c.setFillColorRGB(0.1, 0.15, 0.3)
    c.rect(bx, y-58, bw, 10, fill=1, stroke=0)
    c.setFillColorRGB(*sc)
    c.rect(bx, y-58, bw*cls/100, 10, fill=1, stroke=0)

    return y - 90


def _draw_biomarkers(c, W, margin, y, scores):
    c.setFillColorRGB(0.9, 0.95, 1)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(margin, y, "Biomarker Breakdown")
    y -= 16

    indicators = [
        ("Blink Rate Analysis",     scores["blink"],     "Cognitive blink suppression (w=0.22)"),
        ("Brow Furrow Intensity",   scores["brow"],      "Corrugator supercilii tension (w=0.18)"),
        ("Lip Compression Index",   scores["lip"],       "Orbicularis oris tension (w=0.15)"),
        ("Head Stability Variance", scores["head"],      "Postural micro-movement (w=0.15)"),
        ("Eye Saccade Velocity",    scores["saccade"],   "Rapid involuntary eye movement (w=0.13)"),
        ("Micro-Expression Rate",   scores["microexp"],  "Sub-200ms expression delta (w=0.10)"),
        ("Facial Asymmetry Index",  scores["asymmetry"], "Left-right divergence (w=0.07)"),
    ]

    for i, (name, score, desc) in enumerate(indicators):
        row_y  = y - i * 38
        bg_col = (0.06, 0.1, 0.2) if i%2==0 else (0.04, 0.07, 0.16)
        c.setFillColorRGB(*bg_col)
        c.rect(margin, row_y-28, W-2*margin, 34, fill=1, stroke=0)

        sc2 = (score/100, (1-score/100)*0.9, 0.1) if score > 50 else (0, score/100*0.6+0.3, 0.47)

        c.setFillColorRGB(0.85, 0.9, 1)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(margin+10, row_y-10, name)
        c.setFillColorRGB(0.55, 0.65, 0.8)
        c.setFont("Helvetica", 7)
        c.drawString(margin+10, row_y-22, desc)

        bx, bw = margin+240, 180
        c.setFillColorRGB(0.1, 0.15, 0.3)
        c.rect(bx, row_y-18, bw, 8, fill=1, stroke=0)
        c.setFillColorRGB(*sc2)
        c.rect(bx, row_y-18, bw*score/100, 8, fill=1, stroke=0)

        c.setFillColorRGB(0.9, 0.95, 1)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(bx+bw+8, row_y-12, f"{score:.1f}%")

    return y - len(indicators)*38 - 20


def _draw_recommendations(c, W, margin, y, recs):
    c.setFillColorRGB(0.9, 0.95, 1)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(margin, y, "AI Recommendations")
    y -= 16

    default_recs = [
        "Take a 5-minute break every 25 minutes (Pomodoro Technique)",
        "Optimal learning occurs at CLS 25-50 — schedule hard tasks for peak hours",
        "Practice box breathing: 4s inhale, 4s hold, 4s exhale",
        "Blink consciously every 20 seconds to reduce eye strain",
    ]
    recs = (recs or default_recs)[:5]

    for rec in recs:
        c.setFillColorRGB(0.06, 0.1, 0.2)
        c.rect(margin, y-20, W-2*margin, 22, fill=1, stroke=0)
        c.setFillColorRGB(0, 0.82, 1)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(margin+10, y-13, "->")
        c.setFillColorRGB(0.85, 0.9, 1)
        c.setFont("Helvetica", 9)
        c.drawString(margin+24, y-13, rec)
        y -= 28

    return y


def _draw_footer(c, W):
    margin = 50
    c.setFillColorRGB(0.04, 0.07, 0.16)
    c.rect(0, 0, W, 75, fill=1, stroke=0)
    c.setFillColorRGB(0.5, 0.6, 0.8)
    c.setFont("Helvetica", 7)
    refs = [
        "Sweller, J. (1988). Cognitive load during problem solving. Cognition and Instruction, 4, 257-293.",
        "van Merriënboer, J. & Sweller, J. (2005). Cognitive load theory and complex learning. Educational Psychology Review.",
        "Paas, F., Renkl, A., & Sweller, J. (2003). Cognitive load theory and instructional design. Educational Psychologist.",
    ]
    for i, ref in enumerate(refs):
        c.drawString(margin, 65-i*14, ref)

    c.setFillColorRGB(0, 0.82, 1)
    c.setFont("Helvetica-Bold", 7)
    c.drawString(margin, 20, "CognitionAI — Non-invasive cognitive load measurement")
    c.drawRightString(W-margin, 20, "Generated by CognitionAI v1.0")
