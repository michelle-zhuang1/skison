import json
from datetime import date
from pathlib import Path

import pytest
from pydantic import ValidationError

from skison import (
    EpicLocalPass,
    IkonBasePass,
    Location,
    PassType,
    Resort,
    Season,
)


class TestLocation:
    def test_create_location(self):
        loc = Location(city="Vail", state="Colorado", country="USA")
        assert loc.city == "Vail"
        assert loc.state == "Colorado"
        assert loc.country == "USA"

    def test_location_serialization(self):
        loc = Location(city="Whistler", state="British Columbia", country="Canada")
        json_str = loc.model_dump_json()
        parsed = Location.model_validate_json(json_str)
        assert parsed == loc


class TestResort:
    def test_create_unlimited_resort(self):
        resort = Resort(
            name="Breckenridge",
            location=Location(city="Breckenridge", state="Colorado", country="USA"),
            pass_type=PassType.EPIC_LOCAL,
        )
        assert resort.name == "Breckenridge"
        assert resort.is_unlimited is True
        assert resort.max_days is None

    def test_create_limited_resort(self):
        resort = Resort(
            name="Vail",
            location=Location(city="Vail", state="Colorado", country="USA"),
            pass_type=PassType.EPIC_LOCAL,
            max_days=10,
            blackout_dates=[date(2025, 12, 26), date(2025, 12, 27)],
        )
        assert resort.name == "Vail"
        assert resort.is_unlimited is False
        assert resort.max_days == 10
        assert len(resort.blackout_dates) == 2

    def test_resort_serialization(self):
        resort = Resort(
            name="Winter Park",
            location=Location(city="Winter Park", state="Colorado", country="USA"),
            pass_type=PassType.IKON_BASE,
            blackout_dates=[date(2025, 12, 26)],
        )
        json_str = resort.model_dump_json()
        parsed = Resort.model_validate_json(json_str)
        assert parsed.name == resort.name
        assert parsed.pass_type == resort.pass_type


class TestIkonBasePass:
    def test_create_ikon_base_pass(self):
        pass_obj = IkonBasePass(season=Season.Y25_26, resorts=[])
        assert pass_obj.pass_type == PassType.IKON_BASE
        assert pass_obj.season == Season.Y25_26

    def test_ikon_pass_type_frozen(self):
        pass_obj = IkonBasePass(season=Season.Y25_26, resorts=[])
        with pytest.raises(ValidationError):
            pass_obj.pass_type = PassType.EPIC_LOCAL

    def test_load_ikon_json(self):
        json_path = (
            Path(__file__).parent.parent / "src" / "skison" / "data" / "ikon_base_resorts.json"
        )
        with open(json_path) as f:
            data = json.load(f)

        pass_obj = IkonBasePass.model_validate(data)
        assert pass_obj.season == Season.Y25_26
        assert pass_obj.pass_type == PassType.IKON_BASE
        assert len(pass_obj.resorts) > 0


class TestEpicLocalPass:
    def test_create_epic_local_pass(self):
        pass_obj = EpicLocalPass(season=Season.Y25_26, resorts=[])
        assert pass_obj.pass_type == PassType.EPIC_LOCAL
        assert pass_obj.season == Season.Y25_26

    def test_epic_pass_type_frozen(self):
        pass_obj = EpicLocalPass(season=Season.Y25_26, resorts=[])
        with pytest.raises(ValidationError):
            pass_obj.pass_type = PassType.IKON_BASE

    def test_load_epic_json(self):
        json_path = (
            Path(__file__).parent.parent / "src" / "skison" / "data" / "epic_local_resorts.json"
        )
        with open(json_path) as f:
            data = json.load(f)

        pass_obj = EpicLocalPass.model_validate(data)
        assert pass_obj.season == Season.Y25_26
        assert pass_obj.pass_type == PassType.EPIC_LOCAL
        assert len(pass_obj.resorts) > 0


class TestSeason:
    def test_season_values(self):
        assert Season.Y24_25 == "24/25"
        assert Season.Y25_26 == "25/26"


class TestPassType:
    def test_pass_type_values(self):
        assert PassType.IKON_BASE == "ikon_base"
        assert PassType.EPIC_LOCAL == "epic_local"
