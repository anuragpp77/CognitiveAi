# 🧠 CognitionAI — Real-Time Cognitive Load Analyzer

> *"Current cognitive load measurement requires $5,000 EEG equipment. This project replaces it with a webcam."*

Based on **Sweller's Cognitive Load Theory (1988)** — published in *Cognition and Instruction* journal.

---

## Project Structure

```
cognition_ai/
│
├── main.py               ← Entry point — runs the app
│
├── src/
│   ├── config.py         ← All constants, colors, weights, messages
│   ├── analyzer.py       ← 7 biomarker face analysis engine
│   ├── puppet.py         ← Animated AI coach character
│   ├── voice.py          ← Text-to-speech coaching engine
│   ├── ui.py             ← All pygame UI components
│   └── report.py         ← Academic PDF report generator
│
└── requirements.txt
```

---

## Install & Run

```bash
pip install -r requirements.txt
python main.py
```

## Controls

| Key     | Action          |
|---------|-----------------|
| `SPACE` | Start / Stop    |
| `R`     | Generate PDF    |
| `Q`     | Quit            |

---

## The 7 Biomarkers

| # | Biomarker          | Weight | Scientific Basis                        |
|---|--------------------|--------|-----------------------------------------|
| 1 | Blink Rate         | 0.22   | Cognitive suppression of blink reflex   |
| 2 | Brow Furrow        | 0.18   | Corrugator supercilii muscle contraction|
| 3 | Lip Compression    | 0.15   | Orbicularis oris tension                |
| 4 | Head Stability     | 0.15   | Postural micro-movement variance        |
| 5 | Eye Saccade        | 0.13   | Rapid involuntary eye movements         |
| 6 | Micro-Expression   | 0.10   | Sub-200ms expression delta              |
| 7 | Facial Asymmetry   | 0.07   | Left-right muscular divergence          |

---

## Cognitive Load Score Formula

```
CLS = Σ (score_i × weight_i)

States:
  0  - 25  → FLOW STATE    (peak performance)
  25 - 50  → OPTIMAL LOAD  (ideal learning)
  50 - 75  → HIGH LOAD     (stressed)
  75 - 100 → OVERLOAD      (stop and rest)
```

---

## References

- Sweller, J. (1988). Cognitive load during problem solving. *Cognition and Instruction*, 4, 257-293.
- van Merriënboer, J. & Sweller, J. (2005). Cognitive load theory and complex learning. *Educational Psychology Review*.
- Paas, F., Renkl, A., & Sweller, J. (2003). Cognitive load theory and instructional design. *Educational Psychologist*.
