"""
פרופיל שחקן + ניקוד מועמדים.

הרעיון: בכל פריים יש כמה שחקנים מזוהים. לכל אחד אנחנו יודעים (בשלבים הבאים)
באיזה אזור הוא עומד, ואולי גם מספר חולצה שה-AI קרא בביטחון מסוים.
הפונקציה score_candidate מחזירה עד כמה סביר שזה השחקן שלנו.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path

from .positions import default_zones, POSITIONS
from .zones import ALL_ZONES, zone_distance, mirror_zone

# משקלים - יכויילו בהמשך מנתונים אמיתיים
W_PRIMARY = 1.0
W_SECONDARY = 0.6
W_ADJACENT = 0.25
W_OTHER = 0.05


@dataclass
class PlayerProfile:
    name: str
    shirt_number: int
    position: str
    team: str = "מכבי יפו"
    primary_zones: list[int] = field(default_factory=list)
    secondary_zones: list[int] = field(default_factory=list)
    shirt_color: str = ""          # לשלב זיהוי הקבוצה (צבע חולצה)
    sportsbase_id: str = ""        # מזהה השחקן בספורט בייס, אם יש
    notes: str = ""

    def __post_init__(self):
        self.position = self.position.upper()
        if self.position not in POSITIONS:
            raise ValueError(f"unknown position {self.position}; use one of {list(POSITIONS)}")
        if not self.primary_zones and not self.secondary_zones:
            self.primary_zones, self.secondary_zones = default_zones(self.position)
        for z in self.primary_zones + self.secondary_zones:
            if z not in ALL_ZONES:
                raise ValueError(f"bad zone {z}")
        self.secondary_zones = [z for z in self.secondary_zones if z not in self.primary_zones]

    # ---- זונות ----
    def zone_prior(self, zone: int) -> float:
        """כמה צפוי לראות את השחקן באזור הזה (0..1)."""
        if zone in self.primary_zones:
            return W_PRIMARY
        if zone in self.secondary_zones:
            return W_SECONDARY
        known = self.primary_zones + self.secondary_zones
        if any(zone_distance(zone, k) == 1 for k in known):
            return W_ADJACENT
        return W_OTHER

    def zone_map(self) -> dict[int, float]:
        return {z: self.zone_prior(z) for z in ALL_ZONES}

    # ---- שמירה / טעינה ----
    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "PlayerProfile":
        keys = cls.__dataclass_fields__.keys()
        return cls(**{k: v for k, v in d.items() if k in keys})


def score_candidate(profile: PlayerProfile, zone: int, attacking_right: bool = True,
                    read_number: int | None = None, number_conf: float = 0.0) -> float:
    """
    ניקוד 0..1 שמועמד בפריים הוא השחקן שלנו.
    zone: האזור שבו המועמד עומד *כפי שנראה במצלמה* (עמודה 1 = שמאל המסך).
    attacking_right: האם הקבוצה שלנו תוקפת ימינה בקטע הזה (מתהפך בחצי השני).
    read_number / number_conf: מספר חולצה שה-AI קרא, וביטחון 0..1.
    """
    tactical_zone = zone if attacking_right else mirror_zone(zone)
    z = profile.zone_prior(tactical_zone)

    if read_number is None or number_conf <= 0:
        return z
    number_conf = min(max(number_conf, 0.0), 1.0)
    if read_number == profile.shirt_number:
        # מספר נכון = ראיה חזקה; האזור רק מחזק
        return number_conf * (0.8 + 0.2 * z) + (1 - number_conf) * z
    # מספר אחר שנקרא בביטחון כמעט פוסל
    return (1 - number_conf) * z * 0.5 + number_conf * 0.0


def rank_candidates(profile: PlayerProfile, candidates: list[dict], attacking_right: bool = True):
    """
    candidates: [{"id": ..., "zone": 14, "number": 9, "number_conf": 0.7}, ...]
    מחזיר את הרשימה ממוינת מהסביר לפחות, עם שדה score.
    """
    out = []
    for c in candidates:
        s = score_candidate(profile, c["zone"], attacking_right,
                            c.get("number"), c.get("number_conf", 0.0))
        out.append({**c, "score": round(s, 3)})
    return sorted(out, key=lambda c: c["score"], reverse=True)


def save_squad(players: list[PlayerProfile], path: str | Path) -> None:
    Path(path).write_text(json.dumps({"players": [p.to_dict() for p in players]},
                                     ensure_ascii=False, indent=2), encoding="utf-8")


def load_squad(path: str | Path) -> list[PlayerProfile]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    items = data["players"] if isinstance(data, dict) else data
    return [PlayerProfile.from_dict(d) for d in items]
