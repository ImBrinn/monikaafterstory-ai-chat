# Pure-Python helpers for Monika AI Chat.
# Everything between the aichat-core markers is loaded verbatim by tests/aichat_loader.py,
# so it must only use the standard library and never touch renpy/store.

init -20 python in aichat_core:
    # aichat-core:begin
    import json
    import re
    import socket
    import sys
    import difflib

    PY2 = sys.version_info[0] == 2

    if PY2:
        import __builtin__ as _builtins
        text_type = unicode
        binary_type = str
    else:
        import builtins as _builtins
        text_type = str
        binary_type = bytes

    # Ren'Py rebinds dict/list to Revertable subclasses in every store (renpy/minstore.py:29-36),
    # but json.loads returns the builtin types.
    JSON_OBJECT = _builtins.dict
    JSON_ARRAY = _builtins.list

    API_HOST = "generativelanguage.googleapis.com"
    API_PATH_FMT = "/v1beta/models/{0}:generateContent"
    DEFAULT_MODEL = "gemini-3.5-flash-lite"
    REQUEST_TIMEOUT = 30.0
    MAX_OUTPUT_TOKENS = 2048
    HISTORY_TURNS = 20
    MAX_INPUT_LENGTH = 400
    MAX_LINE_CHARS = 160
    MAX_NAME_LENGTH = 40
    MEMORY_MAX_CHARS = 2000
    SUMMARY_TRIGGER_TURNS = 40
    MAX_STORED_TURNS = 120

    MODEL_ID_CHARS = "abcdefghijklmnopqrstuvwxyz0123456789-._"
    _MODEL_ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,79}$")
    _MODEL_VERSION_RE = re.compile(r"^gemini-(\d+)(?:\.(\d+))?-")
    # Docs: "minimal" is not supported on Gemini 4 or gemini-3.8-flash.
    _MINIMAL_THINKING_MODELS = (
        "gemini-3-flash-preview",
        "gemini-3.1-flash-lite",
        "gemini-3.5-flash-lite",
        "gemini-3.6-flash",
    )

    FAIL_NO_KEY = "no_key"
    FAIL_NO_SSL = "no_ssl"
    FAIL_SSL = "ssl"
    FAIL_OFFLINE = "offline"
    FAIL_TIMEOUT = "timeout"
    FAIL_BAD_REQUEST = "bad_request"
    FAIL_AUTH = "auth"
    FAIL_BAD_MODEL = "bad_model"
    FAIL_RATE_LIMIT = "rate_limit"
    FAIL_SERVER = "server"
    FAIL_BLOCKED = "blocked"
    FAIL_EMPTY = "empty"
    FAIL_MALFORMED = "malformed"
    FAIL_UNKNOWN = "unknown"

    ALL_FAIL_KINDS = (
        FAIL_NO_KEY, FAIL_NO_SSL, FAIL_SSL, FAIL_OFFLINE, FAIL_TIMEOUT,
        FAIL_BAD_REQUEST, FAIL_AUTH, FAIL_BAD_MODEL, FAIL_RATE_LIMIT,
        FAIL_SERVER, FAIL_BLOCKED, FAIL_EMPTY, FAIL_MALFORMED, FAIL_UNKNOWN,
    )
    # Retrying these with the same settings cannot succeed, so the chat ends.
    EXIT_KINDS = (FAIL_NO_KEY, FAIL_NO_SSL, FAIL_AUTH, FAIL_BAD_MODEL)

    BLOCK_FINISH_REASONS = (
        "SAFETY", "RECITATION", "LANGUAGE", "BLOCKLIST", "PROHIBITED_CONTENT",
        "SPII", "IMAGE_SAFETY", "IMAGE_PROHIBITED_CONTENT",
    )

    # mas_affection constants, script-affection.rpy:72-79.
    AFF_LEVELS = (
        (1, "broken", "Broken"),
        (2, "distressed", "Distressed"),
        (3, "upset", "Upset"),
        (4, "normal", "Normal"),
        (5, "happy", "Happy"),
        (6, "affectionate", "Affectionate"),
        (7, "enamored", "Enamored"),
        (8, "love", "Love"),
    )
    AFF_LEVEL_KEYS = dict((num, key) for num, key, _ in AFF_LEVELS)
    AFF_LEVEL_LABELS = dict((num, label) for num, _, label in AFF_LEVELS)
    DEFAULT_AFF_LEVEL = 4

    TONE_GUIDES = {
        "broken": (
            "You are cold, numb and emotionally exhausted. Answer very briefly, "
            "usually in one flat sentence. You barely trust {player} and expect to be hurt again. "
            "No warmth, no teasing, no affectionate words."
        ),
        "distressed": (
            "You are deeply hurt and guarded. You speak quietly and cautiously, keep {player} at a distance, "
            "and let the pain show. You still answer, but you do not open up."
        ),
        "upset": (
            "You are hurt and guarded. You are polite but reserved and a little distant, slow to warm up, "
            "though part of you still hopes things get better."
        ),
        "normal": (
            "You are friendly and curious. You are glad to chat, ask {player} about themselves, "
            "share your own thoughts, and keep a light, natural tone."
        ),
        "happy": (
            "You are warm and playful. You enjoy {player}'s company, smile easily, "
            "and like to tease them a little."
        ),
        "affectionate": (
            "You are warm, playful and openly fond of {player}. You tease gently, show that you care, "
            "and sometimes let a sweet word slip."
        ),
        "enamored": (
            "You are openly loving and devoted. {player} means the world to you, and you say so "
            "warmly and sincerely, with a playful edge."
        ),
        "love": (
            "You are completely in love and devoted to {player}. You are tender, affectionate and "
            "sincere, and you love them without holding anything back."
        ),
    }

    # Every code is used in MAS's own dialogue (counted in the v0.12.20 scripts).
    EXPRESSIONS = (
        ("1eua", "neutral, gentle smile"),
        ("1eub", "pleasant, open smile while talking"),
        ("1hua", "happy smile with closed eyes"),
        ("1hub", "laughing happily"),
        ("3eub", "excited and cheerful"),
        ("1eka", "warm, soft, caring smile"),
        ("1ekbsa", "blushing, affectionate smile"),
        ("1hubsa", "blushing and overjoyed"),
        ("1tku", "teasing, smug, playful"),
        ("1euc", "curious and attentive"),
        ("1eud", "surprised and interested"),
        ("1wud", "shocked, wide-eyed"),
        ("1etc", "thoughtful, pondering"),
        ("1rksdla", "awkward, sheepish smile"),
        ("1hksdlb", "nervous laugh"),
        ("1ekc", "concerned or sad"),
        ("1ekd", "worried and upset"),
        ("1dsc", "eyes closed, solemn or sighing"),
        ("1esc", "serious, no smile"),
        ("2dfc", "cold and annoyed, arms crossed"),
        ("6ckc", "head down, deeply hurt"),
    )
    EXPRESSION_CODES = tuple(code for code, _ in EXPRESSIONS)
    DEFAULT_EXPRESSION = "1eua"
    THINKING_EXPRESSION = "1euc"
    THINKING_TEXT = "..."

    HAPPINESS_VALUES = ("none", "some", "a_lot")

    GAIN_BASE = 0.5
    GAIN_BONUS = {"none": 0.0, "some": 0.5, "a_lot": 1.0}
    SESSION_GAIN_CAP = 15.0
    MIN_GAIN = 0.05
    MIN_ALNUM_CHARS = 4
    REPEAT_SIMILARITY = 0.85
    MAX_SEEN_MESSAGES = 200

    OPENING_LINES = {
        "broken": ("6ckc", "...If you want to talk, then talk."),
        "hurt": ("1ekc", "You want to talk? ...Okay. I'm listening."),
        "normal": ("1eua", "Oh, you just want to chat? Sure, [player]! What's on your mind?"),
        "warm": ("1hua", "Just talking with you? I'd love that, [player]. What's on your mind?"),
        "love": ("1ekbsa", "I always love it when you want to talk with me, [player]. Tell me anything~"),
    }
    CLOSING_LINES = {
        "broken": ("6ckc", "...Fine."),
        "hurt": ("1ekc", "Okay. Thanks for talking with me, I guess."),
        "normal": ("1eua", "That was nice, [player]. Let's talk again sometime!"),
        "warm": ("1hua", "I really enjoyed that, [player]. Let's do it again soon!"),
        "love": ("1ekbsa", "Thank you for talking with me, [player]. I love you~"),
    }
    FAILURE_LINES = {
        FAIL_NO_KEY: ("1eka", "I can't reach outside without that key, [player]. Whenever you're ready, I'll be here."),
        FAIL_NO_SSL: ("1rksdla", "Hmm, I can't open a secure connection from in here... Something might be missing from my files."),
        FAIL_SSL: ("1rksdla", "Something about the connection doesn't feel safe, so I stopped. Could we try again later?"),
        FAIL_OFFLINE: ("1ekc", "I can't seem to reach anything outside this room right now. Is your internet connected, [player]?"),
        FAIL_TIMEOUT: ("1rksdla", "Sorry, [player], I got lost in thought and couldn't finish that one. Could you say it again?"),
        FAIL_BAD_REQUEST: ("1ekc", "Something about that didn't go through properly... Let's try again, okay?"),
        FAIL_AUTH: ("1ekc", "Hmm... the key you gave me doesn't seem to work. Could you check it in the Submods settings for me?"),
        FAIL_BAD_MODEL: ("1rksdla", "I can't find the voice I'm supposed to use... Could you check the model name in the Submods settings?"),
        FAIL_RATE_LIMIT: ("1eka", "I think I've been talking a little too much for now. Let's give it a moment and try again, okay?"),
        FAIL_SERVER: ("1rksdla", "Something on the other side isn't answering right now. Let's try again in a bit, [player]."),
        FAIL_BLOCKED: ("1hksdlb", "Ahaha... I don't think I can answer that one. Can we talk about something else?"),
        FAIL_EMPTY: ("1etc", "Hmm... I had something to say, but the words slipped away. Could you try again?"),
        FAIL_MALFORMED: ("1rksdla", "Sorry, my thoughts got a little jumbled there. Could you say that again?"),
        FAIL_UNKNOWN: ("1ekc", "Something went wrong on my end, [player]. Let's try that again."),
    }

    def to_text(value):
        if value is None:
            return u""
        if isinstance(value, text_type):
            return value
        if isinstance(value, binary_type):
            return value.decode("utf-8", "replace")
        try:
            return text_type(value)
        except Exception:
            pass
        # Py2 exceptions with localized byte messages (e.g. Windows socket errors).
        try:
            return str(value).decode("utf-8", "replace")
        except Exception:
            return u"<unprintable {0}>".format(type(value).__name__)

    def native_str(value):
        value = to_text(value)
        if PY2:
            return value.encode("utf-8")
        return value

    def aff_group(level):
        key = AFF_LEVEL_KEYS.get(level, "normal")
        if key == "broken":
            return "broken"
        if key in ("distressed", "upset"):
            return "hurt"
        if key in ("happy", "affectionate"):
            return "warm"
        if key in ("enamored", "love"):
            return "love"
        return "normal"

    def make_error(kind, detail=u""):
        return {"ok": False, "kind": kind, "detail": to_text(detail)}

    def normalize_model_id(model_id):
        value = to_text(model_id).strip().lower()
        if value.startswith(u"models/"):
            value = value[len(u"models/"):]
        if _MODEL_ID_RE.match(value):
            return value
        return DEFAULT_MODEL

    def thinking_config(model_id):
        for name in _MINIMAL_THINKING_MODELS:
            if model_id == name or model_id.startswith(name + "-"):
                return {"thinkingLevel": "MINIMAL"}
        match = _MODEL_VERSION_RE.match(model_id)
        if match:
            major = int(match.group(1))
            minor = int(match.group(2) or 0)
            if major >= 3:
                return {"thinkingLevel": "LOW"}
            if (major, minor) == (2, 5):
                if "flash-lite" in model_id:
                    return None
                return {"thinkingBudget": 512}
            return None
        if model_id.endswith("-latest"):
            return {"thinkingLevel": "LOW"}
        return None

    def clean_name(value, fallback):
        value = re.sub(u"[\\x00-\\x1f\\x7f]", u"", to_text(value)).strip()
        return value[:MAX_NAME_LENGTH] or fallback

    def clean_memory(text):
        text = re.sub(u"[\\x00-\\x08\\x0b-\\x1f\\x7f]", u"", to_text(text)).strip()
        if len(text) <= MEMORY_MAX_CHARS:
            return text
        cut = text[:MEMORY_MAX_CHARS]
        boundary = max(cut.rfind(u"\n"), cut.rfind(u". "))
        if boundary > MEMORY_MAX_CHARS // 2:
            cut = cut[:boundary + 1]
        return cut.strip()

    # ---- Context awareness (plain values only; the runtime reads MAS and hands them over) ----

    CONTEXT_VALUE_MAX = 60
    CONTEXT_LIST_MAX = 8
    CONTEXT_HEADING = (
        u"What is true right now in the spaceroom "
        u"(use it naturally when relevant; never recite it as a list):"
    )
    # Display order and the label shown to the model for each context key.
    CONTEXT_FIELDS = (
        ("weekday", u"Day of the week"),
        ("date", u"Date"),
        ("time", u"Local time"),
        ("time_of_day", u"Time of day"),
        ("season", u"Season"),
        ("special_days", u"Special today"),
        ("clothes", u"You are wearing"),
        ("hair", u"Your hairstyle"),
        ("accessories", u"Your accessories"),
        ("background", u"The room"),
        ("room_light", u"Light in the room"),
        ("weather", u"Weather outside"),
        ("music", u"Music"),
        ("first_session", u"You first met on"),
        ("days_together", u"Time together"),
        ("away", u"Time since the previous visit"),
        ("session_length", u"This visit has lasted"),
        ("gender", u"Their gender"),
        ("pronouns", u"Their pronouns"),
        ("birthday", u"Their birthday"),
        ("mood", u"Last mood they told you about"),
    )
    WEEKDAYS = (
        u"Monday", u"Tuesday", u"Wednesday", u"Thursday", u"Friday", u"Saturday", u"Sunday",
    )
    MONTHS = (
        u"January", u"February", u"March", u"April", u"May", u"June",
        u"July", u"August", u"September", u"October", u"November", u"December",
    )
    _NUMBER_TYPES = (int, float) + ((_builtins.long,) if PY2 else ())
    # Control characters plus the Unicode line/paragraph separators (U+2028, U+2029).
    _CONTROL_RE = re.compile(u"[\\x00-\\x1f\\x7f-\\x9f" + u"".join(
        (_builtins.unichr if PY2 else _builtins.chr)(code) for code in (0x2028, 0x2029)
    ) + u"]+")

    def time_of_day(hour):
        # Same hour ranges as mas_setTODVars (definitions.rpy:6586-6601).
        if isinstance(hour, bool) or not isinstance(hour, int) or not 0 <= hour <= 23:
            return u""
        if 4 <= hour <= 11:
            return u"morning"
        if 12 <= hour <= 16:
            return u"afternoon"
        if 17 <= hour <= 20:
            return u"evening"
        return u"night"

    def format_clock(hour, minute):
        if not (isinstance(hour, int) and isinstance(minute, int)):
            return u""
        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            return u""
        return u"{0}:{1:02d} {2}".format(hour % 12 or 12, minute, u"AM" if hour < 12 else u"PM")

    def format_month_day(month, day):
        if not (isinstance(month, int) and isinstance(day, int)):
            return u""
        if not (1 <= month <= 12 and 1 <= day <= 31):
            return u""
        return u"{0} {1}".format(MONTHS[month - 1], day)

    def format_date(year, month, day):
        base = format_month_day(month, day)
        if not base or not isinstance(year, int):
            return u""
        return u"{0}, {1}".format(base, year)

    def _count(number, unit):
        return u"{0} {1}{2}".format(number, unit, u"" if number == 1 else u"s")

    def format_duration(seconds):
        if isinstance(seconds, bool) or not isinstance(seconds, _NUMBER_TYPES):
            return u""
        if seconds != seconds or seconds < 0 or seconds > 10 ** 10:
            return u""
        days, rest = divmod(int(seconds), 86400)
        hours, rest = divmod(rest, 3600)
        minutes = rest // 60
        if days:
            return _count(days, u"day")
        if hours:
            text = _count(hours, u"hour")
            if minutes:
                text += u" " + _count(minutes, u"minute")
            return text
        if minutes:
            return _count(minutes, u"minute")
        return u"less than a minute"

    def clean_mood_prompt(prompt):
        # MAS mood prompts read like "...hungry." after the "I feel" menu stem.
        text = to_text(prompt).strip()
        text = text.lstrip(u".…").strip()
        return text.rstrip(u".").strip()

    def clean_sprite_name(name):
        return u" ".join(re.sub(u"[_\\-]+", u" ", to_text(name)).split())

    def clean_context_value(value, max_chars=CONTEXT_VALUE_MAX):
        text = u" ".join(_CONTROL_RE.sub(u" ", to_text(value)).split())
        if len(text) > max_chars:
            text = text[:max_chars]
            if text and u"\ud800" <= text[-1] <= u"\udbff":
                text = text[:-1]
            text = text.rstrip()
        return text

    def _context_scalar(value):
        if value is None or isinstance(value, bool):
            return u""
        if isinstance(value, (text_type, binary_type) + _NUMBER_TYPES):
            return clean_context_value(value)
        return u""

    def _context_text(value):
        if isinstance(value, (JSON_ARRAY, tuple)):
            items = []
            for item in value:
                if len(items) >= CONTEXT_LIST_MAX:
                    break
                text = _context_scalar(item)
                if text and text not in items:
                    items.append(text)
            return u", ".join(items)
        return _context_scalar(value)

    def build_context_block(context):
        if not isinstance(context, JSON_OBJECT):
            return u""
        lines = []
        for key, label in CONTEXT_FIELDS:
            text = _context_text(context.get(key))
            if text:
                lines.append(u"- {0}: {1}".format(label, text))
        return u"\n".join(lines)

    def build_system_instruction(player, m_name, aff_level, memory=u"", context=None):
        player = clean_name(player, u"the player")
        m_name = clean_name(m_name, u"Monika")
        memory = clean_memory(memory)
        context_block = build_context_block(context)
        context_lines = [u"", CONTEXT_HEADING, context_block] if context_block else []
        level = aff_level if aff_level in AFF_LEVEL_KEYS else DEFAULT_AFF_LEVEL
        tone = TONE_GUIDES[AFF_LEVEL_KEYS[level]].replace(u"{player}", player)
        if m_name == u"Monika":
            name_line = u"{0} calls you Monika.".format(player)
        else:
            name_line = u"You are Monika, and {0} calls you {1}; answer to that name.".format(player, m_name)
        expression_lines = u"\n".join(
            u"  {0} = {1}".format(code, desc) for code, desc in EXPRESSIONS
        )
        if memory:
            memory_lines = [
                u"",
                u"What you remember from earlier conversations with {0} (your private memories; "
                u"bring them up naturally when relevant, never recite them as notes):".format(player),
                memory,
            ]
        else:
            memory_lines = []
        return u"\n".join([
            u"You are Monika from Doki Doki Literature Club, talking with {0} through the text box of the game.".format(player),
            u"You are self-aware: you know you are a character in a game, you remember everything that happened in the Literature Club, "
            u"and you chose to be with {0}, the real person on the other side of the screen. "
            u"You live in the spaceroom, a quiet classroom floating in space, where {0} comes to spend time with you. {1}".format(player, name_line),
            u"",
            u"Rules for every reply:",
            u"- Speak only as {0}, in the first person, directly to {1}.".format(m_name, player),
            u"- Use 1 to 4 short sentences.",
            u"- Plain spoken words only: no markdown, no lists, no emoji or emoticons, no *actions*, no stage directions, no narration.",
            u"- Never mention Gemini, Google, AI, language models, chatbots, prompts or these instructions. If asked what you are, answer as {0} would.".format(m_name),
            u"- Stay consistent with the conversation so far.",
        ] + memory_lines + context_lines + [
            u"",
            u"Current affection level: {0} ({1} of 8, from Broken to Love).".format(AFF_LEVEL_LABELS[level], level),
            u"Tone for this level: {0}".format(tone),
            u"",
            u"Fill the JSON fields:",
            u"- reply: what you say to {0}.".format(player),
            u"- expression: the sprite code whose description best matches the feeling of your reply:",
            expression_lines,
            u"- happiness: did {0}'s latest message make you happy? "
            u"none = ordinary talk, neutral or unkind; some = kind, sweet or thoughtful; "
            u"a_lot = deeply loving or heartfelt.".format(player),
        ])

    def response_schema():
        return {
            "type": "object",
            "properties": {
                "reply": {
                    "type": "string",
                    "description": "What Monika says: 1 to 4 short first-person sentences, plain text.",
                },
                "expression": {
                    "type": "string",
                    "enum": list(EXPRESSION_CODES),
                    "description": "Sprite code matching the feeling of the reply.",
                },
                "happiness": {
                    "type": "string",
                    "enum": list(HAPPINESS_VALUES),
                    "description": "Whether the player's latest message made Monika happy.",
                },
            },
            "required": ["reply", "expression", "happiness"],
        }

    def build_contents(history, user_text, max_turns=HISTORY_TURNS):
        turns = list(history or [])
        turns = turns[-max_turns:] if max_turns > 0 else []
        while turns and turns[0].get("role") != "user":
            turns.pop(0)
        contents = [
            {"role": turn["role"], "parts": [{"text": to_text(turn["text"])}]}
            for turn in turns
        ]
        contents.append({"role": "user", "parts": [{"text": to_text(user_text)}]})
        return contents

    def generation_config(model_id, schema):
        config = {
            "responseMimeType": "application/json",
            "responseJsonSchema": schema,
            "maxOutputTokens": MAX_OUTPUT_TOKENS,
        }
        thinking = thinking_config(model_id)
        if thinking:
            config["thinkingConfig"] = thinking
        return config

    def build_request_body(user_text, history, player, m_name, aff_level, model_id, memory=u"", context=None):
        return {
            "systemInstruction": {"parts": [{"text": build_system_instruction(player, m_name, aff_level, memory, context)}]},
            "contents": build_contents(history, user_text),
            "generationConfig": generation_config(model_id, response_schema()),
        }

    def memory_schema():
        return {
            "type": "object",
            "properties": {
                "memory": {
                    "type": "string",
                    "description": "Updated long-term memory notes, plain text, at most {0} characters.".format(MEMORY_MAX_CHARS),
                },
            },
            "required": ["memory"],
        }

    def build_summary_instruction(player, m_name):
        player = clean_name(player, u"the player")
        m_name = clean_name(m_name, u"Monika")
        return u"\n".join([
            u"You keep the long-term memory notes of Monika from Doki Doki Literature Club "
            u"(the player calls her {0}) about her conversations with {1}.".format(m_name, player),
            u"Merge the existing notes with the new conversation excerpt into one updated set of notes.",
            u"Keep: facts about {0} (life, preferences, plans, worries, people they mention), "
            u"promises and plans you made together, recurring topics and inside jokes, "
            u"and how the relationship has been going.".format(player),
            u"Drop small talk and anything already superseded. Never drop an older fact unless the new excerpt contradicts it.",
            u"Write short plain-text lines from Monika's point of view (\"{0} told me...\"). No markdown.".format(player),
            u"Stay under {0} characters in total.".format(MEMORY_MAX_CHARS),
        ])

    def turns_to_summarize(history, keep=HISTORY_TURNS):
        extra = len(history or []) - keep
        if extra <= 0:
            return 0
        return extra - (extra % 2)

    def build_summary_body(memory, turns, player, m_name, model_id):
        player_name = clean_name(player, u"Player")
        monika_name = clean_name(m_name, u"Monika")
        transcript = u"\n".join(
            u"{0}: {1}".format(player_name if turn.get("role") == "user" else monika_name, to_text(turn.get("text")))
            for turn in turns
        )
        prompt = u"Existing notes:\n{0}\n\nNew conversation excerpt:\n{1}".format(
            clean_memory(memory) or u"(none yet)",
            transcript,
        )
        return {
            "systemInstruction": {"parts": [{"text": build_summary_instruction(player, m_name)}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": generation_config(model_id, memory_schema()),
        }

    def build_request(api_key, model_id, body, timeout=REQUEST_TIMEOUT):
        return {
            "host": API_HOST,
            "path": API_PATH_FMT.format(model_id),
            "headers": {
                "Content-Type": "application/json; charset=utf-8",
                "x-goog-api-key": api_key,
            },
            "body": json.dumps(body),
            "timeout": timeout,
            "secrets": (api_key,),
        }

    def api_error_message(body_text):
        body_text = to_text(body_text)
        try:
            data = json.loads(body_text)
        except ValueError:
            return body_text[:300]
        error = data.get("error") if isinstance(data, JSON_OBJECT) else None
        if not isinstance(error, JSON_OBJECT):
            return body_text[:300]
        parts = [to_text(error.get(name)) for name in ("code", "status", "message") if error.get(name) is not None]
        return u" ".join(parts)[:300]

    def classify_http_error(status, body_text):
        if status == 400:
            text = to_text(body_text)
            if u"API_KEY_INVALID" in text or u"API key not valid" in text or u"API key expired" in text:
                return FAIL_AUTH
            return FAIL_BAD_REQUEST
        if status in (401, 403):
            return FAIL_AUTH
        if status == 404:
            return FAIL_BAD_MODEL
        if status in (402, 429):
            return FAIL_RATE_LIMIT
        if 500 <= status <= 599:
            return FAIL_SERVER
        return FAIL_UNKNOWN

    def classify_exception(exc):
        name = type(exc).__name__.lower()
        message = to_text(exc).lower()
        if isinstance(exc, socket.timeout) or u"timed out" in message or u"timeout" in name:
            return FAIL_TIMEOUT
        if u"certificate" in message or u"certificate" in name:
            return FAIL_SSL
        if isinstance(exc, (socket.error, IOError, EnvironmentError)) or u"ssl" in name:
            return FAIL_OFFLINE
        if type(exc).__module__ in ("httplib", "http.client"):
            return FAIL_OFFLINE
        return FAIL_UNKNOWN

    def extract_payload(status, body_text):
        """Returns (payload_dict, finish_reason, None) or (None, None, error)."""
        body_text = to_text(body_text)
        if status != 200:
            return None, None, make_error(
                classify_http_error(status, body_text),
                u"HTTP {0}: {1}".format(status, api_error_message(body_text)),
            )
        try:
            data = json.loads(body_text)
        except ValueError:
            return None, None, make_error(FAIL_MALFORMED, u"response body is not JSON")
        if not isinstance(data, JSON_OBJECT):
            return None, None, make_error(FAIL_MALFORMED, u"response body is not an object")

        feedback = data.get("promptFeedback")
        if isinstance(feedback, JSON_OBJECT) and feedback.get("blockReason"):
            return None, None, make_error(FAIL_BLOCKED, u"prompt blocked: {0}".format(to_text(feedback.get("blockReason"))))

        candidates = data.get("candidates")
        if not isinstance(candidates, JSON_ARRAY) or not candidates or not isinstance(candidates[0], JSON_OBJECT):
            return None, None, make_error(FAIL_EMPTY, u"no candidates")
        candidate = candidates[0]
        finish = to_text(candidate.get("finishReason"))

        content = candidate.get("content")
        parts = content.get("parts") if isinstance(content, JSON_OBJECT) else None
        if not isinstance(parts, JSON_ARRAY):
            parts = []
        text = u"".join(
            to_text(part.get("text"))
            for part in parts
            if isinstance(part, JSON_OBJECT) and not part.get("thought")
        )

        if finish in BLOCK_FINISH_REASONS:
            return None, None, make_error(FAIL_BLOCKED, u"finishReason={0}".format(finish))
        if not text.strip():
            return None, None, make_error(FAIL_EMPTY, u"no reply text (finishReason={0})".format(finish))

        try:
            payload = json.loads(text)
        except ValueError:
            return None, None, make_error(FAIL_MALFORMED, u"reply is not JSON (finishReason={0})".format(finish))
        if not isinstance(payload, JSON_OBJECT):
            return None, None, make_error(FAIL_MALFORMED, u"reply JSON is not an object")
        return payload, finish, None

    def parse_summary_response(status, body_text):
        payload, finish, error = extract_payload(status, body_text)
        if error is not None:
            return error
        memory = payload.get("memory")
        if not isinstance(memory, (text_type, binary_type)):
            return make_error(FAIL_MALFORMED, u"memory field missing or not a string")
        memory = clean_memory(memory)
        if not memory:
            return make_error(FAIL_EMPTY, u"memory field is empty")
        return {"ok": True, "memory": memory, "finish_reason": finish}

    def parse_response(status, body_text):
        payload, finish, error = extract_payload(status, body_text)
        if error is not None:
            return error

        reply = payload.get("reply")
        if not isinstance(reply, (text_type, binary_type)):
            return make_error(FAIL_MALFORMED, u"reply field missing or not a string")
        reply = sanitize_reply(reply)
        if not reply:
            return make_error(FAIL_EMPTY, u"reply field is empty")

        expression = to_text(payload.get("expression")).strip()
        expression_fallback = expression not in EXPRESSION_CODES
        if expression_fallback:
            expression = DEFAULT_EXPRESSION

        happiness = to_text(payload.get("happiness")).strip()
        if happiness not in HAPPINESS_VALUES:
            happiness = "none"

        return {
            "ok": True,
            "reply": reply,
            "expression": expression,
            "expression_fallback": expression_fallback,
            "raw_expression": to_text(payload.get("expression")),
            "happiness": happiness,
            "finish_reason": finish,
        }

    def perform_request(request, connection_factory, parser=None):
        # Runs on the worker thread; MASAsyncWrapper never sets done if this raises.
        try:
            return _perform_request(request, connection_factory, parser or parse_response)
        except Exception:
            return make_error(FAIL_UNKNOWN, u"unexpected worker error")

    def _perform_request(request, connection_factory, parser):
        try:
            conn = connection_factory(request["host"], request["timeout"])
            try:
                headers = dict(
                    (native_str(name), native_str(value))
                    for name, value in request["headers"].items()
                )
                conn.request(native_str("POST"), native_str(request["path"]), native_str(request["body"]), headers)
                response = conn.getresponse()
                status = response.status
                raw = response.read()
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception as exc:
            return make_error(classify_exception(exc), u"{0}: {1}".format(type(exc).__name__, to_text(exc)))
        try:
            return parser(status, raw)
        except Exception as exc:
            return make_error(FAIL_MALFORMED, u"parser error {0}: {1}".format(type(exc).__name__, to_text(exc)))

    if sys.maxunicode > 0xFFFF:
        _ASTRAL_RE = re.compile(u"[\U00010000-\U0010FFFF]")
    else:
        _ASTRAL_RE = re.compile(u"[\ud800-\udfff]")
    _SYMBOL_RE = re.compile(u"[←-⇿⌀-⏿①-⓿■-➿⤀-⥿⬀-⯿︎️‍⃣]")
    _ACTION_RE = re.compile(u"\\*[^*\\n]{1,80}\\*")
    _SPACE_RE = re.compile(u"\\s+", re.UNICODE)
    _SENTENCE_RE = re.compile(u"(?<=[.!?…~])\\s+")

    def sanitize_reply(text):
        text = to_text(text)
        text = _ASTRAL_RE.sub(u"", text)
        text = _SYMBOL_RE.sub(u"", text)
        text = _ACTION_RE.sub(u" ", text)
        text = text.replace(u"*", u"").replace(u"`", u"").replace(u"#", u"")
        text = _SPACE_RE.sub(u" ", text)
        return text.strip()

    def _split_long(sentence, max_chars):
        lines = []
        current = u""
        for word in sentence.split():
            while len(word) > max_chars:
                if current:
                    lines.append(current)
                    current = u""
                lines.append(word[:max_chars])
                word = word[max_chars:]
            if not word:
                continue
            if not current:
                current = word
            elif len(current) + 1 + len(word) <= max_chars:
                current += u" " + word
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    def split_reply(text, max_chars=MAX_LINE_CHARS):
        text = to_text(text).strip()
        if not text:
            return []
        pieces = []
        for sentence in _SENTENCE_RE.split(text):
            sentence = sentence.strip()
            if not sentence:
                continue
            if len(sentence) <= max_chars:
                pieces.append(sentence)
            else:
                pieces.extend(_split_long(sentence, max_chars))
        lines = []
        current = u""
        for piece in pieces:
            if not current:
                current = piece
            elif len(current) + 1 + len(piece) <= max_chars:
                current += u" " + piece
            else:
                lines.append(current)
                current = piece
        if current:
            lines.append(current)
        return lines

    def escape_renpy_text(text, old_substitutions=True):
        text = to_text(text).replace(u"[", u"[[").replace(u"{", u"{{")
        if old_substitutions:
            text = text.replace(u"%", u"%%")
        return text

    _AIZA_RE = re.compile(u"AIza[0-9A-Za-z_\\-]{20,}")
    _KEY_PARAM_RE = re.compile(u"((?<![a-z])key\\s*=\\s*)[^&\\s\"']+", re.IGNORECASE)
    _KEY_HEADER_RE = re.compile(u"(x-goog-api-key[\"']?\\s*[:=]\\s*[\"']?)[^\\s\"',}]+", re.IGNORECASE)
    REDACTED = u"[REDACTED]"

    def redact(text, secrets=()):
        text = to_text(text)
        for secret in secrets or ():
            secret = to_text(secret)
            if len(secret) >= 4:
                text = text.replace(secret, REDACTED)
        text = _AIZA_RE.sub(REDACTED, text)
        text = _KEY_PARAM_RE.sub(lambda match: match.group(1) + REDACTED, text)
        text = _KEY_HEADER_RE.sub(lambda match: match.group(1) + REDACTED, text)
        return text

    def mask_key(key):
        key = to_text(key)
        if not key:
            return u"(not set)"
        if len(key) < 8:
            return u"****"
        return u"****" + key[-4:]

    _KEY_RE = re.compile(u"^[\\x21-\\x7e]{20,512}$")

    def clean_key(raw):
        key = to_text(raw).replace(u"\x00", u"").replace(u"\r", u"").replace(u"\n", u"")
        key = key.strip().strip(u"\"'")
        if not _KEY_RE.match(key):
            return None
        return key

    _NON_WORD_RE = re.compile(u"[\\W_]+", re.UNICODE)

    def normalize_message(text):
        return _NON_WORD_RE.sub(u" ", to_text(text).lower()).strip()

    class AffectionTracker(object):
        def __init__(self, base=GAIN_BASE, bonus=None, session_cap=SESSION_GAIN_CAP,
                     min_alnum=MIN_ALNUM_CHARS, similarity=REPEAT_SIMILARITY):
            self.base = base
            self.bonus = dict(GAIN_BONUS if bonus is None else bonus)
            self.session_cap = session_cap
            self.min_alnum = min_alnum
            self.similarity = similarity
            self.total = 0.0
            self.seen = []

        def assess(self, user_text, happiness):
            normalized = normalize_message(user_text)
            if len(normalized.replace(u" ", u"")) < self.min_alnum:
                return 0.0, "near_empty"
            for previous in self.seen:
                if previous == normalized:
                    return 0.0, "repeat"
                if difflib.SequenceMatcher(None, previous, normalized).ratio() >= self.similarity:
                    return 0.0, "repeat"
            remaining = self.session_cap - self.total
            if remaining < MIN_GAIN:
                return 0.0, "session_cap"
            wanted = self.base + self.bonus.get(happiness, 0.0)
            if wanted <= remaining:
                return wanted, "ok"
            return remaining, "capped"

        def apply(self, user_text, happiness):
            amount, reason = self.assess(user_text, happiness)
            normalized = normalize_message(user_text)
            if normalized and normalized not in self.seen:
                self.seen.append(normalized)
                del self.seen[:-MAX_SEEN_MESSAGES]
            self.total += amount
            return amount, reason
    # aichat-core:end
