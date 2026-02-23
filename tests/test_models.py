import pytest
from models import AbilityScores


class TestAbilityModifiers:
    def test_average_score(self):
        a = AbilityScores(strength=10)
        assert a.str_mod() == 0

    def test_high_score(self):
        a = AbilityScores(strength=20)
        assert a.str_mod() == 5

    def test_low_score(self):
        a = AbilityScores(strength=8)
        assert a.str_mod() == -1

    def test_minimum_score(self):
        a = AbilityScores(dexterity=1)
        assert a.dex_mod() == -5

    def test_maximum_score(self):
        a = AbilityScores(constitution=30)
        assert a.con_mod() == 10

    def test_odd_score_rounds_down(self):
        a = AbilityScores(wisdom=15)
        assert a.wis_mod() == 2
        a2 = AbilityScores(wisdom=9)
        assert a2.wis_mod() == -1

    def test_none_score_returns_none(self):
        a = AbilityScores()
        assert a.str_mod() is None
        assert a.dex_mod() is None
        assert a.con_mod() is None
        assert a.int_mod() is None
        assert a.wis_mod() is None
        assert a.cha_mod() is None

    def test_mixed_none_and_set(self):
        a = AbilityScores(strength=18, dexterity=None)
        assert a.str_mod() == 4
        assert a.dex_mod() is None

    def test_all_modifiers(self):
        a = AbilityScores(strength=16, dexterity=14, constitution=12,
                          intelligence=8, wisdom=18, charisma=10)
        assert a.str_mod() == 3
        assert a.dex_mod() == 2
        assert a.con_mod() == 1
        assert a.int_mod() == -1
        assert a.wis_mod() == 4
        assert a.cha_mod() == 0