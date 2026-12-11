from importlib import import_module

from replay_unpack.clients.wows.helper import get_controller


def test_wows_15_8_0_has_a_controller():
    controller = get_controller("15_8_0")

    assert controller.__class__.__name__ == "BattleController"


def test_wows_15_9_0_supports_new_player_property_mapping():
    controller = get_controller("15_9_0")
    constants = import_module(
        "replay_unpack.clients.wows.versions.15_9_0.constants"
    )

    assert controller.__class__.__name__ == "BattleController"
    assert constants.id_property_map[33] == "shipFrags"
    assert constants.id_property_map[34] == "shipId"
    assert constants.id_property_map_bots[23] == "shipFrags"


def test_wows_15_11_0_has_a_controller():
    controller = get_controller("15_11_0")

    assert controller.__class__.__name__ == "BattleController"


def test_wows_15_11_0_decodes_player_info_with_current_property_indexes():
    player_info = import_module(
        "replay_unpack.clients.wows.versions.15_11_0.players_info"
    )
    players = player_info.PlayersInfo()

    players.create_or_update_players(
        [[(12, 42), (18, 1)]], player_info.PlayerType.PLAYER
    )

    assert players.get_info()[42] == {
        "id": 42,
        "isConnected": 1,
        "playerType": player_info.PlayerType.PLAYER,
    }


def test_wows_15_11_0_decodes_bot_info_with_current_property_indexes():
    player_info = import_module(
        "replay_unpack.clients.wows.versions.15_11_0.players_info"
    )
    players = player_info.PlayersInfo()

    players.create_or_update_players(
        [[(11, 84), (20, "bot")]], player_info.PlayerType.BOT
    )

    assert players.get_info()[84] == {
        "id": 84,
        "name": "bot",
        "playerType": player_info.PlayerType.BOT,
    }


def test_wows_15_11_0_parses_modernization_slot_records():
    import struct
    from types import SimpleNamespace

    from renderer.data import PlayerInfo

    controller_module = import_module(
        "replay_unpack.clients.wows.versions.15_11_0.battle_controller"
    )
    controller = controller_module.BattleController.__new__(
        controller_module.BattleController
    )
    controller._vehicle_to_id = {7: 42}
    controller._dict_info = {
        42: PlayerInfo(
            account_db_id=1,
            id=42,
            clan_color=0,
            clan_id=0,
            clan_tag="",
            max_health=1000,
            name="Captain",
            realm="eu",
            ship_id=7,
            team_id=1,
            is_bot=False,
            ship_params_id=900,
            relation=0,
            hull=None,
            abilities=(),
            modernization=(),
            ship_components={},
        )
    }

    config = bytearray(struct.pack("<4I", 1, 900, 84, 15))
    config.extend(struct.pack("<15I", 1, *([0] * 14)))
    config.extend(struct.pack("<2I", 0, 6))
    slots = (
        (100, (1, 2)),
        (101, (3,)),
        (102, (4,)),
        (103, (5,)),
        (104, (6,)),
        (105, (7,)),
    )
    for modernization, available in slots:
        config.extend(struct.pack("<2I", modernization, len(available)))
        config.extend(struct.pack("<" + "I" * len(available), *available))
    config.extend(struct.pack("<I", 2))
    config.extend(struct.pack("<2I", 201, 202))
    config.extend(struct.pack("<3I", 0, 1, 77))
    config.extend(struct.pack("<4I", 88, 0, 2, 301))
    config.extend(struct.pack("<I", 302))

    controller._modernization(SimpleNamespace(id=7), bytes(config))

    updated = controller._dict_info[42]
    assert updated.modernization == (100, 101, 102, 103, 104, 105)
    assert updated.abilities == (301, 302)
    assert updated.units.hull == 1
    assert updated.signals == (201, 202)


def test_wows_15_11_0_resources_include_ship_used_by_supplied_replay():
    from renderer.resman import ResourceManager

    ships = ResourceManager("15_11_0").load_json("ships.json")

    assert ships[3540989136]["index"] == "PZSB719"


def test_wows_15_11_0_resources_include_pvsd010_health_bar_assets():
    from renderer.resman import ResourceManager

    resources = ResourceManager("15_11_0")
    for filename in (
        "PVSD010_h.png",
        "PVSD010_h_bg.png",
        "PVSD010_h_bgdead.png",
    ):
        image = resources.load_image(filename, path="ship_bars")
        assert image.width > 0 and image.height > 0


def test_58_ridge_new_map_has_manifest_and_assets():
    from importlib.resources import files

    from renderer.resman import ResourceManager

    manifest = ResourceManager("15_9_0").load_json("manifest.json", "spaces")
    assert manifest["58_RidgeNew"] == [760, 1600, 0.475]

    map_resources = files("maps.spaces.58_RidgeNew")
    assert map_resources.joinpath("minimap.png").is_file()
    assert map_resources.joinpath("minimap_water.png").is_file()

    renderer_resources = files("renderer.resources.spaces.58_RidgeNew")
    assert renderer_resources.joinpath("minimap.png").is_file()
    assert renderer_resources.joinpath("minimap_water.png").is_file()
