# MAS-side glue for Monika AI Chat: key storage, threading, affection, memory.

default persistent._aichat_api_key = None
default persistent._aichat_model_id = "gemini-3.5-flash-lite"
default persistent._aichat_history = []
default persistent._aichat_memory = ""

init 5 python in aichat:
    import __builtin__
    import os
    import time

    import store
    import store.aichat_core as core
    from store import persistent
    from store.mas_threading import MASAsyncWrapper

    log = store.mas_submod_utils.submod_log

    THINKING_EXPRESSION = core.THINKING_EXPRESSION
    THINKING_TEXT = core.THINKING_TEXT
    EXIT_KINDS = core.EXIT_KINDS
    MODEL_ID_CHARS = core.MODEL_ID_CHARS
    INPUT_CANCEL = "{aichat_cancel}"
    AFFECTION_LABEL = "aichat_chat"

    valid_expressions = frozenset(
        code for code in core.EXPRESSION_CODES
        if store.mas_sprite_decoder.isValidSpritecode(code)
    )
    if len(valid_expressions) != len(core.EXPRESSION_CODES):
        log.warning("aichat: sprite codes not valid in this MAS build: {0}".format(
            sorted(set(core.EXPRESSION_CODES) - valid_expressions)
        ))

    # Plain object on purpose: thread handles must stay out of rollback and saves.
    class _Runtime(__builtin__.object):
        def __init__(self):
            self.promise = None
            self.deadline = 0.0
            self.started = 0.0
            self.secrets = ()
            self.exchanges = 0
            self.summary_promise = None
            self.summary_count = 0
            self.summary_generation = 0
            self.memory_generation = 0

    _rt = _Runtime()
    tracker = core.AffectionTracker()

    def _log_error(message):
        log.error(core.redact(message, _rt.secrets + (get_key()[0],)))

    def _log_info(message):
        log.info(core.redact(message, _rt.secrets + (get_key()[0],)))

    # ---- API key ----

    def get_key():
        env = os.environ.get("GEMINI_API_KEY", "").strip()
        if env:
            return core.to_text(env), "env"
        saved = persistent._aichat_api_key
        if saved:
            return core.to_text(saved), "saved"
        return u"", None

    def has_key():
        return bool(get_key()[0])

    def has_saved_key():
        return bool(persistent._aichat_api_key)

    def _save_key(key):
        persistent._aichat_api_key = key
        renpy.save_persistent()

    def _clipboard_text():
        try:
            import pygame
            raw = pygame.scrap.get(pygame.SCRAP_TEXT)
        except Exception as exc:
            log.warning("aichat: clipboard read failed: {0!r}".format(exc))
            return u""
        return core.to_text(raw)

    def _accept_key(raw):
        key = core.clean_key(raw)
        if key:
            _save_key(key)
            _log_info("aichat: API key saved ({0})".format(core.mask_key(key)))
        return key

    def paste_key():
        return _accept_key(_clipboard_text())

    def type_key():
        raw = store.mas_input(
            _("Enter your Gemini API key:"),
            length=512,
            screen_kwargs={"use_return_button": True, "return_button_value": INPUT_CANCEL},
        )
        if raw == INPUT_CANCEL:
            return None
        return _accept_key(raw)

    def key_status_text():
        key, source = get_key()
        if source == "env":
            return _("{0}  (GEMINI_API_KEY)").format(core.mask_key(key))
        if source == "saved":
            return core.mask_key(key)
        return _("Not set")

    # ---- Settings pane actions (no interactions allowed here) ----

    def settings_paste_key():
        if _accept_key(_clipboard_text()) is None:
            renpy.show_screen(
                "dialog",
                message=_("Your clipboard doesn't contain a valid API key."),
                ok_action=store.Hide("dialog"),
            )
        renpy.restart_interaction()

    def settings_clear_key():
        persistent._aichat_api_key = None
        renpy.save_persistent()
        renpy.restart_interaction()

    def settings_reset_model():
        persistent._aichat_model_id = core.DEFAULT_MODEL
        renpy.restart_interaction()

    def settings_forget():
        persistent._aichat_history = []
        persistent._aichat_memory = ""
        _rt.memory_generation += 1
        _rt.summary_promise = None
        renpy.save_persistent()
        renpy.restart_interaction()

    def model_id():
        return core.normalize_model_id(persistent._aichat_model_id)

    def model_status_text():
        typed = core.to_text(persistent._aichat_model_id).strip().lower()
        if typed.startswith(u"models/"):
            typed = typed[len(u"models/"):]
        if typed != model_id():
            return _("Not a valid model ID, using {0}").format(model_id())
        return u""

    def memory_status_text():
        notes = len(core.to_text(persistent._aichat_memory))
        lines = len(persistent._aichat_history or [])
        if not notes and not lines:
            return _("Nothing yet")
        return _("{0} recent lines, {1} characters of notes").format(lines, notes)

    def has_memories():
        return bool(persistent._aichat_memory or persistent._aichat_history)

    # ---- Chat state ----

    def affection_level():
        level = getattr(store, "mas_curr_affection", None)
        if level in core.AFF_LEVEL_KEYS:
            return level
        return core.DEFAULT_AFF_LEVEL

    def _line(table):
        return table[core.aff_group(affection_level())]

    def opening_line():
        return _line(core.OPENING_LINES)

    def closing_line():
        return _line(core.CLOSING_LINES)

    def failure_line(kind):
        return core.FAILURE_LINES.get(kind, core.FAILURE_LINES[core.FAIL_UNKNOWN])

    def exchange_count():
        return _rt.exchanges

    def begin_chat():
        _rt.exchanges = 0
        collect_summary()

    def end_chat():
        maybe_start_summary(force=True)

    def ask_input():
        rv = store.mas_input(
            _("What would you like to say?"),
            length=core.MAX_INPUT_LENGTH,
            screen_kwargs={
                "use_return_button": True,
                "return_button_prompt": _("Never mind"),
                "return_button_value": INPUT_CANCEL,
            },
        )
        if rv == INPUT_CANCEL:
            return None
        rv = core.to_text(rv).strip()
        return rv or None

    # ---- Requests (HTTP + parsing on the worker thread only) ----

    def _ssl_context():
        import ssl
        cafile = None
        certifi_import = store.mas_can_import.certifi
        if certifi_import() and certifi_import.cert_available:
            import certifi
            cafile = certifi.where()
        if cafile:
            try:
                return ssl.create_default_context(cafile=cafile)
            except Exception as exc:
                log.warning("aichat: certifi bundle unusable, using system certs: {0!r}".format(exc))
        return ssl.create_default_context()

    def _make_connection(host, timeout):
        import httplib
        return httplib.HTTPSConnection(host, timeout=timeout, context=_ssl_context())

    def _request_for(body):
        key = get_key()[0]
        request = core.build_request(core.native_str(key), model_id(), body)
        return request

    def https_available():
        if not store.mas_can_import.ssl():
            return False
        import httplib
        return hasattr(httplib, "HTTPSConnection")

    def start_request(user_text):
        if not has_key():
            return core.make_error(core.FAIL_NO_KEY, "no API key")
        if not https_available():
            return core.make_error(core.FAIL_NO_SSL, "MAS ssl module or httplib.HTTPSConnection unavailable")
        collect_summary()
        body = core.build_request_body(
            user_text,
            persistent._aichat_history,
            player=store.player,
            m_name=store.m_name,
            aff_level=affection_level(),
            model_id=model_id(),
            memory=persistent._aichat_memory,
        )
        request = _request_for(body)
        _rt.secrets = tuple(request["secrets"])
        _rt.promise = MASAsyncWrapper(core.perform_request, [request, _make_connection])
        _rt.started = time.time()
        _rt.deadline = _rt.started + core.REQUEST_TIMEOUT
        _rt.promise.start()
        return None

    def wait_tick():
        promise = _rt.promise
        if promise is None or promise.done() or time.time() >= _rt.deadline:
            return True
        return None

    def finish_request():
        promise = _rt.promise
        _rt.promise = None
        if promise is None:
            result = core.make_error(core.FAIL_UNKNOWN, "no request in flight")
        elif promise.done():
            result = promise.get() or core.make_error(core.FAIL_UNKNOWN, "worker returned nothing")
        else:
            result = core.make_error(core.FAIL_TIMEOUT, "no response within {0:.0f}s".format(core.REQUEST_TIMEOUT))
        elapsed = time.time() - _rt.started
        if not result.get("ok"):
            _log_error("aichat: request failed after {0:.1f}s [{1}] model={2} {3}".format(
                elapsed, result.get("kind"), model_id(), result.get("detail")
            ))
        elif result.get("expression_fallback"):
            _log_error("aichat: unknown expression {0!r}; showing reply with {1}, no affection change".format(
                result.get("raw_expression"), core.DEFAULT_EXPRESSION
            ))
        else:
            _log_info("aichat: reply in {0:.1f}s model={1} finish={2}".format(
                elapsed, model_id(), result.get("finish_reason")
            ))
        return result

    def accept_reply(user_text, result):
        history = list(persistent._aichat_history or [])
        history.append({"role": "user", "text": core.to_text(user_text)})
        history.append({"role": "model", "text": result["reply"]})
        if len(history) > core.MAX_STORED_TURNS:
            dropped = len(history) - core.MAX_STORED_TURNS
            dropped += dropped % 2
            log.warning("aichat: memory buffer full, dropping {0} unsummarized lines".format(dropped))
            history = history[dropped:]
            _rt.memory_generation += 1
        persistent._aichat_history = history
        _rt.exchanges += 1
        if result.get("expression_fallback"):
            maybe_start_summary()
            return 0.0
        gained = grant_affection(user_text, result["happiness"])
        maybe_start_summary()
        return gained

    def grant_affection(user_text, happiness):
        amount, reason = tracker.apply(user_text, happiness)
        if amount <= 0.0:
            log.info("aichat: no affection gain ({0})".format(reason))
            return 0.0
        before = store._mas_getAffection()
        store.mas_gainAffection(amount, bypass=False, current_evlabel=AFFECTION_LABEL)
        after = store._mas_getAffection()
        log.info(
            "aichat: affection gain requested {0:.2f} (happiness={1}, {2}); "
            "affection {3:.2f} -> {4:.2f}; session {5:.2f}/{6:.2f}".format(
                amount, happiness, reason, before, after, tracker.total, tracker.session_cap
            )
        )
        return after - before

    def reply_lines(result):
        old_substitutions = renpy.config.old_substitutions
        return [
            core.escape_renpy_text(line, old_substitutions)
            for line in core.split_reply(result["reply"], core.MAX_LINE_CHARS)
        ]

    def display_expression(code):
        if code in valid_expressions:
            return code
        return core.DEFAULT_EXPRESSION

    # ---- Long-term memory (background summaries, applied on the main thread) ----

    def maybe_start_summary(force=False):
        if _rt.summary_promise is not None or not has_key():
            return
        if not https_available():
            return
        history = list(persistent._aichat_history or [])
        threshold = core.HISTORY_TURNS if force else core.SUMMARY_TRIGGER_TURNS
        if len(history) <= threshold:
            return
        count = core.turns_to_summarize(history)
        if count <= 0:
            return
        body = core.build_summary_body(
            persistent._aichat_memory,
            history[:count],
            player=store.player,
            m_name=store.m_name,
            model_id=model_id(),
        )
        request = _request_for(body)
        _rt.summary_count = count
        _rt.summary_generation = _rt.memory_generation
        _rt.summary_promise = MASAsyncWrapper(
            core.perform_request,
            [request, _make_connection, core.parse_summary_response],
        )
        _rt.summary_promise.start()
        _log_info("aichat: summarizing {0} older lines into memory".format(count))

    def collect_summary():
        promise = _rt.summary_promise
        if promise is None or not promise.done():
            return
        _rt.summary_promise = None
        result = promise.get()
        if not result or not result.get("ok"):
            _log_error("aichat: memory summary failed [{0}] {1}".format(
                (result or {}).get("kind"), (result or {}).get("detail")
            ))
            return
        if _rt.summary_generation != _rt.memory_generation:
            log.info("aichat: discarding memory summary made before memories changed")
            return
        history = list(persistent._aichat_history or [])
        persistent._aichat_memory = result["memory"]
        persistent._aichat_history = history[_rt.summary_count:]
        _log_info("aichat: memory updated ({0} characters)".format(len(result["memory"])))

    @store.mas_submod_utils.functionplugin("ch30_loop", priority=100)
    def _collect_summary_in_idle():
        collect_summary()
