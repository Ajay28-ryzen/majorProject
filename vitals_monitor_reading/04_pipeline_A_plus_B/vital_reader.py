r"""Model C (first version): read the number in each vital crop with off-the-shelf OCR, no training.

    from vital_reader import VitalReader
    vr = VitalReader("easyocr")            # or "rapidocr", "tesseract", "both" (easyocr + rapidocr must agree)
    vr.read(crop_bgr, "SPO2")              # -> {"value": "98", "raw": "98", "conf": 0.97, "ok": True}  or  ok False when rejected

Every reading is checked: digits only, BP as systolic/diastolic, and a plausible range per vital.
Anything that fails the check is REJECTED (value None) instead of guessed, so the robot can look again.
Optional: EasyOCR reads below min_conf are rejected (default 0 = off: in tests a 0.5 cut-off removed correct reads
but hardly any wrong ones, because EasyOCR is often confident when it is wrong).

Tested 19 Nov 2026 (EasyOCR, crops enlarged to 64 px): 34/37 crops right on the 12 demo frames (tuning set) and
115/120 on 41 held-out monitor photos (95.8%; 114/120 before the decimal-point rule). Wrong reads: 2 and 1.
"""
import re
import subprocess
import tempfile
import os

import cv2
import numpy as np

RANGE = {"HR": (20, 250), "SPO2": (50, 100), "RESP": (3, 60)}
BP_SYS, BP_DIA = (50, 250), (20, 150)
SLASH_LOOKALIKE = "1l|I/7"          # what a thin "/" is often misread as


def prep(img, mode="up", height=64):
    """raw = as cropped; up = enlarged to 64 px high + 25% border; bin = up + black text on white (for Tesseract)."""
    if mode == "raw":
        return img
    h = img.shape[0]
    k = float(height) / max(h, 1)
    big = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    p = int(0.25 * big.shape[0])
    big = cv2.copyMakeBorder(big, p, p, p, p, cv2.BORDER_REPLICATE)
    if mode == "up":
        return big
    g = cv2.cvtColor(big, cv2.COLOR_BGR2GRAY)
    _, b = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    if (b > 0).mean() < 0.5:        # mostly black = light digits on a dark screen -> invert
        b = 255 - b
    return cv2.cvtColor(b, cv2.COLOR_GRAY2BGR)


def _ok_bp(s, d):
    return BP_SYS[0] <= s <= BP_SYS[1] and BP_DIA[0] <= d <= BP_DIA[1] and s > d


def parse(cls, text):
    """OCR text -> normalised value string, or None when it is not a plausible reading for this vital."""
    t = (text or "").replace(" ", "").replace("O", "0").replace("o", "0")
    if cls == "BP":
        t = t.replace(".", "").replace(",", "")
        if "/" in t:                                         # clean case: 120/80
            a, b = re.sub(r"\D", "", t.split("/")[0]), re.sub(r"\D", "", t.split("/")[1])
            for aa, bb in ((a, b), (a[:-1], b), (a, b[1:])):  # the slash also read as an extra 1 or 7 beside it: 951/58
                if (aa, bb) != (a, b) and not ((aa != a and a[-1:] in "17") or (bb != b and b[:1] in "17")):
                    continue
                if 2 <= len(aa) <= 3 and 2 <= len(bb) <= 3 and _ok_bp(int(aa), int(bb)):
                    return f"{int(aa)}/{int(bb)}"
            return None
        d = re.sub(r"[^0-9l|I]", "", t)
        digits = re.sub(r"\D", "", d)
        cands = []
        for i in range(1, len(d)):                           # slash read as 1, l, | or 7: that character is the split
            if d[i] in SLASH_LOOKALIKE and i < len(d) - 1:
                a, b = re.sub(r"\D", "", d[:i]), re.sub(r"\D", "", d[i + 1:])
                if 2 <= len(a) <= 3 and 2 <= len(b) <= 3 and _ok_bp(int(a), int(b)):
                    cands.append(f"{int(a)}/{int(b)}")
        for i in range(2, len(digits) - 1):                  # slash missed entirely: 15458 -> 154/58
            a, b = digits[:i], digits[i:]
            if 2 <= len(a) <= 3 and 2 <= len(b) <= 3 and _ok_bp(int(a), int(b)):
                cands.append(f"{int(a)}/{int(b)}")
        cands = list(dict.fromkeys(cands))
        return cands[0] if len(cands) == 1 else None         # ambiguous -> reject rather than guess
    if "." in t or "," in t:                                 # HR, SpO2, RESP are whole numbers: 1.0 is another field
        return None
    d = re.sub(r"\D", "", t)
    if not d or len(d) > 3:
        return None
    v = int(d)
    lo, hi = RANGE[cls]
    return str(v) if lo <= v <= hi else None


class VitalReader:
    def __init__(self, engine="easyocr", mode=None, heights=(64,), need=1, min_conf=0.0):
        """heights = sizes each crop is read at; need = how many of those reads must give the same number;
        min_conf = EasyOCR confidence below which a read is rejected (0 = off)."""
        self.engine, self.heights, self.need, self.min_conf = engine, heights, need, min_conf
        self.last_conf = 1.0
        self.mode = mode or ("bin" if engine == "tesseract" else "up")
        if engine in ("easyocr", "both"):
            import easyocr
            try:
                import torch
                gpu = torch.cuda.is_available()
            except Exception:
                gpu = False
            self.easy = easyocr.Reader(["en"], gpu=gpu, verbose=False)
        if engine in ("rapidocr", "both"):
            from rapidocr_onnxruntime import RapidOCR
            self.rapid = RapidOCR()

    def _text(self, img, engine):
        if engine == "easyocr":
            r = self.easy.readtext(img, allowlist="0123456789/.", detail=1)
            if not r:                                                      # tall thin digits: finder sees nothing
                g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                r = self.easy.recognize(g, allowlist="0123456789/.", detail=1)
            r = sorted(r, key=lambda x: min(p[0] for p in x[0]))           # left to right
            self.last_conf = float(min([x[2] for x in r], default=0.0))
            return "".join(x[1] for x in r)
        if engine == "rapidocr":
            r, _ = self.rapid(img)
            if not r:
                return ""
            r = sorted(r, key=lambda x: min(p[0] for p in x[0]))
            return "".join(x[1] for x in r)
        if engine == "tesseract":
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
                cv2.imwrite(f.name, img)
            try:
                out = subprocess.run(["tesseract", f.name, "-", "--psm", "7", "-c", "tessedit_char_whitelist=0123456789/"],
                                     capture_output=True, text=True, timeout=30).stdout
            finally:
                os.unlink(f.name)
            return out.strip()
        raise ValueError(engine)

    def read(self, crop_bgr, cls):
        if len(self.heights) > 1:                                  # read at several sizes, keep the number most agree on
            vals, raws = [], []
            for h in self.heights:
                t = self._text(prep(crop_bgr, self.mode, h), self.engine)
                raws.append(t); vals.append(parse(cls, t))
            good = [v for v in vals if v is not None]
            best = max(set(good), key=good.count) if good else None
            ok = best is not None and good.count(best) >= self.need
            return {"value": best if ok else None, "raw": " | ".join(raws), "ok": ok}
        img = prep(crop_bgr, self.mode, self.heights[0])
        if self.engine == "both":
            ta, tb = self._text(img, "easyocr"), self._text(img, "rapidocr")
            va, vb = parse(cls, ta), parse(cls, tb)
            ok = va is not None and va == vb
            return {"value": va if ok else None, "raw": f"{ta} | {tb}", "ok": ok}
        self.last_conf = 1.0
        t = self._text(img, self.engine)
        v = parse(cls, t)
        conf = round(self.last_conf, 3)
        if v is not None and self.engine == "easyocr" and conf < self.min_conf:
            return {"value": None, "raw": f"{t} (low confidence {conf})", "conf": conf, "ok": False}
        return {"value": v, "raw": t, "conf": conf, "ok": v is not None}
