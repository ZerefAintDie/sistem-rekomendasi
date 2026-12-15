"""Fictional display names: unique, stable, and never applied to toy letters."""
from app import aliases


def test_word_lists_have_no_duplicates():
    for words in (aliases.NOUNS, aliases.ADJECTIVES, aliases.PHRASES, aliases.FIRST_NAMES, aliases.LAST_NAMES):
        assert len(words) == len(set(words))


def test_full_catalog_and_user_list_get_unique_names():
    a = aliases.build_aliases(range(1, 50_001), range(10_000), seed=2025)
    assert len(set(a.tracks.values())) == 50_000
    assert len(set(a.users.values())) == 10_000


def test_names_are_deterministic_and_seed_dependent():
    a = aliases.build_aliases([1, 2, 3], [7, 8], seed=2025)
    b = aliases.build_aliases([3, 2, 1], [8, 7], seed=2025)
    c = aliases.build_aliases([1, 2, 3], [7, 8], seed=1)
    assert a.tracks == b.tracks and a.users == b.users
    assert a.tracks != c.tracks


def test_lookup_handles_strings_unknown_ids_and_toy_letters():
    a = aliases.build_aliases([13001], [422], seed=0)
    assert a.track("13001") == a.track(13001) != ""
    assert a.user(422) != ""
    assert a.track(99) == "" and a.track("A") == "" and a.user(None) == ""
    assert not aliases.Aliases().enabled and a.enabled
