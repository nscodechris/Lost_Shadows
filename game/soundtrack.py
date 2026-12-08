"""Original soundtrack selection. Generated tracks are optional private assets."""
from pathlib import Path

SCENE_TRACKS = {'library': ('library', 'inn'), 'tic_tac_toe': ('challenge', 'basement'), 'cave_entrance': ('cave', 'mountain'), 'cave': ('cave', 'mountain'), 'tree_door': ('root-shrine', 'mountain'), 'lion_door': ('lion-sanctuary', 'mountain'), 'snow_pass': ('snow-pass', 'snow'), 'forest_gate': ('winter-gate', 'forest'), 'forest_depths': ('moonwell', 'forest'), 'castle_approach': ('castle-approach', 'forest')}
BOSS_TRACKS = {'lion_door': 'boss-lion', 'snow_pass': 'boss-frost', 'forest_depths': 'boss-heartwood'}
GENERATED_IDS = frozenset(('intro', 'prologue', 'crossing', 'town', 'item-shop', 'weapon-shop', 'materia-shop', 'inn', 'library', 'sleep', 'wake', 'alley', 'dark-alley', 'round-room', 'basement', 'challenge', 'forest', 'mountain', 'cave', 'root-shrine', 'lion-sanctuary', 'snow', 'snow-pass', 'winter-gate', 'moonwell', 'castle-approach', 'battle', 'boss-lion', 'boss-frost', 'boss-heartwood', 'victory'))

def generated_path(base_dir, track):
    if track not in GENERATED_IDS:
        return None
    path = Path(base_dir) / "private_assets" / "music" / "generated" / (track + ".mp3")
    return path if path.is_file() else None

def select_track(base_dir, scene, phase, scene_track, boss=None):
    if phase == "battle":
        candidate = BOSS_TRACKS.get(boss)
        return candidate if candidate and generated_path(base_dir, candidate) else "battle"
    if phase == "victory":
        return "victory"
    if phase in ("town", "explore"):
        candidate, fallback = SCENE_TRACKS.get(scene, (scene_track, scene_track))
        return candidate if generated_path(base_dir, candidate) else fallback
    return scene_track

def track_version(base_dir, track):
    path = generated_path(base_dir, track)
    if path:
        stat = path.stat()
        return f"{stat.st_mtime_ns:x}-{stat.st_size:x}"
    return "legacy"
