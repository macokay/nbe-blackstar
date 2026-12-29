import importlib.util
import os

import pytest

_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "custom_components",
    "nbe_blackstar",
    "hopper.py",
)
_spec = importlib.util.spec_from_file_location("hopper", _PATH)
hopper = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hopper)
Hopper = hopper.Hopper


def _two_cycles():
    # the 2026 dry runs: 144 kg refilled after each empty alarm, counter rise 192.4 and 196.9
    h = Hopper()
    # the 30 Oct no-fuel alarm anchors the first cycle, then 144 kg refilled
    h.update(46715.3, alarm=True, now=0)
    h.refill(144, counter=46715.3, now=1)
    h.update(46715.3, alarm=False, now=2)  # burner back in start-up/burning
    h.update(46907.7, alarm=True, now=3)
    h.refill(144, counter=46907.7, now=4)
    h.update(46907.7, alarm=False, now=5)
    h.update(47104.6, alarm=True, now=6)
    return h


def test_learns_counter_factor_from_dry_runs():
    h = _two_cycles()
    assert h.factor_samples == pytest.approx([192.4 / 144, 196.9 / 144])
    assert 1.33 <= h.factor <= 1.37


def test_alarm_empties_the_silo_estimate():
    h = _two_cycles()
    assert h.level_kg == 0
    assert h.low() is True


def test_level_falls_with_counter_rise():
    h = Hopper()
    h.refill(144, counter=1000.0, now=0)
    h.update(1050.0, alarm=False, now=1)
    assert h.level_kg == pytest.approx(144 - 50 / hopper.DEFAULT_FACTOR)


def test_counter_reset_does_not_raise_level():
    h = Hopper()
    h.refill(100, counter=1000.0, now=0)
    h.update(900.0, alarm=False, now=1)
    assert h.level_kg == pytest.approx(100)


def test_ignition_failure_right_after_refill_is_not_empty():
    h = Hopper()
    h.refill(144, counter=5000.0, now=0)
    h.update(5001.0, alarm=True, now=1)
    assert h.level_kg == pytest.approx(144 - 1 / hopper.DEFAULT_FACTOR)
    assert h.factor_samples == []


def test_alarm_only_counts_once_while_it_lasts():
    h = _two_cycles()
    before = list(h.factor_samples)
    h.update(47104.6, alarm=True, now=5)
    h.update(47104.6, alarm=True, now=6)
    assert h.factor_samples == before


def test_capacity_caps_the_estimate():
    h = Hopper(capacity_kg=150)
    h.refill(144, counter=0.0, now=0)
    h.refill(144, counter=0.0, now=1)
    assert h.level_kg == 150


def test_factor_override_wins_over_learned_value():
    h = _two_cycles()
    h.factor_override = 1.0
    assert h.factor == 1.0


def test_days_left_uses_recent_burn_rate():
    h = Hopper()
    h.refill(100, counter=0.0, now=0)
    # 16 kg/day in silo terms = 16 * 1.35 counter units per day
    for hour in range(0, 25):
        now = hour * 3600
        h.update(hour * 16 * 1.35 / 24, alarm=False, now=now)
    assert h.days_left() == pytest.approx((100 - 16) / 16, rel=0.05)


def test_safety_margin_shortens_days_left_but_not_the_level():
    plain, careful = Hopper(), Hopper(margin_kg=12)
    for h in (plain, careful):
        h.refill(100, counter=0.0, now=0)
        h.update(10 * hopper.DEFAULT_FACTOR, alarm=False, now=86400)
    assert careful.level_kg == pytest.approx(plain.level_kg)
    assert plain.days_left() == pytest.approx(9.0)
    assert careful.days_left() == pytest.approx(7.8)


def test_silo_at_the_safety_margin_is_low():
    h = Hopper(margin_kg=12)
    h.set_level(12, counter=0.0, now=0)
    assert h.low() is True
    h.set_level(13, counter=0.0, now=1)
    assert h.low() is False


def test_days_left_needs_six_hours_of_data():
    h = Hopper()
    h.refill(100, counter=0.0, now=0)
    h.update(10.0, alarm=False, now=3600)
    assert h.days_left() is None


def test_low_triggers_under_two_days():
    h = Hopper()
    h.refill(30, counter=0.0, now=0)
    for hour in range(0, 25):
        h.update(hour * 16 * 1.35 / 24, alarm=False, now=hour * 3600)
    assert h.low() is True


def test_low_is_unknown_without_a_level():
    assert Hopper().low() is None


def test_set_level_for_calibration():
    h = Hopper()
    h.set_level(132.7, counter=47120.0, now=0)
    assert h.level_kg == pytest.approx(132.7)
    h.update(47120.0 + 1.35 * 10, alarm=False, now=1)
    assert h.level_kg == pytest.approx(122.7)


def test_round_trip_keeps_state():
    h = _two_cycles()
    again = Hopper(h.to_dict())
    assert again.factor_samples == h.factor_samples
    assert again.level_kg == h.level_kg
    assert again.counter_at_empty == h.counter_at_empty
    assert again.in_alarm is True


def test_bad_stored_values_are_ignored():
    h = Hopper({"level_kg": "nan", "counter_last": None, "samples": []})
    assert h.level_kg is None
    assert h.counter_last is None


def test_refill_without_counter_is_refused():
    with pytest.raises(ValueError):
        Hopper().refill(144, counter=None, now=0)


def test_partly_burned_silo_at_alarm_gives_no_factor_sample():
    # 144 kg, 70 % burned (about 100 kg = 135 counter units) before a no-fuel alarm
    h = Hopper()
    h.update(0.0, alarm=True, now=0)
    h.refill(144, counter=0.0, now=1)
    h.update(0.0, alarm=False, now=2)
    h.update(135.0, alarm=True, now=3)
    assert h.factor_samples == []
    assert h.level_kg == 0


def test_double_entered_refill_is_rejected_as_a_factor_sample():
    h = Hopper()
    h.update(0.0, alarm=True, now=0)
    h.refill(144, counter=0.0, now=1)
    h.refill(144, counter=0.0, now=2)  # entered twice by mistake
    h.update(0.0, alarm=False, now=3)
    h.update(192.4, alarm=True, now=4)
    assert h.factor_samples == []


def test_update_reports_when_to_save():
    h = Hopper()
    h.update(0.0, alarm=True, now=0)
    h.refill(144, counter=0.0, now=1)
    h.update(0.0, alarm=False, now=2)
    assert h.update(192.4, alarm=True, now=3) is True  # empty alarm: save now
    assert h.update(192.4, alarm=False, now=4) is False
    assert h.update(192.4, alarm=False, now=700) is False  # periodic sample is not an event


def test_ignition_failure_is_not_a_save_event():
    h = Hopper()
    h.refill(144, counter=5000.0, now=0)
    assert h.update(5001.0, alarm=True, now=1) is False


def test_wrong_factor_does_not_lock_out_learning():
    # true factor 1.20 while the default is 1.35: the estimate says 16 kg left at the alarm
    h = Hopper()
    h.update(0.0, alarm=True, now=0)
    h.refill(144, counter=0.0, now=1)
    h.update(0.0, alarm=False, now=2)
    h.update(172.8, alarm=True, now=3)
    assert h.factor_samples == pytest.approx([1.2])


def test_capacity_counts_only_the_kg_that_fit():
    h = Hopper(capacity_kg=150)
    h.refill(144, counter=0.0, now=0)
    h.refill(144, counter=0.0, now=1)
    assert h.level_kg == 150
    assert h.kg_since_empty == pytest.approx(150)
