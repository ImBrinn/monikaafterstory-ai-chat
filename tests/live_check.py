"""One live generateContent call through the submod's own request/parse code.

Run via run_tests.ps1 -Live so it uses MAS's Python 2.7 and MAS's bundled ssl module,
exactly like the game does. Reads GEMINI_API_KEY from the environment; never prints it.
Pass --bad-key to send one request with a deliberately invalid key (checks error mapping).
"""
from __future__ import print_function, unicode_literals

import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import aichat_loader  # noqa: E402

core = aichat_loader.load_core()


def install_mas_ssl(mas_dir):
    # Same order as in-game: Ren'Py puts game/python-packages (with MAS's dummy `ssl`
    # package) on sys.path before httplib loads, then MASImport_ssl.import_try
    # (0imports.rpy:235-297) swaps in the real platform module.
    sys.path.insert(0, os.path.join(mas_dir, "game", "python-packages"))
    import httplib
    ssl_dir = os.path.join(mas_dir, "game", "python-packages", "ssl", "windows", "32")
    sys.path.append(ssl_dir)
    import win32_ssl
    sys.modules["ssl"] = win32_ssl
    httplib.ssl = win32_ssl
    return win32_ssl


def make_connection_factory(ssl_module):
    import httplib

    def factory(host, timeout):
        return httplib.HTTPSConnection(host, timeout=timeout, context=ssl_module.create_default_context())

    return factory


def main():
    bad_key = "--bad-key" in sys.argv
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        print("GEMINI_API_KEY is not set: live call NOT tested.")
        return 2
    if bad_key:
        key = "AIza" + "0" * 35

    mas_dir = os.environ.get("AICHAT_MAS_DIR", r"C:\Games\Doki Doki Literature Club")
    if sys.version_info[0] == 2:
        ssl_module = install_mas_ssl(mas_dir)
        print("ssl: MAS win32_ssl ({0})".format(ssl_module.OPENSSL_VERSION))
    else:
        import ssl as ssl_module
        print("ssl: system ({0})".format(ssl_module.OPENSSL_VERSION))

    model = core.normalize_model_id(os.environ.get("AICHAT_MODEL", core.DEFAULT_MODEL))
    history = [
        {"role": "user", "text": "I just got back from a long walk in the rain."},
        {"role": "model", "text": "Oh, you must be soaked! I hope you warmed up a little."},
    ]
    body = core.build_request_body(
        "I made you a little poem today. Also, 100% of my [brackets] {and braces} are yours.",
        history,
        player="Tester",
        m_name="Monika",
        aff_level=6,
        model_id=model,
        memory="Tester likes rainy days and writes poems.",
    )
    request = core.build_request(core.native_str(key), model, body)
    started = time.time()
    result = core.perform_request(request, make_connection_factory(ssl_module))
    elapsed = time.time() - started

    secrets = (key,)
    print("model: {0}".format(model))
    print("elapsed: {0:.1f}s".format(elapsed))
    print("ok: {0}".format(result.get("ok")))
    if not result.get("ok"):
        print("kind: {0}".format(result.get("kind")))
        print("detail: {0}".format(core.redact(result.get("detail"), secrets)))
        return 0 if bad_key and result.get("kind") == core.FAIL_AUTH else 1

    print("expression: {0} (fallback={1})".format(result["expression"], result["expression_fallback"]))
    print("happiness: {0}".format(result["happiness"]))
    print("finish_reason: {0}".format(result["finish_reason"]))
    print("reply: {0}".format(result["reply"]).encode("ascii", "replace").decode("ascii"))
    lines = [core.escape_renpy_text(line) for line in core.split_reply(result["reply"])]
    print("display lines ({0}):".format(len(lines)))
    for line in lines:
        print("  | {0}".format(line).encode("ascii", "replace").decode("ascii"))
    return 1 if bad_key else 0


if __name__ == "__main__":
    sys.exit(main())
