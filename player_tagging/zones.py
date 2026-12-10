"""
מודל 18 האזורים של המגרש (לפי התמונה של עידן).

מוסכמה: הקבוצה שלנו תוקפת משמאל לימין.
  - עמודות 1..6 משמאל (השער שלנו) לימין (שער היריב), כל עמודה 17.5 מ'.
  - שורות 1..3 מלמעלה למטה. השורה האמצעית ברוחב הרחבה (40.32 מ').
  - כשתוקפים ימינה, האגף השמאלי שלנו הוא השורה העליונה (1,4,7,...)
    והאגף הימני הוא השורה התחתונה (3,6,9,...).

    1   4   7 | 10  13  16
    2   5   8 | 11  14  17     <- שער היריב בצד של 17
    3   6   9 | 12  15  18

מספר אזור = (עמודה-1)*3 + שורה.
בחצי השני הקבוצה מחליפה צד -> אזור z נראה במצלמה כ-19-z (mirror_zone).
"""
from __future__ import annotations

PITCH_LENGTH = 105.0
PITCH_WIDTH = 68.0
BOX_WIDTH = 40.32
COLS = 6
ROWS = 3
ALL_ZONES = tuple(range(1, COLS * ROWS + 1))

_side = (PITCH_WIDTH - BOX_WIDTH) / 2
COL_EDGES = tuple(i * PITCH_LENGTH / COLS for i in range(COLS + 1))
ROW_EDGES = (0.0, _side, _side + BOX_WIDTH, PITCH_WIDTH)

THIRDS = {
    "defensive": (1, 2, 3, 4, 5, 6),
    "middle": (7, 8, 9, 10, 11, 12),
    "attacking": (13, 14, 15, 16, 17, 18),
}
LANES = {
    "left": (1, 4, 7, 10, 13, 16),
    "center": (2, 5, 8, 11, 14, 17),
    "right": (3, 6, 9, 12, 15, 18),
}


def _check(z: int) -> None:
    if z not in ALL_ZONES:
        raise ValueError(f"zone must be 1..18, got {z}")


def zone_col_row(z: int) -> tuple[int, int]:
    _check(z)
    return (z - 1) // ROWS + 1, (z - 1) % ROWS + 1


def zone_from_col_row(col: int, row: int) -> int:
    if not (1 <= col <= COLS and 1 <= row <= ROWS):
        raise ValueError("col 1..6, row 1..3")
    return (col - 1) * ROWS + row


def mirror_zone(z: int) -> int:
    """אותו אזור טקטי כשהקבוצה תוקפת לכיוון ההפוך (חצי שני)."""
    _check(z)
    return 19 - z


def zone_from_xy(x: float, y: float, attacking_right: bool = True) -> int:
    """
    x: 0..105 מטר לאורך המגרש (משמאל לימין במצלמה)
    y: 0..68 מטר לרוחב (מלמעלה למטה במצלמה)
    attacking_right: האם הקבוצה שלנו תוקפת ימינה במצלמה בקטע הזה.
    מחזיר את האזור הטקטי (תמיד ביחס לכיוון ההתקפה שלנו).
    """
    x = min(max(x, 0.0), PITCH_LENGTH - 1e-9)
    y = min(max(y, 0.0), PITCH_WIDTH - 1e-9)
    col = int(x // (PITCH_LENGTH / COLS)) + 1
    row = 1 if y < ROW_EDGES[1] else (2 if y < ROW_EDGES[2] else 3)
    z = zone_from_col_row(col, row)
    return z if attacking_right else mirror_zone(z)


def zone_bounds(z: int) -> tuple[float, float, float, float]:
    """(x0, y0, x1, y1) במטרים, במוסכמת התקפה ימינה."""
    c, r = zone_col_row(z)
    return COL_EDGES[c - 1], ROW_EDGES[r - 1], COL_EDGES[c], ROW_EDGES[r]


def zone_center(z: int) -> tuple[float, float]:
    x0, y0, x1, y1 = zone_bounds(z)
    return (x0 + x1) / 2, (y0 + y1) / 2


def zone_distance(a: int, b: int) -> int:
    """מרחק ברשת (כמה 'קפיצות' אזור, כולל אלכסון)."""
    ca, ra = zone_col_row(a)
    cb, rb = zone_col_row(b)
    return max(abs(ca - cb), abs(ra - rb))


def zone_neighbors(z: int) -> list[int]:
    return [o for o in ALL_ZONES if o != z and zone_distance(z, o) == 1]
