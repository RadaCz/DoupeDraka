"""ScenePackage exposes engine capability facts for DM honesty."""

from app.director.scene_package import build_scene_package
from app.engine.models import CharacterState


def test_scene_package_capabilities_include_channel_and_darkvision():
    cleric = CharacterState(
        id="cap-test",
        owner_id=1,
        name="Heloise",
        race="elf",
        character_class="cleric",
        level=2,
        location="The Forgotten Crypt",
        channel_divinity_available=True,
        divine_domain="life",
        known_spells=["Sacred Flame", "Guidance", "Spare the Dying"],
        prepared_spells=["Bless", "Cure Wounds"],
    )
    pkg = build_scene_package(cleric)
    assert pkg is not None
    caps = pkg["capabilities"]
    assert caps["character_class"] == "cleric"
    assert caps["class_features"]["channel_divinity_available"] is True
    assert caps["race_features"]["darkvision_ft"] == 60
    assert "Sacred Flame" in caps["known_spells"]
    assert any(row["feature_id"] == "channel_divinity" for row in caps["exhaustible_feature_resources"])
