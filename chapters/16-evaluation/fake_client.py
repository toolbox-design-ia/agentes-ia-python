"""Fake Anthropic client for tests: returns scripted responses built with real SDK objects (chapter 16)."""
from anthropic.types import Message, TextBlock, ToolUseBlock, Usage


def msg(content, stop):
    return Message(id="msg_x", type="message", role="assistant", model="fake",
                   content=content, stop_reason=stop, stop_sequence=None,
                   usage=Usage(input_tokens=100, output_tokens=20))


class FakeMessages:
    def __init__(self, script):
        self.script = list(script)
        self.calls = []

    def create(self, **kw):
        self.calls.append(kw)
        return self.script.pop(0)


class FakeClient:
    def __init__(self, script):
        self.messages = FakeMessages(script)


def tool(name, inp, id="toolu_1"):
    return ToolUseBlock(type="tool_use", id=id, name=name, input=inp)


def text(t):
    return TextBlock(type="text", text=t)
