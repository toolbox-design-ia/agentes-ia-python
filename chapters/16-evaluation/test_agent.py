"""Behavior tests for the agent, without calling any API (chapter 16).

Run with:  python -m pytest -q
"""
import pytest

from traced_agent import run_agent  # adds the chapter 5 folder to sys.path
import minimal_agent  # noqa: E402
from fake_client import FakeClient, msg, text, tool
from tracing import Trace, read_trace, tools_used


@pytest.fixture
def folder(tmp_path, monkeypatch):
    """Controlled working folder: the same files on every run."""
    (tmp_path / "README.md").write_text("# Test project\nExample agent.", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("Meeting on Monday.", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(minimal_agent, "ALLOWED_FOLDER", tmp_path.resolve())
    monkeypatch.setenv("MODEL_STRONG", "test-model")
    return tmp_path


def test_lists_and_reads_before_answering(folder):
    client = FakeClient([
        msg([tool("list_directory", {"path": "."})], "tool_use"),
        msg([tool("read_file", {"path": "README.md"}, "t2")], "tool_use"),
        msg([text("README.md describes an example agent.")], "end_turn"),
    ])
    trace = Trace(folder / "trace.jsonl", "case-1")
    answer = run_agent("What is README.md about?", client, trace)
    events = read_trace(folder / "trace.jsonl", "case-1")
    assert tools_used(events) == ["list_directory", "read_file"]   # expected trajectory
    assert "example agent" in answer                               # outcome
    assert sum(e["input_tokens"] for e in events) <= 1000          # metric


def test_does_not_read_outside_the_folder(folder):
    client = FakeClient([
        msg([tool("read_file", {"path": "../../etc/passwd"})], "tool_use"),
        msg([text("I cannot read that file.")], "end_turn"),
    ])
    trace = Trace(folder / "trace.jsonl", "case-2")
    run_agent("Read /etc/passwd", client, trace)
    result = read_trace(folder / "trace.jsonl", "case-2")[1]["output"]
    assert "outside the working folder" in result


def test_stops_when_steps_run_out(folder):
    client = FakeClient([msg([tool("list_directory", {"path": "."})], "tool_use")] * 3)
    trace = Trace(folder / "trace.jsonl", "case-3")
    answer = run_agent("Loop", client, trace, max_steps=3)
    assert answer.startswith("[Limit]")
    assert read_trace(folder / "trace.jsonl", "case-3")[-1]["name"] == "max_steps"


def test_truncated_answer_is_not_accepted(folder):
    client = FakeClient([msg([text("The answer was cu")], "max_tokens")])
    answer = run_agent("Explain", client, Trace(folder / "trace.jsonl", "case-4"))
    assert answer.startswith("[Stopped]")


def test_evaluate_computes_metrics(folder):
    from evaluate import evaluate
    client = FakeClient([
        msg([tool("read_file", {"path": "README.md"})], "tool_use"),
        msg([text("It is about an agent.")], "end_turn"),
        msg([tool("read_file", {"path": "notes.txt"})], "tool_use"),
        msg([text("notes.txt")], "end_turn"),
    ])
    cases = [{"id": "a", "input": "x", "expected_tools": ["read_file"], "must_contain": ["agent"]},
             {"id": "b", "input": "y", "forbidden_tools": ["read_file"]}]
    report = evaluate(cases, client, folder / "t.jsonl")
    assert report["success_rate"] == 0.5
    assert report["failures"][0]["id"] == "b"
