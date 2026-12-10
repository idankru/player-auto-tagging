from player_tagging import *
from player_tagging.zones import zone_col_row

# מספור תואם לתמונה
assert zone_from_xy(5, 5) == 1
assert zone_from_xy(5, 34) == 2
assert zone_from_xy(5, 60) == 3
assert zone_from_xy(100, 34) == 17
assert zone_from_xy(100, 60) == 18
assert zone_from_xy(50, 34) == 8 and zone_from_xy(55, 34) == 11
# היפוך חצי שני
assert mirror_zone(17) == 2 and mirror_zone(1) == 18
assert zone_from_xy(5, 34, attacking_right=False) == 17
assert sorted(zone_neighbors(1)) == [2, 4, 5]

st = PlayerProfile("חלוץ לדוגמה", 9, "ST")
assert st.primary_zones == [17, 14, 11]
cands = [
    {"id": "A", "zone": 17},
    {"id": "B", "zone": 5},
    {"id": "C", "zone": 14, "number": 4, "number_conf": 0.9},
    {"id": "D", "zone": 8, "number": 9, "number_conf": 0.8},
]
r = rank_candidates(st, cands)
print(r)
assert r[0]["id"] in ("A", "D") and r[-1]["id"] in ("B", "C")
# בחצי השני החלוץ נראה בצד שמאל של המסך (אזור 2)
assert score_candidate(st, 2, attacking_right=False) == 1.0

save_squad([st], "/tmp/squad.json")
assert load_squad("/tmp/squad.json")[0].shirt_number == 9
print("all stage-1 tests passed")
