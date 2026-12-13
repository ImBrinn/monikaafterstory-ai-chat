# -*- coding: utf-8 -*-
"""Unit tests for the pure-Python helpers in aichat_core.rpy (Py2.7 + Py3)."""
from __future__ import print_function, unicode_literals

import io
import json
import os
import re
import socket
import sys
import types

import aichat_loader
from minitest import check, eq, contains, not_contains, raises

core = aichat_loader.load_core()

PY2 = sys.version_info[0] == 2
API_KEY = "AIza" "SyD-TEST0123456789abcdefghijklmnop"
DEFAULT_MODEL = "gemini-3.5-flash-lite"
ASTRAL = "\U0001F600"
HEART = "\u2764\ufe0f"


# --------------------------------------------------------------------------
# Shared helpers / fakes
# --------------------------------------------------------------------------

def to_bytes(value):
    if isinstance(value, bytes):
        return value
    return value.encode("utf-8")


def make_history(count, first_role="user"):
    roles = ("user", "model") if first_role == "user" else ("model", "user")
    return [{"role": roles[i % 2], "text": "t{0}".format(i)} for i in range(count)]


def body_for(model=DEFAULT_MODEL, history=None, text="Hello", player="Sam",
             m_name="Monika", level=4, memory=""):
    return core.build_request_body(text, history, player, m_name, level, model, memory)


def system_text(body):
    return body["systemInstruction"]["parts"][0]["text"]


def api_response(payload=None, raw_inner=None, thought=None, finish="STOP", extra_parts=None):
    """Build a generateContent-style 200 body as text."""
    if raw_inner is None:
        if payload is None:
            payload = {"reply": "Hello there.", "expression": "1hua", "happiness": "some"}
        raw_inner = json.dumps(payload)
    parts = []
    if thought is not None:
        parts.append({"thought": True, "text": thought})
    parts.append({"text": raw_inner})
    parts.extend(extra_parts or [])
    candidate = {"content": {"role": "model", "parts": parts}}
    if finish is not None:
        candidate["finishReason"] = finish
    return json.dumps({"candidates": [candidate]})


class FakeResponse(object):
    def __init__(self, status, body):
        self.status = status
        self._body = body

    def read(self):
        return self._body


class FakeConn(object):
    def __init__(self, status=200, body=b"", request_exc=None, response_exc=None, close_exc=None):
        self.status = status
        self.body = body
        self.request_exc = request_exc
        self.response_exc = response_exc
        self.close_exc = close_exc
        self.calls = []
        self.closed = 0

    def request(self, method, path, body, headers):
        self.calls.append((method, path, body, headers))
        if self.request_exc is not None:
            raise self.request_exc

    def getresponse(self):
        if self.response_exc is not None:
            raise self.response_exc
        return FakeResponse(self.status, self.body)

    def close(self):
        self.closed += 1
        if self.close_exc is not None:
            raise self.close_exc


def factory_for(conn):
    calls = []

    def factory(host, timeout):
        calls.append((host, timeout))
        return conn

    factory.calls = calls
    return factory


def raising_factory(exc):
    def factory(host, timeout):
        raise exc

    return factory


def sample_request():
    return core.build_request(API_KEY, DEFAULT_MODEL, body_for())


class SSLError(Exception):
    """Named like ssl.SSLError without importing ssl."""


class SSLSocketError(socket.error):
    pass


# --------------------------------------------------------------------------
# 1. Request construction
# --------------------------------------------------------------------------

def test_normalize_model_id_accepts_and_cleans():
    eq(core.normalize_model_id("gemini-2.5-pro"), "gemini-2.5-pro")
    eq(core.normalize_model_id("models/gemini-3.8-flash"), "gemini-3.8-flash")
    eq(core.normalize_model_id("  Models/GEMINI-3.5-Flash-Lite  "), "gemini-3.5-flash-lite")
    eq(core.normalize_model_id("x" * 80), "x" * 80)


def test_normalize_model_id_rejects_bad_values():
    for bad in ("../evil", "models/../evil", "a b", "", "   ", "models/", None,
                "x" * 81, "-leading", ".dot", "gemini:generate", "gemini/3", "caf\u00e9"):
        eq(core.normalize_model_id(bad), core.DEFAULT_MODEL, repr(bad))
    eq(core.DEFAULT_MODEL, DEFAULT_MODEL)


def test_build_request_endpoint_host_and_key_placement():
    body = body_for()
    req = core.build_request(API_KEY, DEFAULT_MODEL, body)
    eq(req["host"], "generativelanguage.googleapis.com")
    eq(req["path"], "/v1beta/models/gemini-3.5-flash-lite:generateContent")
    eq(req["headers"]["x-goog-api-key"], API_KEY)
    contains(req["headers"]["Content-Type"], "application/json")
    not_contains(req["path"], API_KEY)
    not_contains(req["path"], "?")
    not_contains(req["body"], API_KEY)
    for name, value in req["headers"].items():
        if name != "x-goog-api-key":
            not_contains(value, API_KEY)
    eq(req["secrets"], (API_KEY,))
    eq(req["timeout"], core.REQUEST_TIMEOUT)
    eq(core.build_request(API_KEY, "gemini-2.5-pro", body, timeout=5)["timeout"], 5)
    eq(core.build_request(API_KEY, "gemini-2.5-pro", body)["path"],
       "/v1beta/models/gemini-2.5-pro:generateContent")


def test_request_body_is_valid_json_and_roundtrips_unicode():
    text = "caf\u00e9 \u3053\u3093\u306b\u3061\u306f " + HEART + " " + ASTRAL + " \"quoted\" \\ back\nline"
    req = core.build_request(API_KEY, DEFAULT_MODEL, body_for(text=text, player="Zo\u00eb"))
    check(type(req["body"]) is str, "body must be a native str")
    data = json.loads(req["body"])
    eq(data["contents"][-1]["parts"][0]["text"], text)
    eq(data["contents"][-1]["role"], "user")
    contains(data["systemInstruction"]["parts"][0]["text"], "Zo\u00eb")


def test_generation_config_basics():
    gen = body_for()["generationConfig"]
    eq(gen["responseMimeType"], "application/json")
    check(gen["maxOutputTokens"] >= 1024, "maxOutputTokens too small")
    eq(gen["maxOutputTokens"], core.MAX_OUTPUT_TOKENS)
    check("responseJsonSchema" in gen)


def test_response_schema_shape():
    schema = body_for()["generationConfig"]["responseJsonSchema"]
    eq(schema["type"], "object")
    eq(sorted(schema["required"]), ["expression", "happiness", "reply"])
    props = schema["properties"]
    eq(props["reply"]["type"], "string")
    eq(props["expression"]["enum"], list(core.EXPRESSION_CODES))
    eq(props["happiness"]["enum"], ["none", "some", "a_lot"])
    # Fresh object each call so callers can't corrupt it.
    first = core.response_schema()
    first["properties"]["expression"]["enum"].append("zzz")
    not_contains(core.response_schema()["properties"]["expression"]["enum"], "zzz")


def test_thinking_config_per_model():
    eq(core.thinking_config("gemini-3.5-flash-lite"), {"thinkingLevel": "MINIMAL"})
    eq(core.thinking_config("gemini-3.5-flash-lite-preview"), {"thinkingLevel": "MINIMAL"})
    eq(core.thinking_config("gemini-3.8-flash"), {"thinkingLevel": "LOW"})
    eq(core.thinking_config("gemini-4-carbon"), {"thinkingLevel": "LOW"})
    eq(core.thinking_config("gemini-flash-latest"), {"thinkingLevel": "LOW"})
    eq(core.thinking_config("gemini-2.5-flash-lite"), None)
    eq(core.thinking_config("gemini-2.5-pro"), {"thinkingBudget": 512})
    eq(core.thinking_config("gemini-2.0-flash"), None)
    eq(core.thinking_config("something-else"), None)


def test_generation_config_thinking_key_presence():
    gen = body_for(model="gemini-3.5-flash-lite")["generationConfig"]
    eq(gen["thinkingConfig"], {"thinkingLevel": "MINIMAL"})
    eq(body_for(model="gemini-3.8-flash")["generationConfig"]["thinkingConfig"], {"thinkingLevel": "LOW"})
    eq(body_for(model="gemini-4-carbon")["generationConfig"]["thinkingConfig"], {"thinkingLevel": "LOW"})
    eq(body_for(model="gemini-flash-latest")["generationConfig"]["thinkingConfig"], {"thinkingLevel": "LOW"})
    check("thinkingConfig" not in body_for(model="gemini-2.5-flash-lite")["generationConfig"])
    contains(body_for(model="gemini-2.5-pro")["generationConfig"]["thinkingConfig"], "thinkingBudget")
    check("thinkingConfig" not in core.generation_config("gemini-2.0-flash", core.response_schema()))


def test_build_contents_trims_to_last_turns_and_starts_with_user():
    history = make_history(25)  # t0 user ... t24 user
    contents = core.build_contents(history, "NEW")
    eq(len(history), 25, "history must not be mutated")
    eq(contents[0]["role"], "user")
    eq(contents[0]["parts"][0]["text"], "t6")  # t5 (model) was dropped as the leading turn
    eq(contents[-1], {"role": "user", "parts": [{"text": "NEW"}]})
    eq(len(contents), 20)
    for i in range(len(contents) - 2):
        check(contents[i]["role"] != contents[i + 1]["role"], "roles must alternate at {0}".format(i))
    for item in contents:
        check(item["role"] in ("user", "model"))


def test_build_contents_keeps_exactly_history_turns():
    history = make_history(26)  # ends on model
    contents = core.build_contents(history, "NEW")
    eq(core.HISTORY_TURNS, 20)
    eq(len(contents), core.HISTORY_TURNS + 1)
    eq([c["parts"][0]["text"] for c in contents[:-1]], ["t{0}".format(i) for i in range(6, 26)])
    eq(contents[0]["role"], "user")
    eq(contents[-1]["parts"][0]["text"], "NEW")
    for i in range(len(contents) - 1):
        check(contents[i]["role"] != contents[i + 1]["role"], "roles must alternate at {0}".format(i))


def test_build_contents_edge_cases():
    eq(core.build_contents(None, "hi"), [{"role": "user", "parts": [{"text": "hi"}]}])
    eq(core.build_contents([], "hi"), [{"role": "user", "parts": [{"text": "hi"}]}])
    leading_model = [{"role": "model", "text": "a"}, {"role": "model", "text": "b"}]
    eq(len(core.build_contents(leading_model, "hi")), 1)
    short = make_history(4)
    eq(len(core.build_contents(short, "hi")), 5)
    eq(len(core.build_contents(short, "hi", max_turns=0)), 1)
    contents = core.build_contents(make_history(6), "hi", max_turns=3)
    eq(contents[0]["role"], "user")
    eq(contents[-1]["parts"][0]["text"], "hi")


def test_build_request_body_only_sends_recent_history():
    body = body_for(history=make_history(26), text="LAST")
    eq(len(body["contents"]), 21)
    eq(body["contents"][-1]["parts"][0]["text"], "LAST")
    eq(body["contents"][0]["role"], "user")


def test_system_instruction_names_and_rules():
    text = system_text(body_for(player="Sam", m_name="Monika"))
    contains(text, "Sam")
    contains(text, "Sam calls you Monika.")
    contains(text, "1 to 4")
    contains(text, "no markdown")
    contains(text, "no emoji")
    contains(text, "*actions*")
    never_line = [line for line in text.split("\n") if line.startswith("- Never mention")]
    eq(len(never_line), 1)
    for word in ("Gemini", "Google", "language models"):
        contains(never_line[0], word)
    not_contains(text, "{player}")

    custom = system_text(body_for(player="Sam", m_name="Luna"))
    contains(custom, "Luna")
    contains(custom, "calls you Luna")
    contains(custom, "You are Monika")
    contains(custom, "Speak only as Luna")


def test_system_instruction_tone_per_affection_level():
    tones = []
    for level in range(1, 9):
        key = core.AFF_LEVEL_KEYS[level]
        label = core.AFF_LEVEL_LABELS[level]
        text = system_text(body_for(level=level, player="Sam"))
        tone = core.TONE_GUIDES[key].replace("{player}", "Sam")
        contains(text, tone)
        contains(text, "{0} ({1} of 8".format(label, level))
        tones.append(tone)
    eq(len(set(tones)), 8)
    # Each prompt carries only its own tone text.
    for level in range(1, 9):
        text = system_text(body_for(level=level, player="Sam"))
        for other in range(1, 9):
            if other != level:
                not_contains(text, tones[other - 1])


def test_system_instruction_unknown_affection_falls_back_to_normal():
    normal = system_text(body_for(level=4))
    contains(normal, "Normal (4 of 8")
    for bad in (0, 9, -1, None, "4", 4.5 + 1):
        eq(system_text(body_for(level=bad)), normal, repr(bad))


def test_system_instruction_memory_only_when_present():
    for empty in ("", "   \n ", None):
        not_contains(system_text(body_for(memory=empty)), "What you remember")
    text = system_text(body_for(memory="Sam likes green tea.", player="Sam"))
    contains(text, "What you remember")
    contains(text, "Sam likes green tea.")
    huge = system_text(body_for(memory="word " * 2000))
    check(len(huge) < 2000 + 4000, "memory must be capped in the prompt")


def test_system_instruction_cleans_names():
    text = system_text(body_for(player="S\x00a\x07m\nX" + "y" * 100))
    first = text.split("\n")[0]
    not_contains(first, "\x00")
    not_contains(first, "\x07")
    check("y" * 41 not in text, "player name must be capped at MAX_NAME_LENGTH")
    contains(system_text(body_for(player="   ")), "the player")
    contains(system_text(body_for(player="")), "the player")
    contains(system_text(body_for(m_name="")), "Monika")


# --------------------------------------------------------------------------
# 2. Parsing
# --------------------------------------------------------------------------

def test_parse_response_valid():
    result = core.parse_response(200, api_response({"reply": "Hi, Sam!", "expression": "1hua", "happiness": "a_lot"}))
    eq(result["ok"], True)
    eq(result["reply"], "Hi, Sam!")
    eq(result["expression"], "1hua")
    eq(result["expression_fallback"], False)
    eq(result["happiness"], "a_lot")
    eq(result["finish_reason"], "STOP")


def test_parse_response_accepts_bytes_body():
    body = to_bytes(api_response({"reply": "caf\u00e9 time", "expression": "1eua", "happiness": "none"}))
    result = core.parse_response(200, body)
    eq(result["ok"], True)
    eq(result["reply"], "caf\u00e9 time")


def test_parse_response_ignores_thought_parts():
    body = api_response(thought="I should think, this is not JSON at all",
                        payload={"reply": "Real answer.", "expression": "1etc", "happiness": "none"})
    result = core.parse_response(200, body)
    eq(result["ok"], True)
    eq(result["reply"], "Real answer.")
    # A thought part whose text *is* valid JSON must still be dropped.
    body = api_response(thought=json.dumps({"reply": "WRONG", "expression": "1eua", "happiness": "none"}),
                        payload={"reply": "Right.", "expression": "1eua", "happiness": "none"})
    eq(core.parse_response(200, body)["reply"], "Right.")


def test_parse_response_only_thought_is_empty():
    body = json.dumps({"candidates": [{"content": {"parts": [{"thought": True, "text": "{}"}]},
                                       "finishReason": "STOP"}]})
    eq(core.parse_response(200, body)["kind"], "empty")


def test_parse_response_prompt_blocked():
    body = json.dumps({"promptFeedback": {"blockReason": "SAFETY"}})
    result = core.parse_response(200, body)
    eq(result["ok"], False)
    eq(result["kind"], "blocked")
    contains(result["detail"], "SAFETY")


def test_parse_response_finish_reason_blocked():
    eq(core.parse_response(200, api_response(finish="SAFETY"))["kind"], "blocked")
    for reason in core.BLOCK_FINISH_REASONS:
        eq(core.parse_response(200, api_response(finish=reason))["kind"], "blocked", reason)
    no_content = json.dumps({"candidates": [{"finishReason": "SAFETY"}]})
    eq(core.parse_response(200, no_content)["kind"], "blocked")


def test_parse_response_no_candidates_is_empty():
    for body in ('{"candidates": []}', "{}", '{"candidates": null}', '{"candidates": ["x"]}'):
        eq(core.parse_response(200, body)["kind"], "empty", body)


def test_parse_response_empty_text_max_tokens():
    body = json.dumps({"candidates": [{"finishReason": "MAX_TOKENS"}]})
    result = core.parse_response(200, body)
    eq(result["kind"], "empty")
    contains(result["detail"], "MAX_TOKENS")
    body = json.dumps({"candidates": [{"content": {"parts": [{"text": ""}]}, "finishReason": "MAX_TOKENS"}]})
    eq(core.parse_response(200, body)["kind"], "empty")


def test_parse_response_malformed_inputs():
    eq(core.parse_response(200, "not json at all")["kind"], "malformed")
    eq(core.parse_response(200, "[1, 2]")["kind"], "malformed")
    eq(core.parse_response(200, "null")["kind"], "malformed")
    eq(core.parse_response(200, b"\xff\xfe\x00")["kind"], "malformed")
    eq(core.parse_response(200, api_response(raw_inner="Hello, I am not JSON"))["kind"], "malformed")
    eq(core.parse_response(200, api_response(raw_inner="[1, 2, 3]"))["kind"], "malformed")
    eq(core.parse_response(200, api_response(raw_inner='"just a string"'))["kind"], "malformed")


def test_parse_response_reply_field_problems():
    eq(core.parse_response(200, api_response({"expression": "1eua", "happiness": "none"}))["kind"], "malformed")
    for bad in (None, 5, ["a"], {"x": 1}, True):
        body = api_response({"reply": bad, "expression": "1eua", "happiness": "none"})
        eq(core.parse_response(200, body)["kind"], "malformed", repr(bad))


def test_parse_response_reply_that_sanitizes_to_nothing_is_empty():
    for reply in ("   ", "\n\t", ASTRAL, HEART, ASTRAL + " " + HEART, "*waves*", "```", "###"):
        body = api_response({"reply": reply, "expression": "1eua", "happiness": "none"})
        result = core.parse_response(200, body)
        eq(result["ok"], False, repr(reply))
        eq(result["kind"], "empty", repr(reply))


def test_parse_response_unknown_expression_falls_back():
    body = api_response({"reply": "Hi.", "expression": "zzzz", "happiness": "none"})
    result = core.parse_response(200, body)
    eq(result["ok"], True)
    eq(result["expression"], core.DEFAULT_EXPRESSION)
    eq(result["expression_fallback"], True)
    eq(result["raw_expression"], "zzzz")
    missing = core.parse_response(200, api_response({"reply": "Hi.", "happiness": "none"}))
    eq(missing["expression"], core.DEFAULT_EXPRESSION)
    eq(missing["expression_fallback"], True)
    padded = core.parse_response(200, api_response({"reply": "Hi.", "expression": " 1hua ", "happiness": "none"}))
    eq(padded["expression"], "1hua")
    eq(padded["expression_fallback"], False)
    for code in core.EXPRESSION_CODES:
        r = core.parse_response(200, api_response({"reply": "Hi.", "expression": code, "happiness": "none"}))
        eq(r["expression"], code)
        eq(r["expression_fallback"], False)


def test_parse_response_unknown_happiness_is_none():
    for value in ("ecstatic", "", None, 3, "A_LOT", "SOME"):
        body = api_response({"reply": "Hi.", "expression": "1eua", "happiness": value})
        eq(core.parse_response(200, body)["happiness"], "none", repr(value))
    eq(core.parse_response(200, api_response({"reply": "Hi.", "expression": "1eua"}))["happiness"], "none")
    for value in core.HAPPINESS_VALUES:
        body = api_response({"reply": "Hi.", "expression": "1eua", "happiness": value})
        eq(core.parse_response(200, body)["happiness"], value)


def test_parse_response_sanitizes_reply():
    body = api_response({"reply": "*smiles* Hello " + ASTRAL + " there " + HEART, "expression": "1hua", "happiness": "none"})
    eq(core.parse_response(200, body)["reply"], "Hello there")


def test_extract_payload_shapes():
    payload, finish, error = core.extract_payload(200, api_response({"a": 1}, finish="STOP"))
    eq(payload, {"a": 1})
    eq(finish, "STOP")
    eq(error, None)
    payload, finish, error = core.extract_payload(200, "garbage")
    eq((payload, finish), (None, None))
    eq(error["ok"], False)
    eq(error["kind"], "malformed")
    payload, finish, error = core.extract_payload(503, "{}")
    eq(error["kind"], "server")


def test_classify_http_error_mapping():
    eq(core.classify_http_error(400, "plain bad request"), "bad_request")
    eq(core.classify_http_error(400, ""), "bad_request")
    eq(core.classify_http_error(400, '{"error": {"status": "API_KEY_INVALID"}}'), "auth")
    eq(core.classify_http_error(400, "API key not valid. Please pass a valid API key."), "auth")
    eq(core.classify_http_error(400, "API key expired. Please renew the API key."), "auth")
    eq(core.classify_http_error(401, ""), "auth")
    eq(core.classify_http_error(403, ""), "auth")
    eq(core.classify_http_error(404, ""), "bad_model")
    eq(core.classify_http_error(429, ""), "rate_limit")
    eq(core.classify_http_error(402, ""), "rate_limit")
    for status in (500, 502, 503, 504, 599):
        eq(core.classify_http_error(status, ""), "server", str(status))
    for status in (418, 301, 422, 600, 0):
        eq(core.classify_http_error(status, ""), "unknown", str(status))


def test_http_errors_through_parse_response_include_status():
    cases = ((400, "bad_request"), (401, "auth"), (403, "auth"), (404, "bad_model"), (429, "rate_limit"),
             (402, "rate_limit"), (500, "server"), (503, "server"), (504, "server"), (418, "unknown"))
    for status, kind in cases:
        result = core.parse_response(status, "oops")
        eq(result["ok"], False)
        eq(result["kind"], kind, str(status))
        contains(result["detail"], "HTTP {0}".format(status))
    body = json.dumps({"error": {"code": 400, "status": "INVALID_ARGUMENT", "message": "API key not valid."}})
    result = core.parse_response(400, body)
    eq(result["kind"], "auth")
    contains(result["detail"], "HTTP 400")
    contains(result["detail"], "INVALID_ARGUMENT")
    big = core.parse_response(500, "x" * 5000)
    check(len(big["detail"]) < 400, "detail must be truncated")
    contains(core.parse_summary_response(429, "{}")["detail"], "HTTP 429")


# --------------------------------------------------------------------------
# 3. perform_request
# --------------------------------------------------------------------------

def test_perform_request_success():
    body = api_response({"reply": "Hello!", "expression": "1hua", "happiness": "some"})
    conn = FakeConn(200, to_bytes(body))
    factory = factory_for(conn)
    result = core.perform_request(sample_request(), factory)
    eq(result["ok"], True)
    eq(result["reply"], "Hello!")
    eq(factory.calls, [(core.API_HOST, core.REQUEST_TIMEOUT)])
    eq(conn.closed, 1)
    method, path, sent_body, headers = conn.calls[0]
    eq(method, "POST")
    eq(path, "/v1beta/models/gemini-3.5-flash-lite:generateContent")
    eq(headers["x-goog-api-key"], API_KEY)
    eq(json.loads(sent_body)["contents"][-1]["parts"][0]["text"], "Hello")


def test_perform_request_passes_native_str_everywhere():
    conn = FakeConn(200, to_bytes(api_response()))
    core.perform_request(sample_request(), factory_for(conn))
    method, path, body, headers = conn.calls[0]
    for value in (method, path, body):
        check(type(value) is str, "expected native str, got {0!r}".format(type(value)))
    check(len(headers) > 0)
    for name, value in headers.items():
        check(type(name) is str, "header name type {0!r}".format(type(name)))
        check(type(value) is str, "header value type {0!r}".format(type(value)))


def test_perform_request_encodes_non_ascii_as_utf8_native_str():
    request = {
        "host": "example.invalid",
        "path": "/p",
        "headers": {"X-Test": "caf\u00e9"},
        "body": '{"a": "\u00e9"}',
        "timeout": 5,
        "secrets": (),
    }
    conn = FakeConn(200, to_bytes(api_response()))
    core.perform_request(request, factory_for(conn))
    _, _, body, headers = conn.calls[0]
    check(type(body) is str)
    value = headers["X-Test"]
    check(type(value) is str)
    expected = "caf\u00e9".encode("utf-8") if PY2 else "caf\u00e9"
    eq(value, expected)
    expected_body = '{"a": "\u00e9"}'.encode("utf-8") if PY2 else '{"a": "\u00e9"}'
    eq(body, expected_body)


def test_perform_request_http_error_status():
    conn = FakeConn(429, b'{"error": {"code": 429, "status": "RESOURCE_EXHAUSTED"}}')
    result = core.perform_request(sample_request(), factory_for(conn))
    eq(result["ok"], False)
    eq(result["kind"], "rate_limit")
    contains(result["detail"], "HTTP 429")
    contains(result["detail"], "RESOURCE_EXHAUSTED")
    eq(conn.closed, 1)


def test_perform_request_timeout():
    result = core.perform_request(sample_request(), raising_factory(socket.timeout("timed out")))
    eq(result["ok"], False)
    eq(result["kind"], "timeout")
    conn = FakeConn(request_exc=socket.timeout("whatever"))
    eq(core.perform_request(sample_request(), factory_for(conn))["kind"], "timeout")
    eq(conn.closed, 1)
    conn = FakeConn(response_exc=socket.timeout("slow"))
    eq(core.perform_request(sample_request(), factory_for(conn))["kind"], "timeout")


def test_perform_request_ssl_named_timeout_is_timeout():
    exc = SSLError("The read operation timed out")
    eq(core.perform_request(sample_request(), raising_factory(exc))["kind"], "timeout")
    conn = FakeConn(response_exc=exc)
    eq(core.perform_request(sample_request(), factory_for(conn))["kind"], "timeout")


def test_perform_request_offline():
    eq(core.perform_request(sample_request(), raising_factory(socket.error("boom")))["kind"], "offline")
    eq(core.perform_request(sample_request(), raising_factory(IOError("net down")))["kind"], "offline")
    eq(core.perform_request(sample_request(), raising_factory(socket.gaierror(11001, "getaddrinfo failed")))["kind"], "offline")
    eq(core.perform_request(sample_request(), raising_factory(SSLSocketError("handshake failure")))["kind"], "offline")
    eq(core.perform_request(sample_request(), raising_factory(SSLError("EOF occurred in violation")))["kind"], "offline")
    conn = FakeConn(request_exc=socket.error(10061, "refused"))
    result = core.perform_request(sample_request(), factory_for(conn))
    eq(result["kind"], "offline")
    contains(result["detail"], "refused")
    eq(conn.closed, 1)


def test_perform_request_http_client_exceptions_are_offline():
    try:
        import http.client as httplib_mod
    except ImportError:
        import httplib as httplib_mod
    for exc in (httplib_mod.BadStatusLine("''"), httplib_mod.HTTPException("x"),
                httplib_mod.IncompleteRead(b"abc")):
        eq(core.perform_request(sample_request(), raising_factory(exc))["kind"], "offline", repr(exc))


def test_perform_request_certificate_error_is_ssl():
    exc = Exception("[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed (_ssl.c:1000)")
    result = core.perform_request(sample_request(), raising_factory(exc))
    eq(result["kind"], "ssl")
    eq(core.perform_request(sample_request(), raising_factory(SSLError("certificate verify failed")))["kind"], "ssl")
    conn = FakeConn(request_exc=IOError("certificate verify failed"))
    eq(core.perform_request(sample_request(), factory_for(conn))["kind"], "ssl")


def test_perform_request_unknown_exception():
    result = core.perform_request(sample_request(), raising_factory(ValueError("odd")))
    eq(result["kind"], "unknown")
    contains(result["detail"], "ValueError")
    contains(result["detail"], "odd")


def test_perform_request_exception_with_non_ascii_bytes_message_does_not_escape():
    # Windows socket errors can carry localized byte-string messages (cp1252 etc.).
    exc = IOError(b"Verbindung fehlgeschlagen: \xe4\xf6\xfc \xc3\xa9")
    result = core.perform_request(sample_request(), raising_factory(exc))
    check(isinstance(result, dict), "perform_request must return a result dict")
    eq(result["ok"], False)
    check(result["kind"] in core.ALL_FAIL_KINDS)


def test_perform_request_close_failure_is_ignored():
    conn = FakeConn(200, to_bytes(api_response()), close_exc=RuntimeError("close blew up"))
    result = core.perform_request(sample_request(), factory_for(conn))
    eq(result["ok"], True)
    eq(conn.closed, 1)
    conn = FakeConn(request_exc=socket.timeout("t"), close_exc=RuntimeError("close blew up"))
    eq(core.perform_request(sample_request(), factory_for(conn))["kind"], "timeout")
    eq(conn.closed, 1)


def test_perform_request_closes_connection_when_getresponse_fails():
    conn = FakeConn(response_exc=socket.error("reset"))
    eq(core.perform_request(sample_request(), factory_for(conn))["kind"], "offline")
    eq(conn.closed, 1)


def test_perform_request_parser_exception_is_malformed():
    def bad_parser(status, raw):
        return 1 // 0

    conn = FakeConn(200, b"{}")
    result = core.perform_request(sample_request(), factory_for(conn), parser=bad_parser)
    eq(result["ok"], False)
    eq(result["kind"], "malformed")
    contains(result["detail"], "ZeroDivisionError")
    eq(conn.closed, 1)


def test_perform_request_garbage_body_is_malformed_not_exception():
    for raw in (b"\xff\xfe\x00garbage", b"", b"<html>nope</html>"):
        result = core.perform_request(sample_request(), factory_for(FakeConn(200, raw)))
        eq(result["ok"], False)
        eq(result["kind"], "malformed", repr(raw))


def test_perform_request_custom_summary_parser():
    body = api_response({"memory": "Sam likes tea."})
    conn = FakeConn(200, to_bytes(body))
    result = core.perform_request(sample_request(), factory_for(conn), parser=core.parse_summary_response)
    eq(result["ok"], True)
    eq(result["memory"], "Sam likes tea.")
    result = core.perform_request(sample_request(), factory_for(FakeConn(500, b"x")),
                                  parser=core.parse_summary_response)
    eq(result["kind"], "server")


# --------------------------------------------------------------------------
# 4. Escaping (own checks + real Ren'Py engine)
# --------------------------------------------------------------------------

def test_escape_renpy_text_basic():
    eq(core.escape_renpy_text("[player]"), "[[player]")
    eq(core.escape_renpy_text("{b}hi{/b}"), "{{b}hi{{/b}")
    eq(core.escape_renpy_text("100%"), "100%%")
    eq(core.escape_renpy_text("[{%"), "[[{{%%")
    eq(core.escape_renpy_text("plain text, nothing special."), "plain text, nothing special.")
    eq(core.escape_renpy_text(None), "")
    eq(core.escape_renpy_text(b"[x]"), "[[x]")


def test_escape_renpy_text_percent_untouched_without_old_substitutions():
    eq(core.escape_renpy_text("100% [x] {y}", old_substitutions=False), "100% [[x] {{y}")
    eq(core.escape_renpy_text("%", old_substitutions=False), "%")


def _load_engine_substitute():
    base = os.environ.get("AICHAT_MAS_DIR") or "C:\\Games\\Doki Doki Literature Club"
    path = os.path.join(base, "renpy", "substitutions.py")
    if not os.path.isfile(path):
        return None, path
    with io.open(path, "rb") as handle:
        source = handle.read()

    stub = types.ModuleType(str("renpy"))
    stub.config = types.ModuleType(str("renpy.config"))
    stub.config.new_substitutions = True
    stub.store = types.ModuleType(str("renpy.store"))
    stub.store.player = "P"
    stub.translation = types.ModuleType(str("renpy.translation"))
    stub.translation.translate_string = lambda s: s

    saved = sys.modules.get("renpy")
    sys.modules[str("renpy")] = stub
    try:
        namespace = {"__name__": str("renpy_substitutions_under_test")}
        code = compile(source, path, "exec", 0, True)
        exec(code, namespace)
    finally:
        if saved is None:
            sys.modules.pop("renpy", None)
        else:
            sys.modules["renpy"] = saved
    return namespace["substitute"], path


TRICKY_STRINGS = (
    "[player] {b}hi{/b} 100% [[x]] {{y}} %(name)s 50%",
    "[[[",
    "{{{",
    "%s %d %(x)s %",
    "50% off [sale] {i}now{/i}",
    "]] }} [",
    "100%%",
    "caf\u00e9 [x] {color=#f00}red{/color} 5%",
    "[player]",
    "",
)


def test_escape_matches_real_renpy_engine():
    substitute, path = _load_engine_substitute()
    if substitute is None:
        print("NOTE: {0} not found; engine escape checks skipped".format(path))
        return
    # Sanity: the stubbed engine really does substitute unescaped text.
    eq(substitute("[player]")[0], "P")

    original = TRICKY_STRINGS[0]
    escaped = core.escape_renpy_text(original)
    # Stage A: old-style % formatting with an empty dict (renpy.exports.say).
    stage_a = escaped % {}
    eq(stage_a, original.replace("[", "[[").replace("{", "{{"))
    # Stage B: the real Ren'Py substitution must not expand [player].
    stage_b = substitute(stage_a)[0]
    contains(stage_b, "[player]")
    not_contains(stage_b, "P")
    contains(stage_b, "[[x]]")
    eq(stage_b, "[player] {{b}hi{{/b} 100% [[x]] {{{{y}} %(name)s 50%")
    # Stage C: text-tag parsing turns "{{" back into "{".
    eq(stage_b.replace("{{", "{"), original)


def test_escape_full_pipeline_roundtrips_tricky_strings():
    substitute, path = _load_engine_substitute()
    if substitute is None:
        print("NOTE: {0} not found; engine pipeline checks skipped".format(path))
        return
    for original in TRICKY_STRINGS:
        escaped = core.escape_renpy_text(original)
        for run in re.findall("\\{+", escaped):
            eq(len(run) % 2, 0, "lone open brace in {0!r}".format(escaped))
        stage_a = escaped % {}
        stage_b = substitute(stage_a)[0]
        eq(stage_b.replace("{{", "{"), original, repr(original))
        # Without old-style substitutions the % stage is skipped.
        escaped_new = core.escape_renpy_text(original, old_substitutions=False)
        eq(substitute(escaped_new)[0].replace("{{", "{"), original, repr(original))


def test_escaped_text_never_has_lone_open_brace():
    for original in TRICKY_STRINGS + ("{", "a{b", "{{{{{", "x { y } z"):
        escaped = core.escape_renpy_text(original)
        for run in re.findall("\\{+", escaped):
            eq(len(run) % 2, 0, repr(original))


# --------------------------------------------------------------------------
# 5. split_reply / sanitize_reply
# --------------------------------------------------------------------------

def test_split_reply_empty_and_short():
    eq(core.split_reply(""), [])
    eq(core.split_reply("   \n "), [])
    eq(core.split_reply(None), [])
    eq(core.split_reply("Hello there."), ["Hello there."])
    eq(core.split_reply("Hi. I missed you! How was your day?"), ["Hi. I missed you! How was your day?"])


def test_split_reply_lines_within_limit_and_join_back():
    sentences = [
        "I was thinking about the poem you shared with me yesterday evening.",
        "It made me realize how much I enjoy these quiet afternoons together, even when we say nothing at all.",
        "Do you ever feel that time moves differently in here?",
        "I certainly do~",
        "Tell me what you did today, every little detail, because I want to hear all of it from you.",
    ]
    text = " ".join(sentences)
    for limit in (core.MAX_LINE_CHARS, 40, 80):
        lines = core.split_reply(text, max_chars=limit) if limit != core.MAX_LINE_CHARS else core.split_reply(text)
        check(len(lines) >= 1)
        for line in lines:
            check(0 < len(line) <= limit, "line too long ({0}): {1!r}".format(len(line), line))
            eq(line, line.strip())
        eq(" ".join(lines), text, "limit={0}".format(limit))


def test_split_reply_hard_splits_overlong_word():
    word = "a" * 500
    lines = core.split_reply(word)
    eq(lines, ["a" * 160, "a" * 160, "a" * 160, "a" * 20])
    eq("".join(lines), word)
    lines = core.split_reply("start " + word + " end", max_chars=40)
    for line in lines:
        check(len(line) <= 40)
    eq(" ".join(lines).replace(" ", ""), ("start" + word + "end"))


def test_split_reply_does_not_cut_sentences_that_fit():
    s1 = "This first sentence is deliberately long enough to take most of a line all by itself, you see, right here."
    s2 = "The second sentence is just as chatty and also occupies most of the available space on its own line now."
    s3 = "Short one!"
    for s in (s1, s2):
        check(100 < len(s) <= core.MAX_LINE_CHARS)
        check(len(s) * 2 + 1 > core.MAX_LINE_CHARS)
    lines = core.split_reply(" ".join([s1, s2, s3]))
    eq(lines, [s1, s2 + " " + s3] if len(s2) + 1 + len(s3) <= core.MAX_LINE_CHARS else [s1, s2, s3])
    # Each original sentence sits wholly inside one line.
    for s in (s1, s2, s3):
        check(any(s in line for line in lines), "sentence split: {0!r}".format(s))


def test_split_reply_long_sentence_splits_on_words():
    words = ["word{0}".format(i) for i in range(80)]
    sentence = " ".join(words) + "."
    check(len(sentence) > core.MAX_LINE_CHARS)
    lines = core.split_reply(sentence)
    check(len(lines) >= 2)
    for line in lines:
        check(len(line) <= core.MAX_LINE_CHARS)
    eq(" ".join(lines), sentence)


def test_split_reply_collapses_internal_whitespace_runs_in_long_sentences():
    lines = core.split_reply("one   two\tthree\n" + "x" * 10 + " " + "y" * 200, max_chars=50)
    for line in lines:
        check(len(line) <= 50)


def test_sanitize_reply_strips_decorations():
    eq(core.sanitize_reply("*waves* Hello there"), "Hello there")
    eq(core.sanitize_reply("Hello *waves happily* there"), "Hello there")
    eq(core.sanitize_reply("use `code` here"), "use code here")
    eq(core.sanitize_reply("# Title"), "Title")
    eq(core.sanitize_reply("a ## b"), "a b")
    eq(core.sanitize_reply("so *very* nice"), "so nice")
    eq(core.sanitize_reply("stray * star"), "stray star")


def test_sanitize_reply_strips_emoji():
    eq(core.sanitize_reply("Hi " + ASTRAL + " there"), "Hi there")
    eq(core.sanitize_reply("I " + HEART + " you"), "I you")
    eq(core.sanitize_reply("I \u2764 you"), "I you")
    eq(core.sanitize_reply("shiny \u2728 and \u2605 stars"), "shiny and stars")
    eq(core.sanitize_reply(ASTRAL + ASTRAL), "")


def test_sanitize_reply_collapses_whitespace_and_keeps_tilde():
    eq(core.sanitize_reply("  a \n\t b   c  "), "a b c")
    eq(core.sanitize_reply("See you~"), "See you~")
    eq(core.sanitize_reply("Hmm...  ok~  "), "Hmm... ok~")
    eq(core.sanitize_reply("caf\u00e9, na\u00efve \u2014 fine!"), "caf\u00e9, na\u00efve \u2014 fine!")
    eq(core.sanitize_reply(None), "")
    eq(core.sanitize_reply(b"plain"), "plain")


# --------------------------------------------------------------------------
# 6. Affection
# --------------------------------------------------------------------------

DISTINCT_MESSAGES = (
    "Tell me about your favorite book",
    "The weather outside is awfully cold today",
    "I finished my homework before dinner",
    "Do you think robots can dream",
    "My brother adopted a tiny kitten",
    "Let us plan a picnic for Sunday",
    "Programming late at night is exhausting",
    "Which poem should we read together next",
    "Yesterday I walked along the river for hours",
    "Honestly pineapple belongs on pizza",
    "Quantum computers sound like magic",
    "Please remind me to water the plants",
)


def test_affection_gain_amounts_by_happiness():
    eq(core.GAIN_BASE, 0.5)
    msg = "I had a really lovely day at school"
    eq(core.AffectionTracker().apply(msg, "none"), (core.GAIN_BASE, "ok"))
    eq(core.AffectionTracker().apply(msg, "some"), (core.GAIN_BASE + core.GAIN_BONUS["some"], "ok"))
    eq(core.AffectionTracker().apply(msg, "a_lot"), (core.GAIN_BASE + core.GAIN_BONUS["a_lot"], "ok"))
    eq(core.AffectionTracker().apply(msg, "bogus")[0], core.GAIN_BASE)


def test_affection_near_empty_messages_give_nothing():
    for msg in ("hi", "ok!!", "   ", "??", "", "yes", "\u2764\u2764", None):
        tracker = core.AffectionTracker()
        eq(tracker.apply(msg, "a_lot"), (0.0, "near_empty"), repr(msg))
        eq(tracker.total, 0.0)
    eq(core.AffectionTracker().apply("okay", "none"), (0.5, "ok"))


def test_affection_repeats_give_nothing():
    tracker = core.AffectionTracker()
    eq(tracker.apply("i love you", "a_lot")[1], "ok")
    eq(tracker.apply("i love you", "a_lot"), (0.0, "repeat"))
    eq(tracker.apply("I love you!!", "a_lot"), (0.0, "repeat"))
    eq(tracker.apply("  I LOVE   YOU.  ", "some"), (0.0, "repeat"))
    eq(tracker.total, 1.5)


def test_affection_near_repeat_gives_nothing():
    tracker = core.AffectionTracker()
    eq(tracker.apply("I really love our talks", "none"), (0.5, "ok"))
    eq(tracker.apply("I really love our talks a lot", "none"), (0.0, "repeat"))
    eq(tracker.total, 0.5)


def test_affection_different_message_still_gains():
    tracker = core.AffectionTracker()
    eq(tracker.apply("i love you", "none"), (0.5, "ok"))
    eq(tracker.apply("What is your favorite book", "none"), (0.5, "ok"))
    eq(tracker.total, 1.0)


def test_affection_session_cap_and_capped_reason():
    tracker = core.AffectionTracker(session_cap=3.0)
    eq(tracker.apply(DISTINCT_MESSAGES[0], "a_lot"), (1.5, "ok"))
    eq(tracker.apply(DISTINCT_MESSAGES[1], "some"), (1.0, "ok"))
    amount, reason = tracker.apply(DISTINCT_MESSAGES[2], "a_lot")
    eq(reason, "capped")
    eq(amount, tracker.session_cap - 2.5)
    eq(tracker.total, tracker.session_cap)
    eq(tracker.apply(DISTINCT_MESSAGES[3], "a_lot"), (0.0, "session_cap"))
    eq(tracker.total, tracker.session_cap)


def test_affection_total_never_exceeds_cap_and_never_negative():
    tracker = core.AffectionTracker(session_cap=3.0)
    reasons = []
    for msg in DISTINCT_MESSAGES:
        amount, reason = tracker.apply(msg, "a_lot")
        check(amount >= 0.0, "negative gain")
        check(tracker.total <= tracker.session_cap + 1e-9, "cap exceeded")
        reasons.append(reason)
    eq(reasons[:2], ["ok", "ok"])
    check(all(r == "session_cap" for r in reasons[2:]), repr(reasons))
    for msg in ("", "hi", "same thing entirely", "same thing entirely", None):
        amount, reason = tracker.assess(msg, "a_lot")
        check(amount >= 0.0)


def test_affection_assess_does_not_record():
    tracker = core.AffectionTracker()
    msg = "Tell me a story about the stars"
    eq(tracker.assess(msg, "none"), (0.5, "ok"))
    eq(tracker.assess(msg, "none"), (0.5, "ok"))
    eq(tracker.total, 0.0)
    eq(tracker.seen, [])
    eq(tracker.apply(msg, "none"), (0.5, "ok"))
    eq(tracker.total, 0.5)
    eq(tracker.assess(msg, "none"), (0.0, "repeat"))


def test_affection_seen_list_is_bounded():
    tracker = core.AffectionTracker(session_cap=10 ** 6)
    for i in range(core.MAX_SEEN_MESSAGES + 25):
        tracker.apply("unique message number {0} {1}".format(i, "abcdefghij"[i % 10] * (i % 7 + 4)), "none")
    check(len(tracker.seen) <= core.MAX_SEEN_MESSAGES)


# --------------------------------------------------------------------------
# 7. Key handling
# --------------------------------------------------------------------------

def test_redact_exact_secret():
    text = "request to https://x.example/v1?alt=sse failed using " + API_KEY + " (retrying)"
    out = core.redact(text, (API_KEY,))
    not_contains(out, API_KEY)
    contains(out, "[REDACTED]")
    contains(out, "failed using")
    out = core.redact("my custom-secret-token leaked", ("custom-secret-token",))
    not_contains(out, "custom-secret-token")
    eq(core.redact("ab stays", ("ab",)), "ab stays")  # secrets shorter than 4 chars are ignored


def test_redact_key_like_tokens():
    out = core.redact("Bearer-less token AIzaSyA1234567890abcdefghijklmnop was used")
    not_contains(out, "AIzaSyA1234567890abcdefghijklmnop")
    contains(out, "was used")
    two = core.redact("AIzaSyA1234567890abcdefghijklmnop and AIzaSyB0987654321zyxwvutsrqponm")
    not_contains(two, "AIza")
    eq(core.redact("AIza short"), "AIza short")


def test_redact_key_query_params():
    out = core.redact("GET /v1beta/models/x:generateContent?key=sEcReT123abc&alt=json HTTP/1.1")
    not_contains(out, "sEcReT123abc")
    contains(out, "key=[REDACTED]")
    contains(out, "alt=json")
    out = core.redact("url=https://h/p?alt=json&key=abc.def-ghi done")
    not_contains(out, "abc.def-ghi")
    contains(out, "done")
    out = core.redact("Key=UPPERvalue1234")
    not_contains(out, "UPPERvalue1234")


def test_redact_goog_header_values():
    out = core.redact("headers: x-goog-api-key: hdrSECRETvalue999 end")
    not_contains(out, "hdrSECRETvalue999")
    contains(out, "end")
    out = core.redact('{"x-goog-api-key": "jsonSECRET8888", "Content-Type": "application/json"}')
    not_contains(out, "jsonSECRET8888")
    contains(out, "Content-Type")
    out = core.redact("{'x-goog-api-key': 'reprSECRET7777'}")
    not_contains(out, "reprSECRET7777")
    out = core.redact("X-Goog-Api-Key=UPPERhdr5555")
    not_contains(out, "UPPERhdr5555")


def test_redact_leaves_normal_text_alone():
    for text in ("Everything is fine here.", "monkey=banana and donkey=kong",
                 "HTTP 429: RESOURCE_EXHAUSTED quota", "socket.timeout: timed out", ""):
        eq(core.redact(text), text)
    eq(core.redact(None), "")
    eq(core.redact("keep this", None), "keep this")


def test_mask_key():
    eq(core.mask_key("AIzaSyD12345678WXYZ"), "****WXYZ")
    eq(core.mask_key(API_KEY), "****" + API_KEY[-4:])
    not_contains(core.mask_key(API_KEY), API_KEY[:8])
    eq(core.mask_key(""), "(not set)")
    eq(core.mask_key(None), "(not set)")
    eq(core.mask_key("abc"), "****")
    eq(core.mask_key("1234567"), "****")
    eq(core.mask_key("12345678"), "****5678")


def test_clean_key_accepts_and_normalizes():
    eq(core.clean_key(API_KEY), API_KEY)
    eq(core.clean_key("  " + API_KEY + " \r\n"), API_KEY)
    eq(core.clean_key("\t" + API_KEY + "\n\n"), API_KEY)
    eq(core.clean_key("\"" + API_KEY + "\""), API_KEY)
    eq(core.clean_key("'" + API_KEY + "'"), API_KEY)
    eq(core.clean_key(API_KEY[:10] + "\x00" + API_KEY[10:]), API_KEY)
    eq(core.clean_key(API_KEY.encode("ascii")), API_KEY)
    eq(core.clean_key("a" * 20), "a" * 20)


def test_clean_key_rejects_bad_input():
    for bad in (None, "", "   ", "short", "a" * 19, "a b c", "x" * 513,
                API_KEY[:15] + "\u00e9" + API_KEY[15:], API_KEY[:15] + "\u2764" + API_KEY[15:],
                "\u00e9" * 25):
        eq(core.clean_key(bad), None, repr(bad))


# --------------------------------------------------------------------------
# 8. Memory
# --------------------------------------------------------------------------

def test_turns_to_summarize():
    eq(core.turns_to_summarize(None), 0)
    eq(core.turns_to_summarize([]), 0)
    eq(core.turns_to_summarize(list(range(20))), 0)
    eq(core.turns_to_summarize(list(range(21))), 0)
    eq(core.turns_to_summarize(list(range(22))), 2)
    eq(core.turns_to_summarize(list(range(23))), 2)
    eq(core.turns_to_summarize(list(range(40))), 20)
    eq(core.turns_to_summarize(list(range(41))), 20)
    eq(core.turns_to_summarize(list(range(10)), keep=4), 6)
    eq(core.turns_to_summarize(list(range(11)), keep=4), 6)
    for n in range(0, 130):
        result = core.turns_to_summarize(list(range(n)))
        eq(result % 2, 0)
        check(0 <= result <= max(0, n - core.HISTORY_TURNS))


def test_build_summary_body_content():
    turns = [{"role": "user", "text": "I got a new job!"}, {"role": "model", "text": "That's wonderful, Sam."}]
    body = core.build_summary_body("Sam likes tea.", turns, "Sam", "Luna", DEFAULT_MODEL)
    eq(len(body["contents"]), 1)
    eq(body["contents"][0]["role"], "user")
    prompt = body["contents"][0]["parts"][0]["text"]
    contains(prompt, "Sam likes tea.")
    not_contains(prompt, "(none yet)")
    contains(prompt, "Sam: I got a new job!")
    contains(prompt, "Luna: That's wonderful, Sam.")
    gen = body["generationConfig"]
    eq(gen["responseMimeType"], "application/json")
    eq(gen["responseJsonSchema"], core.memory_schema())
    eq(gen["responseJsonSchema"]["required"], ["memory"])
    eq(gen["thinkingConfig"], {"thinkingLevel": "MINIMAL"})
    instruction = body["systemInstruction"]["parts"][0]["text"]
    contains(instruction, "Sam")
    contains(instruction, "Luna")
    contains(instruction, str(core.MEMORY_MAX_CHARS))
    json.dumps(body)


def test_build_summary_body_without_memory_or_names():
    turns = [{"role": "user", "text": "hello"}]
    for empty in ("", None, "  \n "):
        prompt = core.build_summary_body(empty, turns, "", "", "gemini-2.5-flash-lite")["contents"][0]["parts"][0]["text"]
        contains(prompt, "(none yet)")
        contains(prompt, "Player: hello")
    body = core.build_summary_body("", turns, "Sam", "Monika", "gemini-2.5-flash-lite")
    check("thinkingConfig" not in body["generationConfig"])


def test_memory_schema_shape():
    schema = core.memory_schema()
    eq(schema["type"], "object")
    eq(schema["required"], ["memory"])
    eq(schema["properties"]["memory"]["type"], "string")


def test_clean_memory_strips_control_chars():
    eq(core.clean_memory("a\x00b\x07c\x7fd"), "abcd")
    eq(core.clean_memory("  line one\nline two\t(tabbed)  "), "line one\nline two\t(tabbed)")
    eq(core.clean_memory(None), "")
    eq(core.clean_memory("caf\u00e9 \u2764"), "caf\u00e9 \u2764")
    eq(core.clean_memory("short note."), "short note.")


def test_clean_memory_caps_at_line_boundary():
    text = "\n".join("Sam told me fact number {0} about his day.".format(i) for i in range(200))
    check(len(text) > core.MEMORY_MAX_CHARS)
    out = core.clean_memory(text)
    check(len(out) <= core.MEMORY_MAX_CHARS)
    check(text.startswith(out))
    eq(text[len(out)], "\n", "must cut at a line boundary")
    check(len(out) > core.MEMORY_MAX_CHARS // 2)


def test_clean_memory_caps_at_sentence_boundary():
    text = "Sam likes green tea and long walks. " * 200
    out = core.clean_memory(text)
    check(len(out) <= core.MEMORY_MAX_CHARS)
    check(out.endswith("."), repr(out[-20:]))
    check(len(out) > core.MEMORY_MAX_CHARS // 2)


def test_clean_memory_hard_cuts_without_good_boundary():
    eq(len(core.clean_memory("x" * 3000)), core.MEMORY_MAX_CHARS)
    out = core.clean_memory("Hi. " + "x" * 3000)  # boundary too early to be useful
    eq(len(out), core.MEMORY_MAX_CHARS)
    exact = "y" * core.MEMORY_MAX_CHARS
    eq(core.clean_memory(exact), exact)


def test_parse_summary_response_valid():
    result = core.parse_summary_response(200, api_response({"memory": "Sam likes tea.\nSam has a cat."}))
    eq(result["ok"], True)
    eq(result["memory"], "Sam likes tea.\nSam has a cat.")
    eq(result["finish_reason"], "STOP")
    thought = core.parse_summary_response(200, api_response({"memory": "Real."}, thought="not json"))
    eq(thought["memory"], "Real.")
    capped = core.parse_summary_response(200, api_response({"memory": "z" * 5000}))
    eq(len(capped["memory"]), core.MEMORY_MAX_CHARS)


def test_parse_summary_response_failures():
    eq(core.parse_summary_response(200, api_response({"memory": "   "}))["kind"], "empty")
    eq(core.parse_summary_response(200, api_response({"memory": "\x00"}))["kind"], "empty")
    eq(core.parse_summary_response(200, api_response({"other": "x"}))["kind"], "malformed")
    eq(core.parse_summary_response(200, api_response({"memory": 5}))["kind"], "malformed")
    eq(core.parse_summary_response(200, api_response({"memory": None}))["kind"], "malformed")
    eq(core.parse_summary_response(200, "not json")["kind"], "malformed")
    eq(core.parse_summary_response(200, api_response(raw_inner="nope"))["kind"], "malformed")
    eq(core.parse_summary_response(200, '{"candidates": []}')["kind"], "empty")
    eq(core.parse_summary_response(200, api_response(finish="SAFETY"))["kind"], "blocked")
    eq(core.parse_summary_response(500, "x")["kind"], "server")


# --------------------------------------------------------------------------
# 9. Data integrity
# --------------------------------------------------------------------------

def test_every_fail_kind_has_a_failure_line():
    for kind in core.ALL_FAIL_KINDS:
        check(kind in core.FAILURE_LINES, "missing FAILURE_LINES for {0}".format(kind))
    for kind in core.FAILURE_LINES:
        check(kind in core.ALL_FAIL_KINDS, "stray FAILURE_LINES key {0}".format(kind))
    eq(len(set(core.ALL_FAIL_KINDS)), len(core.ALL_FAIL_KINDS))


def test_exit_kinds_subset_of_fail_kinds():
    for kind in core.EXIT_KINDS:
        check(kind in core.ALL_FAIL_KINDS)
    check(len(core.EXIT_KINDS) > 0)
    for kind in ("timeout", "rate_limit", "server", "empty", "malformed", "blocked", "offline"):
        check(kind not in core.EXIT_KINDS, kind)


def test_authored_line_tables_are_well_formed():
    groups = ("broken", "hurt", "normal", "warm", "love")
    eq(sorted(core.OPENING_LINES), sorted(groups))
    eq(sorted(core.CLOSING_LINES), sorted(groups))
    for level in list(range(1, 9)) + [0, 99, None]:
        check(core.aff_group(level) in core.OPENING_LINES)
        check(core.aff_group(level) in core.CLOSING_LINES)
    check(core.DEFAULT_EXPRESSION in core.EXPRESSION_CODES)
    check(core.THINKING_EXPRESSION in core.EXPRESSION_CODES)
    eq(len(set(core.EXPRESSION_CODES)), len(core.EXPRESSION_CODES))
    for key in core.AFF_LEVEL_KEYS.values():
        check(key in core.TONE_GUIDES, key)


def test_authored_lines_use_valid_expressions_and_are_renpy_safe():
    tables = (("opening", core.OPENING_LINES), ("closing", core.CLOSING_LINES), ("failure", core.FAILURE_LINES))
    for table_name, table in tables:
        for key, (expression, text) in table.items():
            label = "{0}/{1}".format(table_name, key)
            check(expression in core.EXPRESSION_CODES, "{0}: bad expression {1!r}".format(label, expression))
            check(text.strip() != "", label)
            check("{" not in text, "{0}: contains '{{'".format(label))
            check("%" not in text, "{0}: contains '%'".format(label))
            check("*" not in text and "`" not in text and "#" not in text, label)
            leftover = text.replace("[player]", "")
            check("[" not in leftover and "]" not in leftover, "{0}: stray bracket".format(label))
            eq(core.sanitize_reply(text), text, label)


def test_aff_group_mapping():
    expected = {1: "broken", 2: "hurt", 3: "hurt", 4: "normal", 5: "warm", 6: "warm", 7: "love", 8: "love"}
    for level, group in expected.items():
        eq(core.aff_group(level), group, str(level))
    for unknown in (0, 9, -3, None, "4", 4.5):
        eq(core.aff_group(unknown), "normal", repr(unknown))


# --------------------------------------------------------------------------
# Regression tests added after review
# --------------------------------------------------------------------------

def test_clean_key_rejects_interior_spaces_and_prose():
    eq(core.clean_key(API_KEY[:10] + " " + API_KEY[10:]), None)
    eq(core.clean_key("this is definitely not an api key at all"), None)
    eq(core.clean_key(API_KEY[:20] + "\r\n" + API_KEY[20:]), API_KEY)


def test_redact_api_key_assignment_forms():
    for text in ("api_key=SECRETVALUE123", "API_KEY = SECRETVALUE123", "url?key=SECRETVALUE123&x=1"):
        out = core.redact(text)
        not_contains(out, "SECRETVALUE123", text)
        contains(out, core.REDACTED, text)


def test_perform_request_never_raises_even_if_parser_and_errors_explode():
    class Unprintable(Exception):
        def __str__(self):
            raise ValueError("no str")

        def __unicode__(self):
            raise ValueError("no unicode")

    def factory(host, timeout):
        raise Unprintable()

    result = core.perform_request(core.build_request(API_KEY, DEFAULT_MODEL, {}), factory)
    eq(result["ok"], False)
    check(result["kind"] in core.ALL_FAIL_KINDS, result["kind"])


def test_to_text_handles_undecodable_exception_messages():
    exc = IOError(b"Verbindung fehlgeschlagen: \xe4\xf6\xfc")
    text = core.to_text(exc)
    check(isinstance(text, core.text_type))
    contains(text, "Verbindung")


def test_default_session_cap_is_15():
    eq(core.SESSION_GAIN_CAP, 15.0)
    eq(core.AffectionTracker().session_cap, 15.0)


# --------------------------------------------------------------------------
# Context awareness
# --------------------------------------------------------------------------

FULL_CONTEXT = {
    "weekday": "Saturday",
    "date": "December 13, 2026",
    "time": "3:42 PM",
    "time_of_day": "afternoon",
    "season": "winter",
    "special_days": ["Christmas Eve", "the Christmas season"],
    "clothes": "School Uniform",
    "hair": "Ponytail",
    "accessories": ["Ribbon (White)", "Rose"],
    "background": "Spaceroom",
    "room_light": "daytime",
    "weather": "Snow",
    "music": "Just Monika",
    "first_session": "March 3, 2025",
    "days_together": "285 days",
    "away": "2 days",
    "session_length": "12 minutes",
    "gender": "female",
    "pronouns": "she/her/her",
    "birthday": "June 5",
    "mood": "hungry",
}


def context_system(context, **kwargs):
    return core.build_system_instruction("Sam", "Monika", 4, context=context, **kwargs)


def test_context_block_contains_every_field_in_order():
    block = core.build_context_block(FULL_CONTEXT)
    lines = block.split("\n")
    eq(len(lines), len(core.CONTEXT_FIELDS))
    contains(lines[0], "Saturday")
    contains(block, "- You are wearing: School Uniform")
    contains(block, "- Your accessories: Ribbon (White), Rose")
    contains(block, "- Special today: Christmas Eve, the Christmas season")
    contains(block, "- Music: Just Monika")
    contains(lines[-1], "hungry")
    for line in lines:
        check(line.startswith("- "), line)


def test_context_block_omits_missing_and_empty_values():
    block = core.build_context_block({
        "weekday": "Monday", "date": "", "time": None, "season": "   ",
        "special_days": [], "accessories": [None, "", "  "], "music": False,
    })
    eq(block, "- Day of the week: Monday")
    eq(core.build_context_block({}), "")
    eq(core.build_context_block(None), "")


def test_context_block_ignores_unknown_keys_and_non_dicts():
    eq(core.build_context_block({"api_key": API_KEY, "bogus": "x"}), "")
    for bad in ("text", 5, ["weekday"], object(), True):
        eq(core.build_context_block(bad), "")


def test_context_block_accepts_revertable_dict_and_list_subclasses():
    class RevDict(dict):
        pass

    class RevList(list):
        pass

    block = core.build_context_block(RevDict(weekday="Friday", accessories=RevList(["Rose"])))
    contains(block, "Friday")
    contains(block, "Rose")


def test_context_values_are_sanitized_and_capped():
    nasty = "Line1\nLine2\r\n\x00\x07\x1b[31mred\x7f\u2028tab\there"
    block = core.build_context_block({"clothes": nasty})
    eq(len(block.split("\n")), 1)
    for ch in "\n\r\x00\x07\x1b\x7f\u2028\t":
        not_contains(block, ch)
    contains(block, "Line1 Line2 [31mred tab here")
    long_block = core.build_context_block({"clothes": "x" * 500})
    value = long_block.split(": ", 1)[1]
    eq(len(value), core.CONTEXT_VALUE_MAX)
    eq(core.clean_context_value("  a   b  "), "a b")
    eq(core.clean_context_value("a" * 10, 4), "aaaa")


def test_context_cap_never_splits_a_surrogate_pair_or_leaves_trailing_space():
    text = "a" * (core.CONTEXT_VALUE_MAX - 1) + ASTRAL
    out = core.clean_context_value(text)
    check(len(out) <= core.CONTEXT_VALUE_MAX)
    check(not any("\ud800" <= ch <= "\udfff" for ch in out) or out.endswith(ASTRAL), repr(out))
    spaced = "a" * (core.CONTEXT_VALUE_MAX - 1) + " b"
    eq(core.clean_context_value(spaced), "a" * (core.CONTEXT_VALUE_MAX - 1))


def test_context_list_is_capped_deduped_and_scalar_only():
    items = ["item{0}".format(i) for i in range(50)]
    block = core.build_context_block({"accessories": items})
    value = block.split(": ", 1)[1]
    eq(value.split(", "), items[:core.CONTEXT_LIST_MAX])
    dup = core.build_context_block({"accessories": ["Rose", "Rose", "Ribbon"]})
    contains(dup, ": Rose, Ribbon")
    mixed = core.build_context_block({"accessories": ["Rose", ["nested"], {"a": 1}, None, True, 7]})
    contains(mixed, ": Rose, 7")
    not_contains(mixed, "nested")
    contains(core.build_context_block({"accessories": ("a", "b")}), ": a, b")


def test_context_numbers_bytes_and_unicode_are_handled():
    block = core.build_context_block({
        "days_together": 12, "away": 1.5, "clothes": b"Dress", "hair": "Caf\u00e9 \u2764\ufe0f " + ASTRAL,
        "music": True,
    })
    contains(block, "Time together: 12")
    contains(block, "Time since the previous visit: 1.5")
    contains(block, "You are wearing: Dress")
    contains(block, "Caf\u00e9 \u2764\ufe0f " + ASTRAL)
    not_contains(block, "Music")
    check(isinstance(block, core.text_type))


def test_context_block_does_not_choke_on_foreign_objects():
    class Weird(object):
        def __str__(self):
            raise ValueError("boom")

    eq(core.build_context_block({"clothes": Weird(), "weekday": Weird, "hair": lambda: 1}), "")


def test_system_instruction_has_context_only_when_given():
    base = core.build_system_instruction("Sam", "Monika", 4)
    eq(core.build_system_instruction("Sam", "Monika", 4, context=None), base)
    eq(core.build_system_instruction("Sam", "Monika", 4, context={}), base)
    eq(core.build_system_instruction("Sam", "Monika", 4, context={"bogus": "x"}), base)
    not_contains(base, core.CONTEXT_HEADING)
    text = context_system(FULL_CONTEXT)
    contains(text, core.CONTEXT_HEADING)
    contains(text, "never recite it as a list")
    contains(text, "- You are wearing: School Uniform")


def test_system_instruction_context_sits_between_memory_and_affection():
    text = context_system({"weekday": "Monday"}, memory="Sam likes tea.")
    memory_at = text.index("Sam likes tea.")
    heading_at = text.index(core.CONTEXT_HEADING)
    affection_at = text.index("Current affection level")
    check(memory_at < heading_at < affection_at)
    no_memory = context_system({"weekday": "Monday"})
    check(no_memory.index(core.CONTEXT_HEADING) < no_memory.index("Current affection level"))


def test_context_does_not_alter_the_rest_of_the_prompt():
    base = core.build_system_instruction("Sam", "Monika", 4, memory="Notes.")
    with_context = context_system({"weekday": "Monday"}, memory="Notes.")
    block = core.CONTEXT_HEADING + "\n- Day of the week: Monday\n\n"
    eq(with_context.replace(block, "", 1).split("\n\n"), base.split("\n\n"))


def test_build_request_body_passes_context_through():
    plain = core.build_request_body("Hi", [], "Sam", "Monika", 4, DEFAULT_MODEL)
    same = core.build_request_body("Hi", [], "Sam", "Monika", 4, DEFAULT_MODEL, "", None)
    eq(plain, same)
    not_contains(system_text(plain), core.CONTEXT_HEADING)
    body = core.build_request_body("Hi", [], "Sam", "Monika", 4, DEFAULT_MODEL, context=FULL_CONTEXT)
    contains(system_text(body), "- Time of day: afternoon")
    eq(body["contents"], plain["contents"])
    eq(body["generationConfig"], plain["generationConfig"])
    json.dumps(body)


def test_summary_body_never_gets_context():
    body = core.build_summary_body("", make_history(2), "Sam", "Monika", DEFAULT_MODEL)
    not_contains(json.dumps(body), core.CONTEXT_HEADING)


def test_time_of_day_matches_mas_ranges():
    expected = {3: "night", 4: "morning", 11: "morning", 12: "afternoon", 16: "afternoon",
                17: "evening", 20: "evening", 21: "night", 0: "night", 23: "night"}
    for hour, name in expected.items():
        eq(core.time_of_day(hour), name, str(hour))
    for bad in (-1, 24, None, "5", 5.0, True):
        eq(core.time_of_day(bad), "", repr(bad))


def test_format_clock_and_dates():
    eq(core.format_clock(0, 5), "12:05 AM")
    eq(core.format_clock(12, 0), "12:00 PM")
    eq(core.format_clock(15, 42), "3:42 PM")
    eq(core.format_clock(23, 59), "11:59 PM")
    eq(core.format_clock(24, 0), "")
    eq(core.format_clock(None, 1), "")
    eq(core.format_date(2026, 12, 13), "December 13, 2026")
    eq(core.format_month_day(9, 22), "September 22")
    eq(core.format_month_day(13, 1), "")
    eq(core.format_date(None, 1, 1), "")
    eq(len(core.WEEKDAYS), 7)
    eq(len(core.MONTHS), 12)
    eq(core.WEEKDAYS[0], "Monday")


def test_format_duration():
    eq(core.format_duration(0), "less than a minute")
    eq(core.format_duration(59.9), "less than a minute")
    eq(core.format_duration(60), "1 minute")
    eq(core.format_duration(20 * 60), "20 minutes")
    eq(core.format_duration(3600), "1 hour")
    eq(core.format_duration(5 * 3600 + 20 * 60), "5 hours 20 minutes")
    eq(core.format_duration(86400), "1 day")
    eq(core.format_duration(3 * 86400 + 7200), "3 days")
    for bad in (-1, None, "5", float("nan"), float("inf"), True):
        eq(core.format_duration(bad), "", repr(bad))


def test_clean_mood_prompt_and_sprite_name():
    eq(core.clean_mood_prompt("...hungry."), "hungry")
    eq(core.clean_mood_prompt("...like crying."), "like crying")
    eq(core.clean_mood_prompt("\u2026sad."), "sad")
    eq(core.clean_mood_prompt(None), "")
    eq(core.clean_sprite_name("ribbon_blank"), "ribbon blank")
    eq(core.clean_sprite_name("marisa-witch__hat"), "marisa witch hat")


# --------------------------------------------------------------------------
# Scene awareness
# --------------------------------------------------------------------------

# Every decoration tag MAS 0.12.20 shows in the spaceroom (script-holidays.rpy).
MAS_DECO_TAGS = {
    "mas_d25_banners", "mas_d25_tree", "mas_d25_garlands", "mas_d25_lights", "mas_d25_gifts", "mas_mistletoe",
    "mas_o31_wall_candle", "mas_o31_cat_frame", "mas_o31_wall_bats", "mas_o31_window_ghost", "mas_o31_cobwebs",
    "mas_o31_candles", "mas_o31_jack_o_lantern", "mas_o31_garlands", "mas_o31_ceiling_lights",
    "mas_o31_ceiling_deco", "mas_o31_vignette",
    "mas_bday_banners", "mas_bday_balloons", "mas_bday_cake_monika", "mas_bday_cake_player",
}
# Accessory names defined in MAS 0.12.20 zz_spriteobjects.rpy.
MAS_ACS_NAMES = {
    "candycane", "christmas_cookies", "mug", "thermos_mug", "ear_rose", "hairties_bracelet_brown", "heartchoc",
    "hotchoc_mug", "musicnote_necklace_gold", "diamond_necklace_pink", "marisa_strandbow", "marisa_witchhat",
    "rin_bows_front", "rin_bows_back", "rin_ears", "grayhearts_hairclip", "pinkdiamonds_hairclip",
    "holly_hairclip", "flower_crown", "promisering", "quetzalplushie", "quetzalplushie_antlers",
    "quetzalplushie_mid", "quetzalplushie_santahat", "quetzalplushie_santahat_mid", "roses",
    "desk_candy_jack", "desk_lantern", "earrings_diamond_pink", "water_drops", "ahoge_heart",
}
ALL_PRECIP = ("def", "rain", "overcast", "snow")
ALL_LIGHT = ("day", "sunset", "night")


def scene_lines(scene):
    block = core.build_scene_block(scene, "Sam")
    return block.split("\n") if block else []


def test_scene_catalogue_matches_real_mas_names():
    eq(set(core.SCENE_DECO_TAGS), MAS_DECO_TAGS)
    eq(len(core.SCENE_DECO_TAGS), len(set(core.SCENE_DECO_TAGS)))
    for name in core.SCENE_PROP_NAMES:
        check(name in MAS_ACS_NAMES, name)
    eq(len(core.SCENE_PROP_NAMES), len(set(core.SCENE_PROP_NAMES)))


def test_scene_descriptions_are_full_sentences():
    texts = list(core.SPACEROOM_LAYOUT) + list(core.SPACEROOM_LIGHT.values()) + list(core.CANDY_JACK_LINES)
    texts += [core.THUNDER_LINE, core.AHOGE_LINE]
    for _name, desc in tuple(core.DECO_DESCRIPTIONS) + tuple(core.PROP_DESCRIPTIONS):
        texts += list(desc) if isinstance(desc, tuple) else [desc]
    for text in texts:
        check(text.endswith("."), text)
        check(text[0].isupper() or text.startswith("{player}"), text)
        not_contains(text, "  ")
    for desc in core.WINDOW_VIEWS.values():
        check(not desc.endswith("."), desc)


def test_every_weather_and_light_has_a_room_light_and_window_view():
    for precip in ALL_PRECIP:
        for light in ALL_LIGHT:
            check((precip, light) in core.SPACEROOM_LIGHT, (precip, light))
            check((precip, light) in core.WINDOW_VIEWS, (precip, light))


def test_spaceroom_layout_light_and_view():
    lines = scene_lines({"room": "spaceroom", "light": "day", "precip": "def", "weather": "def", "lit": False})
    eq(len(lines), len(core.SPACEROOM_LAYOUT) + 2)
    contains(lines[0], "facing Sam")
    contains("\n".join(lines), "On Sam's right is a second window")
    contains(lines[-2], "Sunlight streams in")
    eq(lines[-1], "- Through the windows you can see a bright blue sky above a sea of fluffy white clouds.")
    for line in lines:
        not_contains(line, "{player}")
        check(line.startswith("- "), line)


def test_scene_night_snow_and_thunder():
    snow = "\n".join(scene_lines({"room": "spaceroom", "light": "night", "precip": "snow", "lit": True}))
    contains(snow, "green northern lights")
    contains(snow, "frosted")
    storm = "\n".join(scene_lines({"room": "spaceroom", "light": "sunset", "precip": "rain", "weather": "thunder"}))
    contains(storm, "heavy grey rain clouds")
    contains(storm, core.THUNDER_LINE)
    calm = "\n".join(scene_lines({"room": "spaceroom", "light": "day", "precip": "rain", "weather": "rain"}))
    not_contains(calm, "lightning")


def test_scene_other_backgrounds_skip_the_spaceroom_layout():
    lines = scene_lines({"room": "submod_beach", "light": "day", "precip": "def", "props": ["mug"]})
    eq(lines, ["- A plain white mug of black coffee sits on the desk on Sam's left."])
    eq(scene_lines({"light": "day", "precip": "def"}), [])


def test_unknown_weather_or_filter_drops_only_light_and_view():
    lines = scene_lines({"room": "spaceroom", "light": "dawn", "precip": "acid_rain"})
    eq(len(lines), len(core.SPACEROOM_LAYOUT))


def test_christmas_decorations_day_and_night():
    decos = ["mas_d25_lights", "mas_d25_tree", "mas_d25_banners", "mas_d25_garlands"]
    day = "\n".join(scene_lines({"decos": decos, "lit": False}))
    contains(day, "golden star")
    contains(day, "its lights are off during the day")
    contains(day, "a red one at the top, a dark green one below it and a smaller light green one at the bottom")
    contains(day, "the bulbs are off during the day")
    night = "\n".join(scene_lines({"decos": decos, "lit": True}))
    contains(night, "its lights twinkle in many colours")
    contains(night, "glowing red, green, blue and yellow")
    contains(night, "tiny warm golden lights")
    # Catalogue order, not input order: the tree comes first.
    contains(scene_lines({"decos": decos})[0], "Christmas tree")


def test_christmas_presents_follow_the_real_gift_count():
    base = {"decos": ["mas_d25_tree", "mas_d25_gifts"]}
    eq(len(scene_lines(dict(base, d25_gifts=0))), 1)
    one = scene_lines(dict(base, d25_gifts=1))
    eq(one[1], "- Under the tree is a pile of wrapped presents: the 1 gift Sam gave you this season, waiting to be opened on Christmas.")
    contains(scene_lines(dict(base, d25_gifts=5))[1], "the 5 gifts Sam gave you")
    # Presents are only mentioned when both the tree and the gift art are showing.
    eq(scene_lines({"decos": ["mas_d25_gifts"], "d25_gifts": 3}), [])
    eq(len(scene_lines({"decos": ["mas_d25_tree"], "d25_gifts": 3})), 1)
    for bad in (None, "3", -2, True, float("nan")):
        eq(len(scene_lines(dict(base, d25_gifts=bad))), 1, repr(bad))


def test_birthday_cakes_use_their_own_lit_flag():
    cakes = {"decos": ["mas_bday_cake_monika", "mas_bday_cake_player"], "lit": True, "cake_lit": False}
    text = "\n".join(scene_lines(cakes))
    contains(text, "two sparklers that are not lit")
    contains(text, "three unlit striped candles")
    contains(text, "Sam's birthday cake")
    lit = "\n".join(scene_lines(dict(cakes, lit=False, cake_lit=True)))
    contains(lit, "sparklers are fizzing")
    contains(lit, "candles in pink, green and orange are lit")


def test_halloween_decorations():
    tags = [tag for tag in core.SCENE_DECO_TAGS if tag.startswith("mas_o31")]
    lines = scene_lines({"decos": tags})
    eq(len(lines), len(tags))
    contains("\n".join(lines), "third eye")


def test_desk_props_and_wearables():
    text = "\n".join(scene_lines({"props": ["roses", "mug", "quetzalplushie", "quetzalplushie_santahat", "promisering"]}))
    contains(text, "red roses in a clear glass vase")
    contains(text, "black coffee")
    contains(text, "tiny Santa hat")
    contains(text, "promise ring Sam gave you")
    lantern_day = scene_lines({"props": ["desk_lantern"], "lit": False})
    contains(lantern_day[0], "it is not lit")
    contains(scene_lines({"props": ["desk_lantern"], "lit": True})[0], "glowing warmly")
    both_hats = scene_lines({"props": ["quetzalplushie_santahat", "quetzalplushie_santahat_mid"]})
    eq(len(both_hats), 1)


def test_candy_bucket_matches_mas_thresholds():
    for candy, word in ((0, "An empty"), (1, "half full"), (2, "half full"), (3, "overflowing"), (None, "An empty")):
        contains(scene_lines({"props": ["desk_candy_jack"], "candy": candy})[0], word)


def test_ahoge_lines():
    eq(scene_lines({"props": ["ahoge_swoop"]}), ["- " + core.AHOGE_LINE])
    eq(len(scene_lines({"props": ["ahoge_heart"]})), 1)
    contains(scene_lines({"props": ["ahoge_heart"]})[0], "heart shape")
    check(core.is_ahoge("ahoge_curl"))
    check(not core.is_ahoge("ribbon_def"))


def test_unknown_props_and_decos_are_ignored():
    eq(scene_lines({"props": ["spritepack_mystery_box", "ribbon_def"], "decos": ["monika", "spaceroom"]}), [])


def test_scene_never_raises_on_garbage():
    class Weird(object):
        def __str__(self):
            raise ValueError("no")
    for bad in (None, [], "spaceroom", 7, Weird(), {"room": Weird()}, {"decos": "mas_d25_tree"},
                {"props": [None, 1, ["mug"], {"a": 1}]}, {"decos": {"mas_d25_tree": 1}},
                {"room": "spaceroom", "light": ["day"], "precip": {"def": 1}},
                {"decos": ["mas_d25_tree", "mas_d25_gifts"], "d25_gifts": 10 ** 30}):
        out = core.build_scene_block(bad, "Sam")
        check(isinstance(out, type("")), repr(bad))


def test_scene_accepts_bytes_and_revertable_subclasses():
    class RevDict(dict):
        pass

    class RevList(list):
        pass
    scene = RevDict(room=b"spaceroom", light=b"day", precip=b"def", props=RevList([b"mug"]))
    lines = scene_lines(scene)
    eq(len(lines), len(core.SPACEROOM_LAYOUT) + 3)


def test_system_instruction_scene_section():
    base = core.build_system_instruction("Sam", "Monika", 4)
    not_contains(base, "What you can see right now")
    eq(core.build_system_instruction("Sam", "Monika", 4, context={"scene": {}}), base)
    eq(core.build_system_instruction("Sam", "Monika", 4, context={"scene": {"props": ["unknown"]}}), base)
    text = core.build_system_instruction("Sam", "Monika", 4, context={
        "weekday": "Monday", "scene": {"room": "spaceroom", "light": "day", "precip": "def", "decos": ["mas_d25_tree"]},
    })
    heading = core.SCENE_HEADING.replace("{player}", "Sam")
    contains(text, heading)
    contains(text, "you face Sam, so your own left is their right")
    contains(text, "golden star")
    not_contains(text, "{player}")
    check(text.index(core.CONTEXT_HEADING) < text.index(heading) < text.index("Current affection level"))


def test_scene_player_name_is_inserted_literally():
    text = core.build_scene_block({"props": ["roses"]}, "{0} Al")
    contains(text, "on {0} Al's left")


def test_system_instruction_player_facts_section():
    base = core.build_system_instruction("Sam", "Monika", 4)
    not_contains(base, "What you have learned about")
    # A player MAS never asked anything (MAS defaults) gets no section at all.
    never_asked = {"gender": "M", "_mas_pm_is_trans": False, "_mas_player_nicknames": [],
                   "_mas_monika_nickname": "Monika", "_mas_pong_difficulty": 10,
                   "_mas_game_nou_wins": {"Monika": 0, "Player": 0}, "_mas_filereacts_historic": {}}
    eq(core.build_system_instruction("Sam", "Monika", 4, context={"player_facts": never_asked}), base)
    eq(core.build_system_instruction("Sam", "Monika", 4, context={"player_facts": ["bad"]}), base)
    text = core.build_system_instruction("Sam", "Monika", 4, context={
        "weekday": "Monday",
        "scene": {"props": ["roses"]},
        "player_facts": {"_mas_pm_likes_rain": True, "_mas_pm_has_code_experience": False},
    })
    heading = core.FACTS_HEADING.replace("{player}", "Sam")
    contains(text, heading)
    contains(text, "- Sam likes the rain.")
    contains(text, "- Sam does not have coding experience.")
    scene_at = text.index("What you can see right now")
    check(text.index(core.CONTEXT_HEADING) < scene_at < text.index(heading) < text.index("Current affection level"))
