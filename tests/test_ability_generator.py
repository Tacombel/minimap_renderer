import json
from types import SimpleNamespace

from renderer_data.generators import abilities


def test_generator_maps_15_11_consumable_types(monkeypatch, tmp_path):
    new_types = (
        ("tacticalBuffGunBoost", 57),
        ("tacticalBuffAuxBoost", 58),
        ("tacticalBuffHeal", 59),
        ("auxTorpBooster", 65),
        ("tacticalBuffHealConsumableReload", 66),
    )
    ability_data = []
    ability_slots = {}
    expected = {}

    for index, (consumable_type, type_id) in enumerate(new_types):
        ability_name = f"TEST_ABILITY_{index}"
        subtype = "Default"
        ability_data.append(
            SimpleNamespace(
                id=1000 + index,
                index=ability_name,
                name=ability_name,
                **{
                    subtype: SimpleNamespace(
                        consumableType=consumable_type,
                        workTime=30.0,
                    )
                },
            )
        )
        ability_slots[f"AbilitySlot{index}"] = SimpleNamespace(
            abils=[(ability_name, subtype)]
        )
        expected[str(type_id)] = ability_name

    ship = SimpleNamespace(
        id=42,
        ShipAbilities=SimpleNamespace(**ability_slots),
    )
    game_params = {"Ship": [ship], "Ability": ability_data}

    monkeypatch.chdir(tmp_path)
    (tmp_path / "generated").mkdir()
    monkeypatch.setattr(abilities, "get_data", lambda kind: game_params[kind])

    abilities.create_abilities_data()

    generated = json.loads((tmp_path / "generated/abilities.json").read_text())
    assert generated["42"]["id_to_index"] == expected
