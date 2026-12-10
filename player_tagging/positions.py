"""
מיפוי ברירת מחדל: עמדה -> אזורים שבהם מצפים לראות את השחקן.
primary = אזורי עבודה עיקריים, secondary = אזורים שהוא מגיע אליהם לפעמים.
(הקבוצה תוקפת ימינה; אגף שמאל = שורה עליונה, אגף ימין = שורה תחתונה.)
אפשר לדרוס לכל שחקן בפרופיל האישי שלו.
"""

POSITIONS = {
    "GK":  {"he": "שוער",          "primary": [2],              "secondary": [5]},
    "CB":  {"he": "בלם",           "primary": [2, 5],           "secondary": [8, 1, 3]},
    "RB":  {"he": "מגן ימני",      "primary": [3, 6, 9],        "secondary": [12, 15, 5]},
    "LB":  {"he": "מגן שמאלי",     "primary": [1, 4, 7],        "secondary": [10, 13, 5]},
    "DM":  {"he": "קשר אחורי",     "primary": [5, 8],           "secondary": [11, 4, 6]},
    "CM":  {"he": "קשר מרכזי",     "primary": [8, 11],          "secondary": [5, 14, 7, 9]},
    "AM":  {"he": "קשר התקפי",     "primary": [11, 14],         "secondary": [8, 17, 10, 12]},
    "RW":  {"he": "כנף ימין",      "primary": [12, 15, 18],     "secondary": [14, 9]},
    "LW":  {"he": "כנף שמאל",      "primary": [10, 13, 16],     "secondary": [14, 7]},
    "ST":  {"he": "חלוץ",          "primary": [17, 14, 11],     "secondary": [16, 18]},
}


def default_zones(position: str) -> tuple[list[int], list[int]]:
    p = POSITIONS[position.upper()]
    return list(p["primary"]), list(p["secondary"])
