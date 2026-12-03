from anthropic.types import Usage

from costs import RepetitionDetector, UsageLog, call_cost, daily_summary

PRICES = {"m": {"input": 3.0, "output": 15.0, "cache_read": 0.3, "cache_write": 3.75}}


def test_cost_with_cache():
    u = Usage(input_tokens=1_000, output_tokens=500, cache_read_input_tokens=10_000, cache_creation_input_tokens=0)
    assert abs(call_cost("m", u, PRICES) - (1_000 * 3 + 500 * 15 + 10_000 * 0.3) / 1e6) < 1e-12


def test_log_and_cap(tmp_path):
    log = UsageLog(tmp_path / "usage.jsonl", cap_usd=0.02)
    u = Usage(input_tokens=1_000, output_tokens=1_000)
    log.record("t", "m", u, PRICES)
    assert not log.exceeded()
    log.record("t", "m", u, PRICES)
    assert log.exceeded()
    assert list(daily_summary(tmp_path / "usage.jsonl").values())[0] == 0.036


def test_detects_repetition():
    d = RepetitionDetector(3)
    assert not d.repeated("search", {"q": "a"})
    assert not d.repeated("search", {"q": "a"})
    assert d.repeated("search", {"q": "a"})
    assert not d.repeated("search", {"q": "b"})
