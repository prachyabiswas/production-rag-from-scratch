import pytest

from legalrag.private.sizing import (EXAMPLE, LOADS, SPEED, Model, chance_to_wait, kib_per_token, memory, places,
                                     running, seconds, seconds_last)


def test_memory_of_the_worked_example():
    need = memory(EXAMPLE, LOADS, other_gib=11.0)
    assert need["context of all requests"] == 10.0                # (6 x 16384 + 2 x 32768) x 64 KiB
    assert need["total"] == pytest.approx(50.9, abs=0.05)


def test_context_memory_from_the_shape_of_a_model():
    assert kib_per_token(layers=32, kv_heads=8, head_size=128) == 128
    small = Model("8B, 4-bit", files_gib=5, kib_per_token=128)
    assert places(small, 8_000, free_gib=17) == 17 and places(small, 4_000, free_gib=17) == 34


def test_waiting_times_of_the_worked_example():
    assert seconds(SPEED, 8_000, 450) == pytest.approx(15.9, abs=0.05)
    assert seconds_last(SPEED, 8_000, 450, 6) == pytest.approx(29.2, abs=0.05)


def test_more_places_or_longer_pauses_mean_less_waiting():
    assert chance_to_wait(18, 60, 29, 6) > chance_to_wait(18, 180, 29, 6) > chance_to_wait(18, 180, 29, 8)
    assert chance_to_wait(6, 60, 29, 6) == 0                      # six people can never fill more than six places
    assert running(18, 180, 29, 6) == pytest.approx(2.5, abs=0.1)
