from pathlib import Path

from huyou_ip_studio.illo import SKILL_DIR, find_skill_dir


def test_skill_dir_is_repo_root():
    root = find_skill_dir()
    assert (root / "SKILL.md").exists()
    assert (root / "characters").is_dir()
    assert (root / "food-mascots").is_dir()
    assert SKILL_DIR == root


def test_character_library_has_31_roles():
    root = Path(SKILL_DIR)
    chars = [p for p in (root / "characters").iterdir() if p.is_dir()]
    food = [p for p in (root / "food-mascots").iterdir() if p.is_dir()]
    assert len(chars) == 15
    assert len(food) == 16
