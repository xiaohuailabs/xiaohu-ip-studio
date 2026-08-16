from pathlib import Path

from huyou_ip_studio import lovart
from huyou_ip_studio.lovart import AgentSkill, AgentSkillError


def test_lovart_is_imported_from_this_repo():
    root = Path(__file__).resolve().parents[1]
    vendor = root / "src" / "huyou_ip_studio" / "lovart" / "agent_skill.py"
    assert vendor.exists()
    assert Path(lovart.agent_skill.__file__).resolve() == vendor.resolve()


def test_agent_skill_exports():
    assert callable(AgentSkill)
    assert issubclass(AgentSkillError, Exception)
