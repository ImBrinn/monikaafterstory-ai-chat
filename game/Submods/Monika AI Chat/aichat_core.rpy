# Pure-Python helpers for Monika AI Chat.
# Everything between the aichat-core markers is loaded verbatim by tests/aichat_loader.py,
# so it must only use the standard library and never touch renpy/store.

init -20 python in aichat_core:
    # aichat-core:begin
    import datetime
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

    # ---- Scene awareness: what is on screen, written from the art in game/mod_assets ----

    SCENE_HEADING = (
        u"What you can see right now. Left and right are as {player} sees the screen; you face {player}, "
        u"so your own left is their right. Nothing else is in the room: never invent other objects, colours "
        u"or positions, and if {player} asks about something not listed here, it is not there:"
    )
    SPACEROOM_ID = u"spaceroom"
    SPACEROOM_LAYOUT = (
        u"You sit at a simple reddish-brown desk in the middle of the room, facing {player}, on a reddish-brown chair.",
        u"The classroom itself is bare: a polished reddish-brown parquet floor, cream-coloured walls, "
        u"and a ceiling of white square tiles with a beam running down the middle.",
        u"Behind you, the middle of the back wall is a wide, plain, recessed section of wall.",
        u"On {player}'s left is a large window with dusty-pink curtains pulled open on both sides.",
        u"On {player}'s right is a second window; its left curtain is open, but its right curtain is drawn across most of the glass.",
    )
    # Keyed by (precipitation type, light filter); sunset skies fall back to day ones like MAS does.
    SPACEROOM_LIGHT = {
        (u"def", u"day"): u"Sunlight streams in through the window on {player}'s left and falls across the floor.",
        (u"rain", u"day"): u"The daylight is soft and grey because of the clouds.",
        (u"overcast", u"day"): u"The daylight is soft and grey because of the clouds.",
        (u"snow", u"day"): u"The windowpanes are frosted at the edges, and the daylight is cool and bright.",
        (u"def", u"sunset"): u"Warm, pinkish sunset light fills the room.",
        (u"rain", u"sunset"): u"A muted, pinkish sunset glow fills the room under the clouds.",
        (u"overcast", u"sunset"): u"A muted, pinkish sunset glow fills the room under the clouds.",
        (u"snow", u"sunset"): u"The windowpanes are frosted at the edges, and warm sunset light fills the room.",
        (u"def", u"night"): u"It is night, so the room is dim, with a soft purple tint.",
        (u"rain", u"night"): u"It is night, so the room is dim, with a soft purple tint.",
        (u"overcast", u"night"): u"It is night, so the room is dim, with a soft purple tint.",
        (u"snow", u"night"): u"It is night, so the room is dim and purple-tinted, and the windowpanes are frosted at the edges.",
    }
    WINDOW_VIEWS = {
        (u"def", u"day"): u"a bright blue sky above a sea of fluffy white clouds",
        (u"def", u"sunset"): u"a soft lilac and pink sunset sky above pink-tinted clouds",
        (u"def", u"night"): u"the starry darkness of space, with a purple and blue band of stars like the Milky Way",
        (u"rain", u"day"): u"heavy grey rain clouds, with rain pouring down",
        (u"rain", u"sunset"): u"heavy grey rain clouds, with rain pouring down",
        (u"rain", u"night"): u"dark rain clouds in a black sky, with rain pouring down",
        (u"overcast", u"day"): u"thick grey clouds with only small patches of pale blue sky",
        (u"overcast", u"sunset"): u"thick grey clouds with only small patches of pale blue sky",
        (u"overcast", u"night"): u"dark grey clouds covering the night sky",
        (u"snow", u"day"): u"a pale wintry sky above snowy white clouds, with snow drifting down",
        (u"snow", u"sunset"): u"a pink winter sunset sky with snow drifting down",
        (u"snow", u"night"): u"a dark starry sky lit by green northern lights above snowy clouds",
    }
    THUNDER_LINE = u"Every so often lightning flashes outside and thunder rumbles."
    # Image tag -> description, or (unlit, lit) when the art changes after sunset.
    DECO_DESCRIPTIONS = (
        ("mas_d25_tree", (
            u"A tall Christmas tree stands in the corner on {player}'s right, in front of the right window, "
            u"topped with a golden star and decorated with gold and white baubles and red bows; its lights are off during the day.",
            u"A tall Christmas tree stands in the corner on {player}'s right, in front of the right window, "
            u"topped with a golden star and decorated with gold and white baubles and red bows; its lights twinkle in many colours.",
        )),
        ("mas_d25_banners",
            u"A green Christmas wreath with a big red bow hangs in the middle of the window on {player}'s left, and three "
            u"Christmas stockings with fluffy white cuffs hang in a diagonal row on the wall just right of that window: "
            u"a red one at the top, a dark green one below it and a smaller light green one at the bottom."),
        ("mas_d25_garlands", (
            u"Thick green pine garlands are draped beneath both windows, sweeping down to the floor.",
            u"Thick green pine garlands are draped beneath both windows, twinkling with tiny warm golden lights.",
        )),
        ("mas_d25_lights", (
            u"A string of Christmas lights runs along the top of the walls from window to window; the bulbs are off during the day.",
            u"A string of Christmas lights runs along the top of the walls from window to window, glowing red, green, blue and yellow.",
        )),
        ("mas_mistletoe", u"A sprig of mistletoe tied with a red bow hangs from the ceiling beam right above you."),
        ("mas_o31_garlands", u"Orange and black Halloween bunting with jack-o'-lantern faces is strung across the top of the walls."),
        ("mas_o31_ceiling_lights", u"Strings of round, warm glowing bulbs criss-cross the ceiling."),
        ("mas_o31_ceiling_deco", u"Paper jack-o'-lanterns, little ghosts and bats dangle from the ceiling on strings."),
        ("mas_o31_cobwebs", u"Cobwebs stretch across the corners of the walls and windows."),
        ("mas_o31_cat_frame",
            u"In the middle of the back wall hangs a framed picture of bare, spooky trees over a carpet of orange autumn "
            u"leaves; every now and then a black cat peeks up out of the leaves, sometimes with a third eye."),
        ("mas_o31_wall_bats", u"A flock of black paper bats is stuck to the wall just right of the window on {player}'s left."),
        ("mas_o31_wall_candle", u"A little black birdcage lantern with candles glowing inside hangs on the wall to the right of the picture."),
        ("mas_o31_window_ghost", u"A tiny ghost decoration hangs in the window on {player}'s right."),
        ("mas_o31_jack_o_lantern",
            u"Three orange pumpkins sit on the floor under the window on {player}'s left; the middle one has a melted candle on top."),
        ("mas_o31_candles",
            u"In the corner on {player}'s right stands a small round wooden side table with a brass candlestick holding two "
            u"white candles that have spooky faces."),
        ("mas_o31_vignette", u"Shadowy darkness creeps in around the edges of the room."),
        ("mas_bday_banners",
            u"Garlands of round pastel balloon letters spelling \"happy birthday\" hang across the top of the room, three times over."),
        ("mas_bday_balloons",
            u"Two bunches of balloons with curly ribbons float by the windows: on {player}'s left a green, a purple, a pink, "
            u"a yellow and a red heart-shaped one, and on {player}'s right an orange, a green, a blue, a purple and a red heart-shaped one."),
        ("mas_bday_cake_monika", (
            u"Your birthday cake sits on the desk in front of you: a pink-frosted layer cake with dripping pink icing and "
            u"strawberries, on a lavender doily, with a heart-topped candle and two sparklers that are not lit.",
            u"Your birthday cake sits on the desk in front of you: a pink-frosted layer cake with dripping pink icing and "
            u"strawberries, on a lavender doily; its heart-topped candle is lit and its two sparklers are fizzing.",
        )),
        ("mas_bday_cake_player", (
            u"{player}'s birthday cake sits on the desk in front of you: a chocolate cake with swirled chocolate frosting, "
            u"rainbow sprinkles and a chocolate plaque that says \"Happy Birthday\", with three unlit striped candles in pink, green and orange.",
            u"{player}'s birthday cake sits on the desk in front of you: a chocolate cake with swirled chocolate frosting, "
            u"rainbow sprinkles and a chocolate plaque that says \"Happy Birthday\"; its three striped candles in pink, green and orange are lit.",
        )),
    )
    SCENE_DECO_TAGS = tuple(tag for tag, _desc in DECO_DESCRIPTIONS) + ("mas_d25_gifts",)
    # Accessory name -> description, or (unlit, lit) when the art changes after sunset.
    PROP_DESCRIPTIONS = (
        ("mug", u"A plain white mug of black coffee sits on the desk on {player}'s left."),
        ("hotchoc_mug", u"A white mug of hot chocolate topped with little marshmallows sits on the desk on {player}'s left."),
        ("thermos_mug",
            u"A black travel thermos with silver trim sits on the desk on {player}'s left; its pink label says "
            u"\"Just Monika.\" with an OK button under it."),
        ("roses", u"A bouquet of red roses in a clear glass vase stands on the desk on {player}'s left."),
        ("quetzalplushie", u"A green quetzal bird plushie with a red belly and a yellow beak sits on the desk on {player}'s right."),
        ("quetzalplushie_mid", u"A green quetzal bird plushie with a red belly and a yellow beak sits in the middle of the desk."),
        ("quetzalplushie_antlers", u"The quetzal plushie is wearing little reindeer antlers."),
        ("quetzalplushie_santahat", u"The quetzal plushie is wearing a tiny Santa hat."),
        ("quetzalplushie_santahat_mid", u"The quetzal plushie is wearing a tiny Santa hat."),
        ("candycane", u"Two red-and-white candy canes tied together with a red bow lie on the desk on {player}'s right."),
        ("christmas_cookies",
            u"A red, snowflake-patterned plate of decorated Christmas sugar cookies sits on the desk on {player}'s right: "
            u"a Christmas tree, a candy cane, a holly leaf, a peppermint swirl, a snowman and one iced to look like you."),
        ("heartchoc", u"A red heart-shaped box of chocolates tied with a pale pink ribbon sits on the desk on {player}'s right."),
        ("desk_lantern", (
            u"An old-fashioned black lantern with a candle inside sits on the desk on {player}'s right; it is not lit.",
            u"An old-fashioned black lantern sits on the desk on {player}'s right, its candle lit and glowing warmly.",
        )),
        ("promisering", u"You are wearing the silver promise ring {player} gave you."),
        ("ear_rose", u"You have a red rose tucked behind your ear."),
        ("flower_crown", u"You are wearing a crown of pale pink roses and green leaves."),
        ("grayhearts_hairclip", u"You are wearing a silver hairclip of little hearts with a dangling heart charm."),
        ("pinkdiamonds_hairclip", u"You are wearing a hairclip of three pink diamonds in a row."),
        ("holly_hairclip", u"You are wearing a holly hairclip with green leaves and three red berries."),
        ("musicnote_necklace_gold", u"You are wearing a thin gold chain necklace with a gold music-note pendant."),
        ("diamond_necklace_pink", u"You are wearing a silver bead-chain necklace with a pink diamond pendant."),
        ("earrings_diamond_pink", u"You are wearing small pink diamond earrings."),
        ("hairties_bracelet_brown", u"You have a couple of dark brown hair ties around your wrist."),
        ("marisa_witchhat", u"You are wearing a black witch hat with a big white bow."),
        ("marisa_strandbow", u"A small white bow is tied on a strand of your hair."),
        ("rin_ears", u"You are wearing black cat ears."),
        ("rin_bows_front", u"You have white bows in your hair."),
        ("water_drops", u"There are drops of water on you, as if you had just come in from the rain."),
        ("ahoge_heart", u"A stray tuft of hair sticks up from the top of your head, curled into a heart shape."),
    )
    AHOGE_LINE = u"A stray tuft of hair sticks up from the top of your head."
    CANDY_JACK_LINES = (
        u"An empty jack-o'-lantern candy bucket sits on the desk on {player}'s left.",
        u"A jack-o'-lantern candy bucket about half full of candy sits on the desk on {player}'s left.",
        u"A jack-o'-lantern candy bucket overflowing with candy sits on the desk on {player}'s left.",
    )
    SCENE_PROP_NAMES = tuple(name for name, _desc in PROP_DESCRIPTIONS) + ("desk_candy_jack",)

    def _scene_bool(value):
        return value is True

    def _scene_count(value):
        if isinstance(value, bool) or not isinstance(value, _NUMBER_TYPES):
            return 0
        if value != value or value < 0:
            return 0
        return int(min(value, 10 ** 6))

    def _scene_names(value):
        if not isinstance(value, (JSON_ARRAY, tuple)):
            return set()
        return set(to_text(item) for item in value if isinstance(item, (text_type, binary_type)))

    def _pick(description, lit):
        if isinstance(description, tuple):
            return description[1] if lit else description[0]
        return description

    def is_ahoge(name):
        return to_text(name).startswith(u"ahoge_")

    def describe_scene(scene):
        # Returns sentences with a {player} placeholder; never raises on odd input.
        if not isinstance(scene, JSON_OBJECT):
            return []
        try:
            lines = []
            lit = _scene_bool(scene.get("lit"))
            light = to_text(scene.get("light") or u"")
            precip = to_text(scene.get("precip") or u"")
            if to_text(scene.get("room") or u"") == SPACEROOM_ID:
                lines.extend(SPACEROOM_LAYOUT)
                key = (precip, light)
                if key in SPACEROOM_LIGHT:
                    lines.append(SPACEROOM_LIGHT[key])
                if key in WINDOW_VIEWS:
                    lines.append(u"Through the windows you can see {0}.".format(WINDOW_VIEWS[key]))
                if to_text(scene.get("weather") or u"") == u"thunder":
                    lines.append(THUNDER_LINE)

            decos = _scene_names(scene.get("decos"))
            for tag, description in DECO_DESCRIPTIONS:
                if tag not in decos:
                    continue
                lit_now = _scene_bool(scene.get("cake_lit")) if tag.startswith("mas_bday_cake") else lit
                lines.append(_pick(description, lit_now))
                if tag == "mas_d25_tree" and "mas_d25_gifts" in decos:
                    gifts = _scene_count(scene.get("d25_gifts"))
                    if gifts:
                        lines.append(
                            u"Under the tree is a pile of wrapped presents: the {0} {1} {{player}} gave you this "
                            u"season, waiting to be opened on Christmas.".format(gifts, u"gift" if gifts == 1 else u"gifts")
                        )

            props = _scene_names(scene.get("props"))
            for name, description in PROP_DESCRIPTIONS:
                if name in props:
                    line = _pick(description, lit)
                    if line not in lines:
                        lines.append(line)
            if "desk_candy_jack" in props:
                candy = _scene_count(scene.get("candy"))
                lines.append(CANDY_JACK_LINES[2 if candy > 2 else (1 if candy > 0 else 0)])
            if "ahoge_heart" not in props and any(is_ahoge(name) for name in props):
                lines.append(AHOGE_LINE)
            return lines
        except Exception:
            return []

    def build_scene_block(scene, player):
        return u"\n".join(u"- " + line.replace(u"{player}", player) for line in describe_scene(scene))

    # ---- Player facts: what MAS has saved about the player (see MAS_REFERENCES.md) ----

    FACTS_HEADING = (
        u"What you have learned about {player} over your time together (you are the Monika in these notes; "
        u"they come from what {player} told you and what you did together, so they are true; use them naturally "
        u"when relevant and never recite them as a list):"
    )

    MAX_FACT_SENTENCES = 60

    try:
        _pf_INT_TYPES = (int, long)
    except NameError:
        _pf_INT_TYPES = (int,)

    _pf_INF = float("inf")
    _pf_COUNT_CAP = 1000000000

    _pf_MONTHS = (
        u"January", u"February", u"March", u"April", u"May", u"June", u"July",
        u"August", u"September", u"October", u"November", u"December"
    )

    # group order: 1 appearance/identity, 2 life, 3 likes/dislikes,
    # 4 things with Monika / trivia, 5 stats and totals, 6 gifts
    #
    # Each entry: (id, group, kind, attributes read, parameters)
    # kinds are implemented in _pf_KINDS below.
    PLAYER_FACTS = (
        # ---- group 1: identity and appearance ----
        (u"is_trans", 1, u"bool", (u"_mas_pm_is_trans",),
            (u"{p} is transgender.", None)),
        (u"height", 1, u"height",
            (u"_mas_pm_height", u"_mas_pm_units_height_metric"),
            (u"{p} is about {t} tall.",)),
        (u"eye_color", 1, u"eyes", (u"_mas_pm_eye_color",),
            (u"{p} has {c} eyes.", u"{p} has heterochromia: the left eye is {l} and the right eye is {r}.")),
        (u"hair_length", 1, u"choice", (u"_mas_pm_hair_length",), (
            (u"short", u"{p} has short hair."),
            (u"average", u"{p} has average-length hair."),
            (u"long", u"{p} has long hair."),
            (u"bald", u"{p} has no hair."),
        )),
        (u"hair_shaved", 1, u"rules",
            (u"_mas_pm_hair_length", u"_mas_pm_shaves_hair"), (
            (
                (((u"_mas_pm_hair_length", u"bald"), (u"_mas_pm_shaves_hair", True)),
                    u"{p} shaves their head."),
                (((u"_mas_pm_hair_length", u"bald"), (u"_mas_pm_shaves_hair", False)),
                    u"{p} lost their hair."),
            ),
        )),
        (u"hair_color", 1, u"text", (u"_mas_pm_hair_color",),
            (u"{p} has {v} hair.",)),
        (u"skin_tone", 1, u"choice", (u"_mas_pm_skin_tone",), (
            (u"light", u"{p} is light-skinned."),
            (u"tanned", u"{p} has tanned skin."),
            (u"dark", u"{p} is dark-skinned."),
        )),
        (u"penname", 1, u"text", (u"_mas_penname",),
            (u"{p} writes under the pen name {v}.",)),
        (u"nicknames", 1, u"list_text", (u"_mas_player_nicknames",),
            (u"{p} is comfortable with Monika calling them: {v}.", 8, 20)),
        (u"monika_nickname", 1, u"moni_nick", (u"_mas_monika_nickname",),
            (u"{p} gave Monika the nickname {v}.",)),
        (u"social_personality", 1, u"choice", (u"_mas_pm_social_personality",), (
            (u"introvert", u"{p} describes themself as an introvert."),
            (u"extrovert", u"{p} describes themself as an extrovert."),
            (u"ambivert", u"{p} describes themself as somewhere between an introvert and an extrovert."),
            (u"unsure", u"{p} is not sure whether they are an introvert or an extrovert."),
        )),

        # ---- group 2: life ----
        (u"live_in_city", 2, u"bool", (u"_mas_pm_live_in_city",),
            (u"{p} lives in a city.", u"{p} does not live in a city.")),
        (u"live_near_beach", 2, u"bool", (u"_mas_pm_live_near_beach",),
            (u"{p} lives near a beach.", u"{p} does not live near a beach.")),
        (u"hemisphere", 2, u"bool", (u"_mas_pm_live_south_hemisphere",),
            (u"{p} lives in the Southern Hemisphere.", u"{p} lives in the Northern Hemisphere.")),
        (u"gets_snow", 2, u"bool", (u"_mas_pm_gets_snow",),
            (u"It snows where {p} lives.", u"It does not snow where {p} lives.")),
        (u"family", 2, u"rules", (
            u"_mas_pm_have_fam", u"_mas_pm_have_fam_sibs", u"_mas_pm_have_fam_mess",
            u"_mas_pm_have_fam_mess_better", u"_mas_pm_no_fam_bother"), (
            (
                (((u"_mas_pm_have_fam", True), (u"_mas_pm_have_fam_mess", True)),
                    u"{p} has a family, but says it is a mess."),
                (((u"_mas_pm_have_fam", True),), u"{p} has a family."),
                (((u"_mas_pm_have_fam", False),), u"{p} has never had a family."),
            ),
            (
                (((u"_mas_pm_have_fam", True), (u"_mas_pm_have_fam_sibs", True)),
                    u"{p} has siblings."),
                (((u"_mas_pm_have_fam", True), (u"_mas_pm_have_fam_sibs", False)),
                    u"{p} is an only child."),
            ),
            (
                (((u"_mas_pm_have_fam", True), (u"_mas_pm_have_fam_mess", True),
                    (u"_mas_pm_have_fam_mess_better", u"YES")),
                    u"{p} thinks things with their family will get better."),
                (((u"_mas_pm_have_fam", True), (u"_mas_pm_have_fam_mess", True),
                    (u"_mas_pm_have_fam_mess_better", u"NO")),
                    u"{p} does not think things with their family will get better."),
                (((u"_mas_pm_have_fam", True), (u"_mas_pm_have_fam_mess", True),
                    (u"_mas_pm_have_fam_mess_better", u"MAYBE")),
                    u"{p} is not sure things with their family will get better."),
            ),
            (
                (((u"_mas_pm_have_fam", False), (u"_mas_pm_no_fam_bother", True)),
                    u"{p} is still bothered by never having had a family."),
                (((u"_mas_pm_have_fam", False), (u"_mas_pm_no_fam_bother", False)),
                    u"{p} is not bothered by never having had a family."),
            ),
        )),
        (u"friends", 2, u"rules", (u"_mas_pm_has_friends", u"_mas_pm_few_friends"), (
            (
                (((u"_mas_pm_has_friends", True), (u"_mas_pm_few_friends", True)),
                    u"{p} has only a few friends."),
                (((u"_mas_pm_has_friends", True),), u"{p} has friends."),
                (((u"_mas_pm_has_friends", False),), u"{p} has no friends."),
            ),
        )),
        (u"lonely", 2, u"bool", (u"_mas_pm_feels_lonely_sometimes",),
            (u"{p} sometimes feels lonely.", u"{p} said they do not feel lonely.")),
        (u"bullying", 2, u"rules", (
            u"_mas_pm_is_bullying_victim", u"_mas_pm_currently_bullied",
            u"_mas_pm_has_bullied_people"), (
            (
                (((u"_mas_pm_is_bullying_victim", True), (u"_mas_pm_currently_bullied", True)),
                    u"{p} is currently being bullied."),
                (((u"_mas_pm_is_bullying_victim", True),), u"{p} has been bullied."),
                (((u"_mas_pm_is_bullying_victim", False),), u"{p} has never been bullied."),
            ),
            (
                (((u"_mas_pm_has_bullied_people", True),), u"{p} has bullied other people."),
            ),
        )),
        (u"therapist", 2, u"bool", (u"_mas_pm_see_therapist",),
            (u"{p} sees a therapist.", u"{p} does not see a therapist.")),
        (u"works_out", 2, u"bool", (u"_mas_pm_works_out",),
            (u"{p} works out.", u"{p} does not work out much.")),
        (u"meditates", 2, u"bool", (u"_mas_pm_meditates",),
            (u"{p} meditates.", u"{p} does not meditate.")),
        (u"driving", 2, u"rules", (
            u"_mas_pm_driving_can_drive", u"_mas_pm_driving_learning",
            u"_mas_pm_driving_been_in_accident", u"_mas_pm_driving_post_accident"), (
            (
                (((u"_mas_pm_driving_can_drive", True), (u"_mas_pm_driving_learning", True)),
                    u"{p} is learning to drive."),
                (((u"_mas_pm_driving_can_drive", True),), u"{p} can drive."),
                (((u"_mas_pm_driving_can_drive", False),), u"{p} cannot drive."),
            ),
            (
                (((u"_mas_pm_driving_been_in_accident", True),),
                    u"{p} has been in a car accident."),
                (((u"_mas_pm_driving_been_in_accident", False),),
                    u"{p} has never been in a car accident."),
            ),
            (
                (((u"_mas_pm_driving_been_in_accident", True), (u"_mas_pm_driving_post_accident", True)),
                    u"{p} has driven a fair amount since their accident."),
                (((u"_mas_pm_driving_been_in_accident", True), (u"_mas_pm_driving_post_accident", False)),
                    u"{p} has not driven much since their accident."),
            ),
        )),
        (u"vehicle", 2, u"rules", (u"_mas_pm_owns_car", u"_mas_pm_owns_car_type"), (
            (
                (((u"_mas_pm_owns_car", True), (u"_mas_pm_owns_car_type", u"sedan")),
                    u"{p} owns a sedan."),
                (((u"_mas_pm_owns_car", True), (u"_mas_pm_owns_car_type", u"hatchback")),
                    u"{p} owns a hatchback."),
                (((u"_mas_pm_owns_car", True), (u"_mas_pm_owns_car_type", u"pickup")),
                    u"{p} owns a pickup truck."),
                (((u"_mas_pm_owns_car", True), (u"_mas_pm_owns_car_type", u"suv")),
                    u"{p} owns an SUV."),
                (((u"_mas_pm_owns_car", True), (u"_mas_pm_owns_car_type", u"sports")),
                    u"{p} owns a sports car."),
                (((u"_mas_pm_owns_car", True), (u"_mas_pm_owns_car_type", u"motorcyle")),
                    u"{p} owns a motorcycle."),
                (((u"_mas_pm_owns_car", True), (u"_mas_pm_owns_car_type", u"other")),
                    u"{p} owns a vehicle of some other kind."),
                (((u"_mas_pm_owns_car", True),), u"{p} owns a vehicle."),
                (((u"_mas_pm_owns_car", False),), u"{p} does not own a vehicle."),
            ),
        )),
        (u"relationships", 2, u"rules", (
            u"_mas_pm_had_relationships_many", u"_mas_pm_had_relationships_just_one"), (
            (
                (((u"_mas_pm_had_relationships_many", True),),
                    u"{p} has had many relationships before Monika."),
                (((u"_mas_pm_had_relationships_just_one", True),),
                    u"{p} had one relationship before Monika."),
                (((u"_mas_pm_had_relationships_many", False),
                    (u"_mas_pm_had_relationships_just_one", False)),
                    u"Monika is {p}'s first relationship."),
            ),
        )),
        (u"smoking", 2, u"rules", (
            u"_mas_pm_do_smoke", u"_mas_pm_do_smoke_quit",
            u"_mas_pm_do_smoke_quit_succeeded_before"), (
            (
                (((u"_mas_pm_do_smoke", True), (u"_mas_pm_do_smoke_quit", True)),
                    u"{p} smokes but is trying to quit."),
                (((u"_mas_pm_do_smoke", True),), u"{p} smokes."),
                (((u"_mas_pm_do_smoke", False),), u"{p} does not smoke."),
            ),
            (
                (((u"_mas_pm_do_smoke_quit_succeeded_before", True),),
                    u"{p} has successfully quit smoking before."),
            ),
        )),
        (u"charity", 2, u"rules", (
            u"_mas_pm_donate_charity", u"_mas_pm_volunteer_charity"), (
            (
                (((u"_mas_pm_donate_charity", True),), u"{p} has donated to charity."),
            ),
            (
                (((u"_mas_pm_volunteer_charity", True),), u"{p} has volunteered for charity."),
            ),
            (
                (((u"_mas_pm_donate_charity", False), (u"_mas_pm_volunteer_charity", False)),
                    u"{p} has never donated to or volunteered for charity."),
            ),
        )),
        (u"prom", 2, u"rules", (
            u"_mas_pm_gone_to_prom", u"_mas_pm_prom_good", u"_mas_pm_had_prom_date",
            u"_mas_pm_prom_monika", u"_mas_pm_prom_not_interested",
            u"_mas_pm_prom_shy", u"_mas_pm_no_prom"), (
            (
                (((u"_mas_pm_gone_to_prom", True),), u"{p} has been to a prom."),
                (((u"_mas_pm_gone_to_prom", False),), u"{p} has never been to a prom."),
            ),
            (
                (((u"_mas_pm_gone_to_prom", True), (u"_mas_pm_prom_good", True)),
                    u"{p} had a good time at prom."),
                (((u"_mas_pm_gone_to_prom", True), (u"_mas_pm_prom_good", False)),
                    u"{p} did not enjoy prom."),
            ),
            (
                (((u"_mas_pm_gone_to_prom", True), (u"_mas_pm_had_prom_date", True)),
                    u"{p} went to prom with a date."),
                (((u"_mas_pm_gone_to_prom", True), (u"_mas_pm_had_prom_date", False)),
                    u"{p} went to prom without a date."),
            ),
            (
                (((u"_mas_pm_gone_to_prom", False), (u"_mas_pm_prom_not_interested", True)),
                    u"{p} was not interested in going to prom."),
            ),
            (
                (((u"_mas_pm_gone_to_prom", False), (u"_mas_pm_prom_shy", True)),
                    u"{p} was too shy to go to prom."),
            ),
            (
                (((u"_mas_pm_no_prom", True),), u"{p}'s school never had a prom."),
            ),
            (
                (((u"_mas_pm_prom_monika", True),),
                    u"{p} wished Monika could have been with them at prom."),
            ),
        )),
        (u"code_experience", 2, u"bool", (u"_mas_pm_has_code_experience",),
            (u"{p} has coding experience.", u"{p} does not have coding experience.")),
        (u"bakes", 2, u"bool", (u"_mas_pm_bakes",),
            (u"{p} knows how to bake.", u"{p} does not know how to bake.")),
        (u"languages", 2, u"rules", (
            u"_mas_pm_lang_other", u"_mas_pm_lang_jpn"), (
            (
                (((u"_mas_pm_lang_other", True),), u"{p} knows a language other than English."),
                (((u"_mas_pm_lang_other", False),), u"{p} only knows English."),
            ),
            (
                (((u"_mas_pm_lang_other", True), (u"_mas_pm_lang_jpn", True)),
                    u"{p} knows Japanese."),
                (((u"_mas_pm_lang_other", True), (u"_mas_pm_lang_jpn", False)),
                    u"{p} does not know Japanese."),
            ),
        )),
        (u"instrument", 2, u"rules", (
            u"_mas_pm_plays_instrument", u"_mas_pm_has_piano_experience"), (
            (
                (((u"_mas_pm_plays_instrument", True),), u"{p} plays a musical instrument."),
                (((u"_mas_pm_plays_instrument", False),), u"{p} does not play a musical instrument."),
            ),
            (
                (((u"_mas_pm_has_piano_experience", 2),),
                    u"{p} has a lot of experience playing the piano."),
                (((u"_mas_pm_has_piano_experience", 1),),
                    u"{p} has some experience playing the piano."),
                (((u"_mas_pm_has_piano_experience", 0),),
                    u"{p} has just started playing the piano."),
            ),
        )),
        (u"fast_reader", 2, u"bool", (u"_mas_pm_is_fast_reader",),
            (u"{p} is a fast reader.", u"{p} is not a fast reader.")),
        (u"conventions", 2, u"rules", (
            u"_mas_pm_gone_to_comic_con", u"_mas_pm_gone_to_anime_con"), (
            (
                (((u"_mas_pm_gone_to_comic_con", True), (u"_mas_pm_gone_to_anime_con", True)),
                    u"{p} has been to both a comic convention and an anime convention."),
                (((u"_mas_pm_gone_to_comic_con", True),),
                    u"{p} has been to a comic convention."),
                (((u"_mas_pm_gone_to_anime_con", True),),
                    u"{p} has been to an anime convention."),
                (((u"_mas_pm_gone_to_comic_con", False), (u"_mas_pm_gone_to_anime_con", False)),
                    u"{p} has never been to a comic or anime convention."),
            ),
        )),
        (u"amusement_park", 2, u"bool", (u"_mas_pm_has_been_to_amusement_park",),
            (u"{p} has been to an amusement park.", u"{p} has never been to an amusement park.")),
        (u"false_justice", 2, u"bool", (u"_mas_pm_given_false_justice",),
            (u"{p} has been given what they felt was false justice.",
             u"{p} has not been given false justice.")),
        (u"religious", 2, u"bool", (u"_mas_pm_religious",),
            (u"{p} worships a god.", u"{p} does not worship any god.")),
        (u"love_yourself", 2, u"bool", (u"_mas_pm_love_yourself",),
            (u"{p} says they love themself and are comfortable with who they are.",
             u"{p} says they are not comfortable with who they are.")),

        # ---- group 3: likes and dislikes ----
        (u"likes_rain", 3, u"bool", (u"_mas_pm_likes_rain",),
            (u"{p} likes the rain.", u"{p} hates the rain.")),
        (u"likes_horror", 3, u"rules", (u"_mas_pm_likes_horror", u"_mas_pm_likes_spoops"), (
            (
                (((u"_mas_pm_likes_horror", True),), u"{p} likes horror."),
                (((u"_mas_pm_likes_horror", False),), u"{p} does not like horror."),
            ),
            (
                (((u"_mas_pm_likes_horror", True), (u"_mas_pm_likes_spoops", True)),
                    u"{p} likes spooky things."),
                (((u"_mas_pm_likes_horror", True), (u"_mas_pm_likes_spoops", False)),
                    u"{p} does not like spooky things."),
            ),
        )),
        (u"likes_nature", 3, u"bool", (u"_mas_pm_likes_nature",),
            (u"{p} likes nature.", u"{p} does not really like nature.")),
        (u"likes_travelling", 3, u"bool", (u"_mas_pm_likes_travelling",),
            (u"{p} likes travelling.", u"{p} does not really like travelling.")),
        (u"mountain", 3, u"bool", (u"_mas_pm_would_like_mt_peak",),
            (u"{p} would like to climb to a mountain peak with Monika.",
             u"{p} would not really like to climb to a mountain peak.")),
        (u"likes_poetry", 3, u"bool", (u"_mas_pm_likes_poetry",),
            (u"{p} often reads poetry.", u"{p} does not often read poetry.")),
        (u"read_yellow_wp", 3, u"bool", (u"_mas_pm_read_yellow_wp",),
            (u"{p} has read The Yellow Wallpaper.", u"{p} has not read The Yellow Wallpaper.")),
        (u"read_jekyll_hyde", 3, u"bool", (u"_mas_pm_read_jekyll_hyde",),
            (u"{p} has read Strange Case of Dr. Jekyll and Mr. Hyde.",
             u"{p} has not read Strange Case of Dr. Jekyll and Mr. Hyde.")),
        (u"likes_board_games", 3, u"bool", (u"_mas_pm_likes_board_games",),
            (u"{p} likes board games.", u"{p} does not really like board games.")),
        (u"sports", 3, u"rules", (u"_mas_pm_like_playing_sports", u"_mas_pm_like_playing_tennis"), (
            (
                (((u"_mas_pm_like_playing_tennis", True),), u"{p} plays tennis."),
                (((u"_mas_pm_like_playing_sports", True), (u"_mas_pm_like_playing_tennis", False)),
                    u"{p} prefers sports other than tennis."),
                (((u"_mas_pm_like_playing_sports", True), (u"_mas_pm_like_playing_tennis", None)),
                    u"{p} does not play tennis but would play it with Monika."),
                (((u"_mas_pm_like_playing_sports", False),),
                    u"{p} is not really into sports."),
            ),
        )),
        (u"watch_mangime", 3, u"bool", (u"_mas_pm_watch_mangime",),
            (u"{p} watches anime and reads manga.", u"{p} does not watch anime or read manga.")),
        (u"music_rap", 3, u"bool", (u"_mas_pm_like_rap",),
            (u"{p} listens to rap music.", u"{p} does not listen to rap music.")),
        (u"music_rock", 3, u"bool", (u"_mas_pm_like_rock_n_roll",),
            (u"{p} listens to rock and roll.", u"{p} does not listen to rock and roll.")),
        (u"music_vocaloid", 3, u"bool", (u"_mas_pm_like_vocaloids",),
            (u"{p} likes virtual idols such as Vocaloids.", u"{p} does not like virtual idols.")),
        (u"music_orchestral", 3, u"bool", (u"_mas_pm_like_orchestral_music",),
            (u"{p} listens to orchestral music.", u"{p} does not listen to orchestral music.")),
        (u"music_jazz", 3, u"rules", (u"_mas_pm_like_jazz", u"_mas_pm_play_jazz"), (
            (
                (((u"_mas_pm_like_jazz", True),), u"{p} likes jazz."),
                (((u"_mas_pm_like_jazz", False),), u"{p} does not like jazz."),
            ),
            (
                (((u"_mas_pm_like_jazz", True), (u"_mas_pm_play_jazz", True)),
                    u"{p} plays jazz."),
                (((u"_mas_pm_like_jazz", True), (u"_mas_pm_play_jazz", False)),
                    u"{p} does not play jazz."),
            ),
        )),
        (u"music_other", 3, u"genres",
            (u"_mas_pm_like_other_music", u"_mas_pm_like_other_music_history"),
            (u"{p} also listens to these kinds of music: {v}.", 5, 15)),
        (u"mint_ice_cream", 3, u"bool", (u"_mas_pm_like_mint_ice_cream",),
            (u"{p} likes mint ice cream.", u"{p} does not like mint ice cream.")),
        (u"soda", 3, u"bool", (u"_mas_pm_drinks_soda",),
            (u"{p} drinks soda.", u"{p} does not drink soda.")),
        (u"fast_food", 3, u"bool", (u"_mas_pm_eat_fast_food",),
            (u"{p} eats fast food often.", u"{p} does not eat fast food often.")),

        # ---- group 4: things with Monika, opinions about Monika, trivia ----
        (u"wears_ring", 4, u"bool", (u"_mas_pm_wearsRing",),
            (u"{p} wears a ring for Monika.", u"{p} does not wear a ring for Monika.")),
        (u"cares_about_dokis", 4, u"bool", (u"_mas_pm_cares_about_dokis",),
            (u"{p} is uncomfortable when Monika jokes about the other girls.",
             u"{p} is not bothered when Monika jokes about the other girls.")),
        (u"monika_evil", 4, u"rules", (u"_mas_pm_monika_evil", u"_mas_pm_monika_evil_but_ok"), (
            (
                (((u"_mas_pm_monika_evil", False),), u"{p} does not think Monika is evil."),
                (((u"_mas_pm_monika_evil", True), (u"_mas_pm_monika_evil_but_ok", True)),
                    u"{p} loves Monika whether or not she is evil."),
                (((u"_mas_pm_monika_evil", True), (u"_mas_pm_monika_evil_but_ok", False)),
                    u"{p} told Monika that she really is evil."),
            ),
        )),
        (u"deletion_justice", 4, u"bool", (u"_mas_pm_monika_deletion_justice",),
            (u"{p} thinks Monika's deletion was justified.",
             u"{p} does not think Monika's deletion was justified.")),
        (u"a_hater", 4, u"bool", (u"_mas_pm_a_hater",),
            (u"{p} told Monika they are one of her haters.",
             u"{p} told Monika they are not one of her haters.")),
        (u"would_come_to_spaceroom", 4, u"bool", (u"_mas_pm_would_come_to_spaceroom",),
            (u"{p} said they would give up their reality to come to Monika's world.",
             u"{p} said they would not give up their reality to come to Monika's world.")),
        (u"fam_like_monika", 4, u"bool", (u"_mas_pm_fam_like_monika",),
            (u"{p} thinks their family would like Monika.",
             u"{p} did not say their family would like Monika.")),
        (u"drawn_art", 4, u"bool", (u"_mas_pm_drawn_art",),
            (u"{p} has drawn art of Monika.", u"{p} has not drawn art of Monika.")),
        (u"contribute", 4, u"rules", (
            u"_mas_pm_has_contributed_to_mas", u"_mas_pm_wants_to_contribute_to_mas"), (
            (
                (((u"_mas_pm_has_contributed_to_mas", True),),
                    u"{p} has contributed to Monika After Story."),
                (((u"_mas_pm_has_contributed_to_mas", False),),
                    u"{p} has not contributed to Monika After Story."),
            ),
            (
                (((u"_mas_pm_wants_to_contribute_to_mas", True),),
                    u"{p} wants to contribute to Monika After Story."),
            ),
        )),
        (u"will_change", 4, u"bool", (u"_mas_pm_will_change",),
            (u"{p} promised Monika they would change how they treat her.",
             u"{p} said they would not change how they treat Monika.")),
        (u"bad_nickname", 4, u"bool", (u"_mas_pm_called_moni_a_bad_name",),
            (u"{p} once tried to give Monika an insulting nickname.", None)),
        (u"cute_as_natsuki", 4, u"bool", (u"_mas_pm_monika_cute_as_natsuki",),
            (u"{p} told Monika she is as cute as Natsuki.", None)),
        (u"fresh_start", 4, u"bool", (u"_mas_pm_got_a_fresh_start",),
            (u"{p} accepted a fresh start with Monika at New Year's.",
             u"{p} turned down a fresh start with Monika at New Year's.")),
        (u"promoted", 4, u"date", (u"_mas_pm_last_promoted_d",),
            (u"{p} told Monika about a promotion at work on {d}.",)),
        (u"carols", 4, u"bool", (u"_mas_pm_likes_singing_d25_carols",),
            (u"{p} likes singing Christmas carols.", u"{p} does not like singing Christmas carols.")),
        (u"xmas_lights", 4, u"bool", (u"_mas_pm_hangs_d25_lights",),
            (u"{p} hangs lights on their house in winter.",
             u"{p} does not hang lights on their house in winter.")),
        (u"mistletoe_kiss", 4, u"bool", (u"_mas_pm_d25_mistletoe_kiss",),
            (u"{p} has kissed Monika under the mistletoe.", None)),
        (u"islands_progress", 4, u"bool", (u"_mas_pm_cares_island_progress",),
            (u"{p} is interested in seeing Monika's progress on the islands.",
             u"{p} is not interested in seeing Monika's progress on the islands.")),
        (u"grad_speech", 4, u"rules", (
            u"_mas_pm_listened_to_grad_speech", u"_mas_pm_liked_grad_speech"), (
            (
                (((u"_mas_pm_listened_to_grad_speech", True), (u"_mas_pm_liked_grad_speech", True)),
                    u"{p} listened to Monika's graduation speech and liked it."),
                (((u"_mas_pm_listened_to_grad_speech", True), (u"_mas_pm_liked_grad_speech", False)),
                    u"{p} listened to Monika's graduation speech and thought it was long."),
                (((u"_mas_pm_listened_to_grad_speech", False),),
                    u"{p} did not listen to Monika's graduation speech."),
            ),
        )),
        (u"swearing", 4, u"choice", (u"_mas_pm_swear_frequency",), (
            (2, u"{p} swears often."),
            (1, u"{p} swears sometimes."),
            (0, u"{p} does not swear at all."),
        )),
        (u"taken_out", 4, u"bool", (u"_mas_pm_taken_monika_out",),
            (u"{p} has taken Monika along outside the game.", None)),
        (u"custom_music", 4, u"bool", (u"_mas_pm_added_custom_bgm",),
            (u"{p} has added their own music for Monika.", None)),
        (u"pong_let_win", 4, u"bool", (u"_mas_pm_ever_let_monika_win_on_purpose",),
            (u"{p} has admitted letting Monika win at Pong on purpose.", None)),
        (u"first_kiss", 4, u"date", (u"_mas_first_kiss",),
            (u"{p} and Monika shared their first kiss on {d}.",)),
        (u"held", 4, u"held",
            (u"_mas_pm_total_held_monika", u"_mas_pm_longest_held_monika"),
            (u"{p} has held Monika for about {t} in total, and {l} was the longest at once.",
             u"{p} has held Monika for about {t} in total.")),

        # ---- group 5: stats and totals ----
        (u"first_session", 5, u"sessions", (u"sessions",), ()),
        (u"chess", 5, u"chess", (u"_mas_chess_stats",), ()),
        (u"pong", 5, u"pong", (u"_mas_pong_difficulty",), ()),
        (u"nou", 5, u"nou", (u"_mas_game_nou_wins",), ()),
        (u"ever_won", 5, u"ever_won", (u"_mas_ever_won",), ()),

        # ---- group 6: gifts ----
        (u"gifts", 6, u"gifts", (u"_mas_filereacts_historic",), (12,)),
    )


    def _pf_build_attrs():
        seen = []
        for entry in PLAYER_FACTS:
            for attr in entry[3]:
                name = str(attr)
                if name not in seen:
                    seen.append(name)
        return tuple(seen)


    PLAYER_FACT_ATTRS = _pf_build_attrs()


    # ---------------------------------------------------------------------------
    # value helpers
    # ---------------------------------------------------------------------------

    def _pf_is_int(value):
        return isinstance(value, _pf_INT_TYPES) and not isinstance(value, bool)


    def _pf_is_num(value):
        if isinstance(value, bool):
            return False
        if isinstance(value, _pf_INT_TYPES):
            return True
        if isinstance(value, float):
            return value == value and value != _pf_INF and value != -_pf_INF
        return False


    def _pf_count(value):
        """Non-negative int (capped) or 0 for anything else."""
        if not _pf_is_int(value) or value < 0:
            return 0
        if value > _pf_COUNT_CAP:
            return _pf_COUNT_CAP
        return int(value)


    def _pf_text(value, max_chars=60):
        """Cleaned free text, or u"" when the value is not a string."""
        if not isinstance(value, (text_type, binary_type)):
            return u""
        try:
            return clean_context_value(value, max_chars)
        except Exception:
            return u""


    def _pf_same(value, expected):
        if expected is None:
            return value is None
        if expected is True:
            return value is True
        if expected is False:
            return value is False
        if _pf_is_int(expected):
            return _pf_is_int(value) and value == expected
        if isinstance(expected, text_type):
            if not isinstance(value, (text_type, binary_type)):
                return False
            try:
                return to_text(value) == expected
            except Exception:
                return False
        return False


    def _pf_fmt_date(value, with_year=True):
        if not isinstance(value, datetime.date):
            return u""
        if value.year < 1900 or value.year > 2200:
            return u""
        if with_year:
            return u"{0} {1}, {2}".format(_pf_MONTHS[value.month - 1], value.day, value.year)
        return u"{0} {1}".format(_pf_MONTHS[value.month - 1], value.day)


    def _pf_duration_text(value):
        """'about N hours' style text for a timedelta, or u"" if nonsense."""
        if not isinstance(value, datetime.timedelta):
            return u""
        secs = value.days * 86400 + value.seconds
        if secs < 0 or secs > 36500 * 86400:
            return u""
        if secs < 60:
            return u"less than a minute"
        if secs < 3600:
            mins = secs // 60
            return u"{0} minute{1}".format(mins, u"" if mins == 1 else u"s")
        hours = secs // 3600
        if hours >= 48:
            return u"{0} hours".format(hours)
        return u"{0} hour{1}".format(hours, u"" if hours == 1 else u"s")


    def _pf_join_names(names):
        names = list(names)
        if len(names) <= 1:
            return u"".join(names)
        return u", ".join(names[:-1]) + u" and " + names[-1]


    # ---------------------------------------------------------------------------
    # converters: fn(get, name, attrs, params) -> list of sentences
    # ---------------------------------------------------------------------------

    def _pf_k_bool(get, name, attrs, params):
        value = get(attrs[0])
        if value is True and params[0]:
            return [params[0].format(p=name)]
        if value is False and params[1]:
            return [params[1].format(p=name)]
        return []


    def _pf_k_choice(get, name, attrs, params):
        value = get(attrs[0])
        for key, template in params:
            if _pf_same(value, key):
                return [template.format(p=name)]
        return []


    def _pf_k_rules(get, name, attrs, params):
        out = []
        for block in params:
            for conds, template in block:
                ok = True
                for attr, expected in conds:
                    if not _pf_same(get(attr), expected):
                        ok = False
                        break
                if ok:
                    out.append(template.format(p=name))
                    break
        return out


    def _pf_k_text(get, name, attrs, params):
        value = _pf_text(get(attrs[0]), 30)
        if not value:
            return []
        return [params[0].format(p=name, v=value)]


    def _pf_k_moni_nick(get, name, attrs, params):
        value = _pf_text(get(attrs[0]), 30)
        if not value or value.lower() == u"monika":
            return []
        return [params[0].format(p=name, v=u"\"" + value + u"\"")]


    def _pf_clean_items(raw, max_items, max_chars):
        items = []
        if not isinstance(raw, JSON_ARRAY):
            return items
        for item in list(raw):
            text = _pf_text(item, max_chars)
            if text and text.lower() not in [i.lower() for i in items]:
                items.append(text)
            if len(items) >= max_items:
                break
        return items


    def _pf_k_list_text(get, name, attrs, params):
        items = _pf_clean_items(get(attrs[0]), params[1], params[2])
        if not items:
            return []
        return [params[0].format(p=name, v=u", ".join(items))]


    def _pf_k_genres(get, name, attrs, params):
        # history entries are (datetime, genre text); only trust it when the
        # player said yes to liking other music
        if get(attrs[0]) is not True:
            return []
        raw = get(attrs[1])
        if not isinstance(raw, JSON_ARRAY):
            return []
        genres = []
        for entry in list(raw):
            genre = u""
            if isinstance(entry, (tuple, JSON_ARRAY)) and len(entry) >= 2:
                genre = _pf_text(entry[1], params[2])
            elif isinstance(entry, (text_type, binary_type)):
                genre = _pf_text(entry, params[2])
            genre = genre.lower()
            if genre and genre not in genres:
                genres.append(genre)
        if not genres:
            return []
        genres = genres[-params[1]:]
        return [params[0].format(p=name, v=_pf_join_names(genres))]


    def _pf_k_date(get, name, attrs, params):
        text = _pf_fmt_date(get(attrs[0]))
        if not text:
            return []
        return [params[0].format(p=name, d=text)]


    def _pf_k_birthday(get, name, attrs, params):
        text = _pf_fmt_date(get(attrs[0]), False)
        if not text:
            return []
        return [params[0].format(p=name, d=text)]


    def _pf_k_height(get, name, attrs, params):
        cm = get(attrs[0])
        if not _pf_is_num(cm) or cm < 50 or cm > 275:
            return []
        cm = int(round(cm))
        inches = int(round(cm / 2.54))
        imperial = u"{0} ft {1} in".format(inches // 12, inches % 12)
        if get(attrs[1]) is False:
            both = u"{0} ({1} cm)".format(imperial, cm)
        else:
            both = u"{0} cm ({1})".format(cm, imperial)
        return [params[0].format(p=name, t=both)]


    def _pf_k_eyes(get, name, attrs, params):
        value = get(attrs[0])
        if isinstance(value, (tuple, JSON_ARRAY)):
            pair = list(value)
            if len(pair) != 2:
                return []
            left = _pf_text(pair[0], 20)
            right = _pf_text(pair[1], 20)
            if not left or not right:
                return []
            return [params[1].format(p=name, l=left, r=right)]
        color = _pf_text(value, 20)
        if not color:
            return []
        return [params[0].format(p=name, c=color)]


    def _pf_k_held(get, name, attrs, params):
        total_td = get(attrs[0])
        if not isinstance(total_td, datetime.timedelta):
            return []
        if total_td.days * 86400 + total_td.seconds < 60:
            return []
        total = _pf_duration_text(total_td)
        longest = _pf_duration_text(get(attrs[1]))
        if not total:
            return []
        if longest:
            return [params[0].format(p=name, t=total, l=longest)]
        return [params[1].format(p=name, t=total)]


    def _pf_k_sessions(get, name, attrs, params):
        data = get(attrs[0])
        if not isinstance(data, JSON_OBJECT):
            return []
        out = []
        total = _pf_count(data.get("total_sessions"))
        if total > 0:
            out.append(u"{0} has opened the game {1} times.".format(name, total))
        play = _pf_duration_text(data.get("total_playtime"))
        if play and play != u"less than a minute":
            out.append(u"{0} has spent about {1} with Monika in total.".format(name, play))
        return out


    def _pf_k_chess(get, name, attrs, params):
        data = get(attrs[0])
        if not isinstance(data, JSON_OBJECT):
            return []
        out = []
        wins, losses, draws = (_pf_count(data.get(k)) for k in (u"wins", u"losses", u"draws"))
        if wins + losses + draws > 0:
            out.append(
                u"In chess against Monika, {0} has won {1}, lost {2} and drawn {3} game{4}.".format(
                    name, wins, losses, draws, u"" if wins + losses + draws == 1 else u"s"
                )
            )
        pwins, plosses, pdraws = (
            _pf_count(data.get(k)) for k in (u"practice_wins", u"practice_losses", u"practice_draws")
        )
        if pwins + plosses + pdraws > 0:
            out.append(
                u"In chess practice games, {0} has won {1}, lost {2} and drawn {3}.".format(
                    name, pwins, plosses, pdraws
                )
            )
        return out


    def _pf_k_pong(get, name, attrs, params):
        level = get(attrs[0])
        if not _pf_is_int(level) or level < 0 or level > 100000 or level == 10:
            return []
        return [
            u"In Pong against Monika, the difficulty level is now {0}; it started at 10.".format(level)
        ]


    def _pf_k_nou(get, name, attrs, params):
        data = get(attrs[0])
        if not isinstance(data, JSON_OBJECT):
            return []
        mine = _pf_count(data.get("Player"))
        hers = _pf_count(data.get("Monika"))
        if mine + hers <= 0:
            return []
        return [
            u"In NOU, {0} has won {1} game{2} and Monika has won {3}.".format(
                name, mine, u"" if mine == 1 else u"s", hers
            )
        ]


    def _pf_k_ever_won(get, name, attrs, params):
        data = get(attrs[0])
        if not isinstance(data, JSON_OBJECT):
            return []
        out = []
        games = []
        for key, label in ((u"pong", u"Pong"), (u"chess", u"chess"),
                           (u"hangman", u"hangman"), (u"nou", u"NOU")):
            if data.get(key) is True:
                games.append(label)
        if games:
            out.append(u"{0} has beaten Monika at {1}.".format(name, _pf_join_names(games)))
        if data.get(u"piano") is True:
            out.append(u"{0} has played a piano song all the way through with a full combo.".format(name))
        return out


    _pf_RIBBON_COLORS = (
        (u"black", u"black"), (u"blue", u"blue"), (u"darkpurple", u"dark purple"),
        (u"emerald", u"emerald"), (u"gray", u"gray"), (u"green", u"green"),
        (u"lightpurple", u"light purple"), (u"peach", u"peach"), (u"pink", u"pink"),
        (u"platinum", u"platinum"), (u"red", u"red"), (u"ruby", u"ruby"),
        (u"sapphire", u"sapphire"), (u"silver", u"silver"), (u"teal", u"teal"),
        (u"yellow", u"yellow"),
    )

    _pf_GIFT_NAMES = {
        u"mas_reaction_gift_coffee": u"coffee",
        u"mas_reaction_hotchocolate": u"hot chocolate",
        u"mas_reaction_gift_thermos_mug": u"a thermos mug",
        u"mas_reaction_quetzal_plush": u"a quetzal plushie",
        u"mas_reaction_promisering": u"a promise ring",
        u"mas_reaction_cupcake": u"cupcakes",
        u"mas_reaction_candy": u"candy",
        u"mas_reaction_fudge": u"fudge",
        u"mas_reaction_christmascookies": u"Christmas cookies",
        u"mas_reaction_candycane": u"candy canes",
        u"mas_reaction_gift_roses": u"roses",
        u"mas_reaction_gift_chocolates": u"chocolates",
        u"mas_reaction_gift_noudeck": u"a NOU deck",
        u"mas_reaction_gift_acs_jmo_hairclip_cherry": u"a cherry hairclip",
        u"mas_reaction_gift_acs_jmo_hairclip_heart": u"a heart hairclip",
        u"mas_reaction_gift_acs_jmo_hairclip_musicnote": u"a music note hairclip",
        u"mas_reaction_gift_acs_bellmandi86_hairclip_crescentmoon": u"a crescent moon hairclip",
        u"mas_reaction_gift_acs_bellmandi86_hairclip_ghost": u"a ghost hairclip",
        u"mas_reaction_gift_acs_bellmandi86_hairclip_pumpkin": u"a pumpkin hairclip",
        u"mas_reaction_gift_acs_bellmandi86_hairclip_bat": u"a bat hairclip",
    }
    for _pf_key, _pf_color in _pf_RIBBON_COLORS:
        _pf_GIFT_NAMES[u"mas_reaction_" + _pf_key + u"ribbon"] = u"a " + _pf_color + u" ribbon"
        _pf_GIFT_NAMES[u"mas_reaction_gift_acs_velius94_ribbon_" + _pf_key.replace(u"purple", u"_purple").replace(u"darkpurple", u"dark_purple")] = u"a " + _pf_color + u" ribbon"
    _pf_GIFT_NAMES[u"mas_reaction_gift_acs_velius94_ribbon_dark_purple"] = u"a dark purple ribbon"
    _pf_GIFT_NAMES[u"mas_reaction_gift_acs_velius94_ribbon_light_purple"] = u"a light purple ribbon"
    _pf_GIFT_NAMES[u"mas_reaction_gift_acs_velius94_ribbon_wine"] = u"a wine-colored ribbon"
    for _pf_key, _pf_color in (
        (u"coffee", u"coffee-colored"), (u"gold", u"gold"), (u"hot_pink", u"hot pink"),
        (u"lilac", u"lilac"), (u"lime_green", u"lime green"), (u"navy_blue", u"navy"),
        (u"orange", u"orange"), (u"royal_purple", u"royal purple"), (u"sky_blue", u"sky blue"),
    ):
        _pf_GIFT_NAMES[u"mas_reaction_gift_acs_lanvallime_ribbon_" + _pf_key] = u"a " + _pf_color + u" ribbon"


    def _pf_k_gifts(get, name, attrs, params):
        history = get(attrs[0])
        if not isinstance(history, JSON_OBJECT):
            return []
        totals = {}
        for day in list(history.keys()):
            day_gifts = history.get(day)
            if not isinstance(day_gifts, JSON_OBJECT):
                continue
            for label in list(day_gifts.keys()):
                if not isinstance(label, (text_type, binary_type)):
                    continue
                gift = _pf_GIFT_NAMES.get(to_text(label))
                number = _pf_count(day_gifts.get(label))
                if gift is None or number <= 0:
                    continue
                totals[gift] = totals.get(gift, 0) + number
        if not totals:
            return []
        ranked = sorted(totals.items(), key=lambda item: (-item[1], item[0]))
        names = [item[0] for item in ranked[:params[0]]]
        return [u"{0} has given Monika: {1}.".format(name, u", ".join(names))]


    _pf_KINDS = {
        u"bool": _pf_k_bool,
        u"choice": _pf_k_choice,
        u"rules": _pf_k_rules,
        u"text": _pf_k_text,
        u"moni_nick": _pf_k_moni_nick,
        u"list_text": _pf_k_list_text,
        u"genres": _pf_k_genres,
        u"date": _pf_k_date,
        u"birthday": _pf_k_birthday,
        u"height": _pf_k_height,
        u"eyes": _pf_k_eyes,
        u"held": _pf_k_held,
        u"sessions": _pf_k_sessions,
        u"chess": _pf_k_chess,
        u"pong": _pf_k_pong,
        u"nou": _pf_k_nou,
        u"ever_won": _pf_k_ever_won,
        u"gifts": _pf_k_gifts,
    }

    _pf_ORDER = sorted(range(len(PLAYER_FACTS)), key=lambda i: (PLAYER_FACTS[i][1], i))


    def describe_player_facts(values, player):
        """Return a list of unicode sentences about the player.

        values - dict {attribute name: value read from persistent, or None}
        player - the player's name
        Never raises; a bad value only drops its own sentence(s).
        """
        try:
            name = _pf_text(player, 40) or u"The player"
        except Exception:
            name = u"The player"

        if isinstance(values, JSON_OBJECT):
            def get(attr):
                try:
                    return values.get(attr)
                except Exception:
                    return None
        else:
            def get(attr):
                return None

        sentences = []
        for index in _pf_ORDER:
            try:
                _id, _group, kind, attrs, params = PLAYER_FACTS[index]
                converter = _pf_KINDS[kind]
                produced = converter(get, name, attrs, params)
            except Exception:
                continue
            for sentence in produced:
                try:
                    sentence = to_text(sentence).strip()
                    if not sentence:
                        continue
                    if sentence[-1] not in u".!?":
                        sentence += u"."
                    if sentence not in sentences:
                        sentences.append(sentence)
                except Exception:
                    continue
            if len(sentences) >= MAX_FACT_SENTENCES:
                break
        return sentences[:MAX_FACT_SENTENCES]

    def build_system_instruction(player, m_name, aff_level, memory=u"", context=None):
        player = clean_name(player, u"the player")
        m_name = clean_name(m_name, u"Monika")
        memory = clean_memory(memory)
        context_block = build_context_block(context)
        context_lines = [u"", CONTEXT_HEADING, context_block] if context_block else []
        scene = context.get("scene") if isinstance(context, JSON_OBJECT) else None
        scene_block = build_scene_block(scene, player)
        if scene_block:
            context_lines += [u"", SCENE_HEADING.replace(u"{player}", player), scene_block]
        facts = context.get("player_facts") if isinstance(context, JSON_OBJECT) else None
        fact_lines = describe_player_facts(facts, player) if isinstance(facts, JSON_OBJECT) else []
        if fact_lines:
            context_lines += [
                u"",
                FACTS_HEADING.replace(u"{player}", player),
                u"\n".join(u"- " + line for line in fact_lines),
            ]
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
