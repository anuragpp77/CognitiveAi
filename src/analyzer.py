
# ║  analyzer.py — 7 Biomarker Face Analysis      ║
# ║  Based on Sweller's Cognitive Load Theory     ║


import cv2
import numpy as np
import math
import time
import sys
from collections import deque
from src.config import WEIGHTS

# ── MediaPipe import (version-safe) ──────────────────────────
try:
    from mediapipe.python.solutions import face_mesh as _fms
    mp_face_mesh = _fms
except (ImportError, ModuleNotFoundError):
    try:
        import mediapipe as _mp
        mp_face_mesh = _mp.solutions.face_mesh
    except Exception as e:
        print(f"[ERROR] MediaPipe not found: {e}")
        sys.exit(1)


class FaceAnalyzer:
    """
    Measures 7 facial biomarkers in real time.

    Biomarkers:
        1. Blink Rate       — cognitive blink suppression
        2. Brow Furrow      — corrugator supercilii tension
        3. Lip Compression  — orbicularis oris tension
        4. Head Stability   — postural micro-movement variance
        5. Eye Saccade      — rapid involuntary eye movement
        6. Micro-Expression — sub-200ms expression delta
        7. Facial Asymmetry — left-right muscle divergence

    Output:
        self.scores  — dict of 7 scores (0-100)
        self.cls     — Cognitive Load Score (weighted sum)
    """

    # ── Landmark indices ──────────────────────────────────────
    LEFT_EYE_TOP   = 159
    LEFT_EYE_BOT   = 145
    LEFT_EYE_L     = 33
    LEFT_EYE_R     = 133
    RIGHT_EYE_TOP  = 386
    RIGHT_EYE_BOT  = 374
    RIGHT_EYE_L    = 362
    RIGHT_EYE_R    = 263
    LEFT_IRIS      = 468
    RIGHT_IRIS     = 473
    BROW_L_INNER   = 19
    BROW_R_INNER   = 248
    NOSE_TIP       = 4
    UPPER_LIP      = 13
    LOWER_LIP      = 14
    LEFT_FACE      = 234
    RIGHT_FACE     = 454
    FOREHEAD       = 10

    def __init__(self):
        self.face_mesh = mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.6,
            min_tracking_confidence=0.6,
        )

        # History buffers
        self.brow_history    = deque(maxlen=30)
        self.lip_history     = deque(maxlen=30)
        self.head_history    = deque(maxlen=90)
        self.iris_history    = deque(maxlen=20)
        self.asymm_history   = deque(maxlen=30)
        self.microexp_history= deque(maxlen=60)
        self.prev_expression = 0.0

        # Blink tracking
        self.blink_count  = 0
        self.blink_start  = time.time()
        self.eye_closed   = False
        self.blink_rate   = 15.0

        # Output scores
        self.scores = {k: 50.0 for k in WEIGHTS}
        self.cls    = 50.0
        self.face_detected = False

        print("[Analyzer] 7 biomarkers active")

    # ── Public ────────────────────────────────────────────────

    def analyze(self, frame):
        """
        Process one frame.
        Returns: (annotated_frame, mediapipe_results)
        Updates:  self.scores, self.cls, self.face_detected
        """
        h, w = frame.shape[:2]
        rgb  = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        results = self.face_mesh.process(rgb)
        rgb.flags.writeable = True

        self.face_detected = results.multi_face_landmarks is not None
        if not self.face_detected:
            return frame, results

        lm = results.multi_face_landmarks[0].landmark
        self._compute_scores(lm, w, h)
        return frame, results

    # ── Private ───────────────────────────────────────────────

    def _compute_scores(self, lm, w, h):
        alpha = 0.15   # EMA smoothing factor

        s1 = self._blink_score(lm, w, h)
        s2 = self._brow_score(lm, w, h)
        s3 = self._lip_score(lm, w, h)
        s4 = self._head_score(lm)
        s5 = self._saccade_score(lm)
        s6 = self._microexp_score(lm, w, h)
        s7 = self._asymmetry_score(lm, w, h)

        raw = {
            "blink": s1, "brow": s2, "lip": s3,
            "head":  s4, "saccade": s5,
            "microexp": s6, "asymmetry": s7,
        }

        for k, v in raw.items():
            self.scores[k] = alpha * v + (1 - alpha) * self.scores[k]

        self.cls = sum(self.scores[k] * WEIGHTS[k] for k in self.scores)

    def _ear(self, lm, top, bot, left, right, w, h):
        """Eye Aspect Ratio — vertical / horizontal diameter."""
        t = np.array([lm[top].x*w,  lm[top].y*h])
        b = np.array([lm[bot].x*w,  lm[bot].y*h])
        l = np.array([lm[left].x*w, lm[left].y*h])
        r = np.array([lm[right].x*w,lm[right].y*h])
        return np.linalg.norm(t-b) / (np.linalg.norm(l-r) + 1e-6)

    def _dist(self, lm, a, b, w, h):
        pa = np.array([lm[a].x*w, lm[a].y*h])
        pb = np.array([lm[b].x*w, lm[b].y*h])
        return np.linalg.norm(pa - pb)

    def _blink_score(self, lm, w, h):
        ear_l = self._ear(lm, self.LEFT_EYE_TOP,  self.LEFT_EYE_BOT,
                          self.LEFT_EYE_L,  self.LEFT_EYE_R,  w, h)
        ear_r = self._ear(lm, self.RIGHT_EYE_TOP, self.RIGHT_EYE_BOT,
                          self.RIGHT_EYE_L, self.RIGHT_EYE_R, w, h)
        ear   = (ear_l + ear_r) / 2.0

        if ear < 0.18 and not self.eye_closed:
            self.eye_closed  = True
            self.blink_count += 1
        elif ear >= 0.22:
            self.eye_closed = False

        elapsed = time.time() - self.blink_start
        if elapsed >= 10.0:
            self.blink_rate  = (self.blink_count / elapsed) * 60
            self.blink_count = 0
            self.blink_start = time.time()

        br = self.blink_rate
        if 12 <= br <= 22: return 10.0
        if br < 12:        return min(100, (12 - br) * 12)
        return min(100, (br - 22) * 5)

    def _brow_score(self, lm, w, h):
        brow_dist  = self._dist(lm, self.BROW_L_INNER, self.BROW_R_INNER, w, h)
        face_width = self._dist(lm, self.LEFT_FACE,    self.RIGHT_FACE,    w, h)
        ratio = brow_dist / (face_width + 1e-6)
        self.brow_history.append(ratio)
        return max(0, min(100, (0.28 - np.mean(self.brow_history)) * 500))

    def _lip_score(self, lm, w, h):
        lip_dist   = self._dist(lm, self.UPPER_LIP, self.LOWER_LIP, w, h)
        face_h     = self._dist(lm, self.FOREHEAD,  self.NOSE_TIP,  w, h)
        ratio = lip_dist / (face_h + 1e-6)
        self.lip_history.append(ratio)
        return max(0, min(100, (0.08 - np.mean(self.lip_history)) * 1000))

    def _head_score(self, lm):
        self.head_history.append((lm[self.NOSE_TIP].x, lm[self.NOSE_TIP].y))
        if len(self.head_history) < 10:
            return 30.0
        xs  = [p[0] for p in self.head_history]
        ys  = [p[1] for p in self.head_history]
        return min(100, (np.var(xs) + np.var(ys)) * 80000)

    def _saccade_score(self, lm):
        if len(lm) <= 473:
            return 30.0
        ix = (lm[self.LEFT_IRIS].x + lm[self.RIGHT_IRIS].x) / 2
        iy = (lm[self.LEFT_IRIS].y + lm[self.RIGHT_IRIS].y) / 2
        self.iris_history.append((ix, iy))
        if len(self.iris_history) < 5:
            return 30.0
        hist  = list(self.iris_history)
        diffs = [math.hypot(hist[i][0]-hist[i-1][0], hist[i][1]-hist[i-1][1])
                 for i in range(1, len(hist))]
        return min(100, np.mean(diffs) * 3000)

    def _microexp_score(self, lm, w, h):
        face_w = self._dist(lm, self.LEFT_FACE, self.RIGHT_FACE, w, h)
        ear_l  = self._ear(lm, self.LEFT_EYE_TOP, self.LEFT_EYE_BOT,
                           self.LEFT_EYE_L, self.LEFT_EYE_R, w, h)
        curr   = ear_l + face_w / 100
        delta  = abs(curr - self.prev_expression)
        self.prev_expression = curr
        self.microexp_history.append(delta)
        return min(100, np.mean(self.microexp_history) * 2000)

    def _asymmetry_score(self, lm, w, h):
        face_w     = self._dist(lm, self.LEFT_FACE, self.RIGHT_FACE, w, h)
        left_brow  = self._dist(lm, self.BROW_L_INNER, self.LEFT_EYE_TOP,  w, h)
        right_brow = self._dist(lm, self.BROW_R_INNER, self.RIGHT_EYE_TOP, w, h)
        asymm = abs(left_brow - right_brow) / (face_w + 1e-6)
        self.asymm_history.append(asymm)
        return min(100, np.mean(self.asymm_history) * 500)
