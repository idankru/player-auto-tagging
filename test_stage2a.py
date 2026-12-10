"""בדיקה סינתטית: מצלמת שידור מדומה, מכיילים מ-4..6 נקודות ובודקים שהאזורים נכונים."""
import numpy as np
import cv2
from player_tagging.homography import PitchCalibration, PITCH_POINTS

# מצלמה מדומה: מטריצה ידועה מהמגרש לתמונה 1280x720 (מבט מהיציע על החצי הימני)
H_true = np.array([[14.0, -3.0, -400.0],
                   [0.0, 4.0, 180.0],
                   [0.0, -0.004, 1.0]])
def project(x, y):
    p = H_true @ np.array([x, y, 1.0]); return p[0] / p[2], p[1] / p[2]

names = ["half_top", "center", "rbox_top_edge", "rbox_bot_edge", "rpenalty", "circle_bottom"]
cal = PitchCalibration({n: project(*PITCH_POINTS[n]) for n in names})
assert cal.reprojection_error() < 0.05, cal.reprojection_error()

# שחקן שעומד ב-(100, 34) -> אזור 17
u, v = project(100, 34)
zone, x, y = cal.player_zone((u - 15, v - 80, u + 15, v))
assert zone == 17, zone
# בחצי השני (תוקפים שמאלה) אותה נקודה במסך היא אזור 2 שלנו
assert cal.player_zone((u - 15, v - 80, u + 15, v), attacking_right=False)[0] == 2

# תמונה לבדיקה ויזואלית
frame = np.full((720, 1280, 3), (40, 120, 40), np.uint8)
cv2.imwrite("stage2a_check.png", cal.draw_zones(frame))
print("stage 2a tests passed, reprojection error:", round(cal.reprojection_error(), 4), "m")
