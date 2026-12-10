"""
שלב 2א – תרגום פיקסל במסך למיקום על המגרש (מטרים) ומשם לאזור.

מצלמת שידור מצלמת את המגרש בזווית. הומוגרפיה היא מטריצה 3x3 שממפה כל
נקודה על הדשא בפריים לנקודה במגרש "מבט על" (105x68 מ').
מספיקות 4 נקודות ידועות (למשל פינות הרחבה, נקודת מרכז, חיבור קו אמצע לקו צד).

בשלב הזה הכיול ידני (מסמנים נקודות). בשלב 2ב נזהה את הקווים אוטומטית
ונעקוב אחרי תזוזת המצלמה מפריים לפריים.
"""
from __future__ import annotations

import numpy as np
import cv2

from .zones import PITCH_LENGTH as L, PITCH_WIDTH as W, zone_from_xy

# נקודות ייחוס על המגרש (מטרים, x משמאל לימין, y מלמעלה למטה)
_box_top = (W - 40.32) / 2
_box_bot = W - _box_top
_six_top = (W - 18.32) / 2
_six_bot = W - _six_top

PITCH_POINTS = {
    "corner_tl": (0, 0), "corner_bl": (0, W), "corner_tr": (L, 0), "corner_br": (L, W),
    "half_top": (L / 2, 0), "half_bottom": (L / 2, W), "center": (L / 2, W / 2),
    "circle_top": (L / 2, W / 2 - 9.15), "circle_bottom": (L / 2, W / 2 + 9.15),
    # רחבה שמאלית
    "lbox_top_goal": (0, _box_top), "lbox_bot_goal": (0, _box_bot),
    "lbox_top_edge": (16.5, _box_top), "lbox_bot_edge": (16.5, _box_bot),
    "l6_top_goal": (0, _six_top), "l6_bot_goal": (0, _six_bot),
    "l6_top_edge": (5.5, _six_top), "l6_bot_edge": (5.5, _six_bot),
    "lpenalty": (11, W / 2),
    # רחבה ימנית
    "rbox_top_goal": (L, _box_top), "rbox_bot_goal": (L, _box_bot),
    "rbox_top_edge": (L - 16.5, _box_top), "rbox_bot_edge": (L - 16.5, _box_bot),
    "r6_top_goal": (L, _six_top), "r6_bot_goal": (L, _six_bot),
    "r6_top_edge": (L - 5.5, _six_top), "r6_bot_edge": (L - 5.5, _six_bot),
    "rpenalty": (L - 11, W / 2),
}


class PitchCalibration:
    """כיול של פריים (או של קטע עם מצלמה סטטית)."""

    def __init__(self, image_points: dict[str, tuple[float, float]]):
        """image_points: שם נקודת ייחוס -> (u, v) בפיקסלים. לפחות 4, לא על קו אחד."""
        names = [n for n in image_points if n in PITCH_POINTS]
        if len(names) < 4:
            raise ValueError("צריך לפחות 4 נקודות ייחוס מוכרות")
        src = np.float32([image_points[n] for n in names])
        dst = np.float32([PITCH_POINTS[n] for n in names])
        H, _ = cv2.findHomography(src, dst, cv2.RANSAC if len(names) > 4 else 0, 1.0)
        if H is None:
            raise ValueError("הכיול נכשל – בדוק שהנקודות לא על קו אחד")
        self.H = H
        self.H_inv = np.linalg.inv(H)
        self.points = {n: image_points[n] for n in names}

    def image_to_pitch(self, u: float, v: float) -> tuple[float, float]:
        p = self.H @ np.array([u, v, 1.0])
        return float(p[0] / p[2]), float(p[1] / p[2])

    def pitch_to_image(self, x: float, y: float) -> tuple[float, float]:
        p = self.H_inv @ np.array([x, y, 1.0])
        return float(p[0] / p[2]), float(p[1] / p[2])

    def player_zone(self, bbox: tuple[float, float, float, float], attacking_right: bool = True):
        """
        bbox של שחקן (x1, y1, x2, y2) בפיקסלים. נקודת המגע עם הדשא = אמצע תחתית הריבוע.
        מחזיר (zone, x_m, y_m) או None אם השחקן מחוץ למגרש.
        """
        u = (bbox[0] + bbox[2]) / 2
        v = bbox[3]
        x, y = self.image_to_pitch(u, v)
        if not (-2 <= x <= L + 2 and -2 <= y <= W + 2):
            return None
        # הומוגרפיה בפריים נותנת מיקום במצלמה; ההתאמה לכיוון ההתקפה ב-zone_from_xy
        return zone_from_xy(x, y, attacking_right), x, y

    def reprojection_error(self) -> float:
        """שגיאה ממוצעת במטרים על נקודות הכיול – בדיקת איכות."""
        errs = []
        for n, (u, v) in self.points.items():
            x, y = self.image_to_pitch(u, v)
            px, py = PITCH_POINTS[n]
            errs.append(((x - px) ** 2 + (y - py) ** 2) ** 0.5)
        return float(np.mean(errs))

    def draw_zones(self, frame: np.ndarray) -> np.ndarray:
        """מצייר את 18 האזורים על הפריים – לבדיקה ויזואלית של הכיול."""
        from .zones import COL_EDGES, ROW_EDGES, ALL_ZONES, zone_center
        out = frame.copy()
        for x in COL_EDGES:
            pts = [self.pitch_to_image(x, y) for y in np.linspace(0, W, 30)]
            cv2.polylines(out, [np.int32(pts)], False, (0, 255, 255), 2, cv2.LINE_AA)
        for y in ROW_EDGES:
            pts = [self.pitch_to_image(x, y) for x in np.linspace(0, L, 60)]
            cv2.polylines(out, [np.int32(pts)], False, (0, 255, 255), 2, cv2.LINE_AA)
        h, w = out.shape[:2]
        for z in ALL_ZONES:
            u, v = self.pitch_to_image(*zone_center(z))
            if 0 <= u < w and 0 <= v < h:
                cv2.putText(out, str(z), (int(u) - 14, int(v) + 12), cv2.FONT_HERSHEY_DUPLEX,
                            1.1, (0, 0, 0), 5, cv2.LINE_AA)
                cv2.putText(out, str(z), (int(u) - 14, int(v) + 12), cv2.FONT_HERSHEY_DUPLEX,
                            1.1, (0, 230, 255), 2, cv2.LINE_AA)
        return out
