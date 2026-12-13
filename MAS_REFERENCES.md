# MAS and Ren'Py references

Definitions cited from MAS v0.12.20 source (tag v0.12.20, commit 01f1906) and the Ren'Py 6.99.12.4 engine shipped with the install.

Paths: MAS entries are relative to the MAS `game/` folder, Ren'Py entries are relative to the install root (`renpy/...`), and "Used by the submod" entries are relative to `game/Submods/Monika AI Chat/`.

## MAS

| Symbol | Defined at | Used by the submod |
|---|---|---|
| `label prompt_menu` | `event-handler.rpy:3229` | `aichat_talkmenu.rpy:9` (`config.label_overrides` key); `aichat_talkmenu.rpy:159` (copied label) |
| `label prompt_menu_end` | `event-handler.rpy:3372` | `aichat_talkmenu.rpy:56`, `aichat_talkmenu.rpy:162` (copied label) |
| `screen talk_choice` | `screens.rpy:678` | `aichat_talkmenu.rpy:122` (copied label, `renpy.display_menu(..., screen="talk_choice")`) |
| `mas_submod_utils.Submod` class | `zz_submods.rpy:50` | `aichat_header.rpy:2` |
| `submod_log` | `zz_submods.rpy:30` (inside `init -991 python in mas_submod_utils`) | `aichat_runtime.rpy:19` |
| `functionplugin` | `zz_submods.rpy:359` | `aichat_runtime.rpy:619` (`functionplugin("ch30_loop", priority=100)`) |
| `label_callback` (function) | `zz_submods.rpy:632` | — |
| `config.label_callback = label_callback` | `zz_submods.rpy:648` | — |
| `__getOverrideLabel` | `zz_submods.rpy:608` (called at 460) | — |
| `__build_override_label_to_base_label_map` | `zz_submods.rpy:651` (registered as `functionplugin("ch30_reset")` at 650) | — |
| `screen submods` | `screens.rpy:3126` | `aichat_settings.rpy:4` (`renpy.get_screen("submods", "screens")`) |
| `default tooltip = Tooltip("")` (in `submods`) | `screens.rpy:3131` | `aichat_settings.rpy:5` (reads `scope.get("tooltip")`) |
| `use_screen(submod.settings_pane, ...)` | `screens.rpy:3170` | `aichat_header.rpy:7` (`settings_pane="aichat_settings_pane"`; screen defined at `aichat_settings.rpy:3`) |
| `screen mas_apikeys` | `screens.rpy:3178` | — (`aichat_settings.rpy:1` comment only; pane mirrors it) |
| `screen confirm` | `screens.rpy:2257` | `aichat_settings.rpy:133` |
| `screen dialog` | `screens.rpy:2200` | `aichat_runtime.rpy:122-123` (`renpy.show_screen("dialog", ...)`) |
| `screen input` | `screens.rpy:573` | — (direct); reached through `mas_input`, `aichat_runtime.rpy:101`, `198` |
| `label ch30_loop` | `script-ch30.rpy:2069` | `aichat_runtime.rpy:619` (name string passed to `functionplugin`) |
| `jump ch30_loop` (loop re-entry) | `script-ch30.rpy:2237` (inside `label post_pick_random_topic`, 2233) | — |
| `label ch30_visual_skip` | `script-ch30.rpy:2098` | — |
| `MASAsyncWrapper` class | `zz_threading.rpy:6` | `aichat_runtime.rpy:17` (import), `486`, `593` |
| `MASAsyncWrapper._th_start` | `zz_threading.rpy:149` | — (`aichat_core.rpy:725` comment only) |
| `mas_can_import` store | `0imports.rpy:3` | `aichat_runtime.rpy:217`, `238` |
| `MASImport_ssl` class | `0imports.rpy:224` | — (reached via `mas_can_import.ssl()`, `aichat_runtime.rpy:238`) |
| `MASImport_certifi` class | `0imports.rpy:25` | `aichat_runtime.rpy:217` (via `mas_can_import.certifi`) |
| `cert_available` property | `0imports.rpy:61` | `aichat_runtime.rpy:218` |
| `mas_utils.can_use_https` | `0utils.rpy:13` | — |
| `certifi.where` | `python-packages/certifi/core.py:29` (installed game only; not in MAS source tree) | `aichat_runtime.rpy:218` |
| `mas_gainAffection` | `script-affection.rpy:2433` | `aichat_runtime.rpy:547` |
| `_mas_getAffection` | `script-affection.rpy:2019` | `aichat_runtime.rpy:546`, `548`; `aichat_talkmenu.rpy:112` |
| `mas_curr_affection` | `script-affection.rpy:49` (init); reassigned at `script-affection.rpy:2397` in `mas_updateAffectionExp` (def at 2360) | `aichat_runtime.rpy:170` (`getattr`); `aichat_talkmenu.rpy:65`, `91` |
| Affection level constants `BROKEN`..`LOVE` | `script-affection.rpy:72-79` (inside `init -900 python in mas_affection`) | — (`aichat_core.rpy:81` comment only) |
| `_grant_aff` | `script-affection.rpy:571` | — |
| non-bypass daily cap `9.0 - data[2]` | `script-affection.rpy:634` | — |
| freeze check `frozen = data[2] >= data[6]` | `script-affection.rpy:603` | — |
| `random.triangular(5.0, 8.0)` | `script-affection.rpy:601` | — |
| `aff_log` logger (`init_log("aff_log", ...)`) | `script-affection.rpy:1076-1077` | — |
| `audit` function | `script-affection.rpy:1096` | — |
| `mas_isMoniBroken` | `script-affection.rpy:2108` | — |
| `mas_isMoniLove` | `script-affection.rpy:2269` | — |
| `mas_input` | `definitions.rpy:6764` | `aichat_runtime.rpy:101`, `198` |
| `mas_sprite_decoder.isValidSpritecode` | `sprite-decoder.rpy:295` | `aichat_runtime.rpy:30` |
| `store.mas_sprites.generate_images(name[1])` (lazy sprite generation) | `definitions.rpy:272` | — |
| `define m = DynamicCharacter(...)` | `sprite-chart.rpy:134` | `aichat_labels.rpy:14`, `27`, `37` (`renpy.say(m, ...)`) |
| `default player` | `definitions.rpy:8028` | `aichat_runtime.rpy:477`, `586` (`store.player`) |
| `default m_name` | `definitions.rpy:8059` | `aichat_runtime.rpy:478`, `587` (`store.m_name`) |
| `MAS_MONIKA_Z` | `definitions.rpy:17` | `aichat_talkmenu.rpy:50` |
| `mas_RaiseShield_dlg` | `zz_shields.rpy:79` | `aichat_talkmenu.rpy:14` |
| `mas_DropShield_dlg` | `zz_shields.rpy:47` | — (`aichat_talkmenu.rpy:53` is a commented `mas_DropShield_idle` call) |
| `mas_dlgToIdleShield` | `zz_shields.rpy:300` | — |
| `style mas_button_simple` | `styles.rpy:305` | `aichat_settings.rpy:37`, `44`, `81` |
| `mas_ui.TEXT_FIELD_BG` | `styles.rpy:44` (inside `init -200 python in mas_ui`, line 32) | `aichat_settings.rpy:31`, `75`, `122` |
| `mas_ui.MONO_FONT` | `styles.rpy:48` (inside `init -200 python in mas_ui`) | `aichat_settings.rpy:57`, `99`, `147` |
| `mas_globals.button_text_insensitive_color` | `styles.rpy:200`, `212` (assigned in the dark/light mode toggle; `mas_globals` store opened at `styles.rpy:8`) | `aichat_settings.rpy:56`, `146` |
| `style main_menu_version` | `main_menu.rpy:38`; also `screens.rpy:1032` | `aichat_settings.rpy:103` |
| `transform t11` | DDLC base game (scripts.rpa), not in MAS repo | `aichat_labels.rpy:3`; `aichat_talkmenu.rpy:50` |
| `transform t21` | DDLC base game (scripts.rpa), not in MAS repo | `aichat_talkmenu.rpy:98` |
| `mas_registerAPIKey` | `zz_apikeys.rpy:278` | — |
| `save_keys` | `zz_apikeys.rpy:563` (early return guard `if len(api_keys) < 1:` at 567) | — |
| `features_for_display` | `zz_apikeys.rpy:367` (truncation at 380-381) | — |
| `MAX_KEY_SIZE_DISP` | `zz_apikeys.rpy:332` | — |
| `pygame.scrap.get` (in `screen_paste`) | `zz_apikeys.rpy:492` | `aichat_runtime.rpy:84` (submod's own clipboard read) |
| "we do not store keys in persistent" file-top comment | `zz_apikeys.rpy:1-3` | — (submod does store the key, see note below) |

## MAS symbols inside the copied prompt_menu label

The copied label is `aichat_talkmenu.rpy:12-162`. Excluded: Ren'Py built-ins (`renpy.*`, `_()`, `datetime`, `persistent`, `_return`) and the submod's own `aichat_chat` label (`aichat_labels.rpy:2`). Symbols already in the `## MAS` table (`prompt_menu`, `prompt_menu_end`, `talk_choice`, `MAS_MONIKA_Z`, `t11`, `t21`, `mas_curr_affection`, `_mas_getAffection`, `mas_RaiseShield_dlg`, `m`, `m_name`) are not repeated. `mas_DropShield_idle` appears only in a comment (line 53) and is not listed.

| Symbol | Defined at | Used by the submod |
|---|---|---|
| `store.mas_globals.in_idle_mode` | `script-ch30.rpy:69` (in `init -1 python in mas_globals:` at 47); also set at `script-brbs.rpy:27`, `58` | `aichat_talkmenu.rpy:16` |
| `mas_idle_mailbox` | `script-ch30.rpy:247` (`mas_idle_mailbox = MASIdleMailbox()`; class at 113, base `MASMailbox` at `definitions.rpy:3621`) | `aichat_talkmenu.rpy:20`, `46` |
| `mas_idle_mailbox.get_idle_cb` | `script-ch30.rpy:189` | `aichat_talkmenu.rpy:20` |
| `mas_idle_mailbox.send_idle_cb` | `script-ch30.rpy:183` | `aichat_talkmenu.rpy:46` |
| `mas_resetIdleMode` | `script-brbs.rpy:39` | `aichat_talkmenu.rpy:39` |
| `persistent._mas_greeting_type` | `script-greetings.rpy:26` (`default`) | `aichat_talkmenu.rpy:42` |
| `store.mas_hotkeys.music_enabled` | `zz_hotkeys.rpy:43` (in `init -1 python in mas_hotkeys:` at 33) | `aichat_talkmenu.rpy:54` |
| `dissolve_monika` | `zz_transforms.rpy:102` | `aichat_talkmenu.rpy:50` |
| `mas_setTODVars` | `definitions.rpy:6572` | `aichat_talkmenu.rpy:60` |
| `Event` class | `definitions.rpy:682` | `aichat_talkmenu.rpy:62`, `67`, `87` |
| `Event.filterEvents` | `definitions.rpy:1654` | `aichat_talkmenu.rpy:62`, `87` |
| `Event.getSortedKeys` | `definitions.rpy:1748` | `aichat_talkmenu.rpy:67` |
| `evhand.event_database` | `event-handler.rpy:1486` (in `init -1 python in evhand:` at 1481). `definitions.rpy:8118` is a separate `default persistent.event_database` | `aichat_talkmenu.rpy:63`, `88` |
| `seen_event` | `event-handler.rpy:2774` | `aichat_talkmenu.rpy:74` |
| `persistent._mas_unsee_unseen` | `script-topics.rpy:796` (`default`) | `aichat_talkmenu.rpy:77`, `102` |
| `mas_showEVL` | `event-handler.rpy:840` | `aichat_talkmenu.rpy:78` |
| `mas_setEVLPropValues` | `event-handler.rpy:654` | `aichat_talkmenu.rpy:80` |
| `mas_hideEVL` | `event-handler.rpy:808` | `aichat_talkmenu.rpy:85` |
| `mas_hasBookmarks` | `script-topics.rpy:441` | `aichat_talkmenu.rpy:105` |
| `mas_passedILY` | `definitions.rpy:8411` (in `init python:` at 8410) | `aichat_talkmenu.rpy:113` |
| `mas_affection.talk_quip` | `script-affection.rpy:1945` (in `init 15 python in mas_affection:` at 1211) | `aichat_talkmenu.rpy:121` |
| label `show_prompt_list` | `event-handler.rpy:3380` | `aichat_talkmenu.rpy:125` |
| label `mas_bookmarks` | `event-handler.rpy:3570` | `aichat_talkmenu.rpy:128` |
| label `prompts_categories` | `event-handler.rpy:3405` | `aichat_talkmenu.rpy:131`, `134` |
| `MASEventList.push` | `event-handler.rpy:2245` (in `class MASEventList` at 2027) | `aichat_talkmenu.rpy:137`, `141` |
| label `mas_mood_start` | `script-moods.rpy:76` | `aichat_talkmenu.rpy:145` |
| label `mas_farewell_start` | `script-farewells.rpy:171` | `aichat_talkmenu.rpy:148` |
| image `monika idle` | `sprite-chart.rpy:10532` (`image monika idle = mas_moni_idle_disp`) | `aichat_talkmenu.rpy:49` (`renpy.showing`), `50` (`show`) |

## Context awareness

`gather_context()` (`aichat_runtime.rpy:432`, called from `start_request`) reads these on the main thread before every request. All reads are read-only; each field has its own try/except and is simply omitted on failure. MAS paths are relative to the MAS `game/` folder.

| Symbol | Defined at | Used by the submod |
|---|---|---|
| `mas_setTODVars` hour ranges (4-11 morning, 12-16 afternoon, 17-20 evening, else night) | `definitions.rpy:6572` (ranges at 6586-6601); the function writes `mas_globals.time_of_day_*`, so it is NOT called | mirrored by `core.time_of_day` (`aichat_core.rpy`) |
| `mas_isSpring` / `mas_isSummer` / `mas_isFall` / `mas_isWinter` | `zz_seasons.rpy:19`, `39`, `59`, `79` (honour `persistent._mas_pm_live_south_hemisphere`) | `aichat_runtime.rpy:246-249` (`SEASON_CHECKS`), `294-296` (`_read_season`) |
| `mas_isMonikaBirthday` | `script-holidays.rpy:7235` | `aichat_runtime.rpy:252` (`SPECIAL_DAY_CHECKS`) |
| `mas_isplayer_bday` | `script-holidays.rpy:5163` | `aichat_runtime.rpy:253` |
| `mas_isF14` | `script-holidays.rpy:6111` | `aichat_runtime.rpy:254` |
| `mas_isO31` | `script-holidays.rpy:366` | `aichat_runtime.rpy:255` |
| `mas_isD25` / `mas_isD25Eve` | `script-holidays.rpy:1788` / `1805` | `aichat_runtime.rpy:256-257` |
| `mas_isD25Season` (Dec 11 - Jan 5) | `script-holidays.rpy:1822` | `aichat_runtime.rpy:309` |
| `mas_isNYE` / `mas_isNYD` | `script-holidays.rpy:4239` / `4256` | `aichat_runtime.rpy:258-259` |
| `mas_isA01` | `script-holidays.rpy:139` | `aichat_runtime.rpy:260` |
| `mas_anni` store (`init -2 python in mas_anni`) | `script-anniversary.rpy:1` | `aichat_runtime.rpy:311-315` |
| `mas_anni.isAnni` (yearly) / `anniCount` | `script-anniversary.rpy:66` / `139` | `aichat_runtime.rpy:314-315` |
| `mas_anni.isAnniWeek` / `isAnniOneMonth` / `isAnniThreeMonth` / `isAnniSixMonth` | `script-anniversary.rpy:124`, `127`, `130`, `133` | `aichat_runtime.rpy:263-266` (`ANNIVERSARY_CHECKS`) |
| `monika_chr` (`define monika_chr = MASMonika()`) | `sprite-chart.rpy:9921` | `aichat_runtime.rpy:325`, `329`, `333` |
| `MASMonika.clothes` / `hair` attributes | `sprite-chart.rpy:2407-2408` (init), `3032` / `3111` (changed) | `aichat_runtime.rpy:325`, `329` |
| `MASMonika.acs` (layer -> list of `MASAccessory` objects) | `sprite-chart.rpy:2415` (dict), `3934` (insert into the layer list) | `aichat_runtime.rpy:333-341` |
| `mas_selspr.get_sel_clothes` / `get_sel_hair` / `get_sel_acs` | `zz_selector.rpy:1503` / `1515` / `1491` (in `init -10 python in mas_selspr`, line 635) | `aichat_runtime.rpy:326`, `330`, `338` |
| `MASSelectableSprite.display_name` | `zz_selector.rpy:366` (class at 294) | `aichat_runtime.rpy:290-291`, `339-341` |
| `MASSelectableAccessory.remover` | `zz_selector.rpy:379` (base default), `484` | `aichat_runtime.rpy:339` |
| Default clothes display name `"School Uniform"` | `zz_spriteobjects.rpy:2437-2439` (`mas_clothes_def` at 2421) | — (resolved through the selectable) |
| `mas_current_background` | `zz_backgrounds.rpy:3169` (`= None`), set in `mas_setBackground` (def at 2898, assignment at 2917) | `aichat_runtime.rpy:345`, `351` |
| `MASFilterableBackground.prompt` (button label = display name) | `zz_backgrounds.rpy:2033` (class at 1927); `"Spaceroom"` at 3174; `"Living room"` at `script-islands-event.rpy:1938` | `aichat_runtime.rpy:348` |
| `MASFilterableBackground.isFltDay` (True day / False night / None) | `zz_backgrounds.rpy:2459` | `aichat_runtime.rpy:354` |
| `mas_current_weather` | `zz_weather.rpy:1076` (`= None`), set at 1006-1008 and 1101-1102 | `aichat_runtime.rpy:360` |
| `MASFilterableWeather.prompt` (display name) | `zz_weather.rpy:582` (class at 528); names `"Clear"` 933, `"Rain"` 943, `"Snow"` 955, `"Thunder/Lightning"` 967, `"Overcast"` 979 | `aichat_runtime.rpy:363` |
| `songs.getPlayingMusicName` | `zz_music_selector.rpy:115` (in `init -1 python in songs`, line 14); reads `renpy.music.get_playing()` at 128 | `aichat_runtime.rpy:369` |
| `songs.hasMusicMuted` | `zz_music_selector.rpy:106` | `aichat_runtime.rpy:373` |
| `mas_getFirstSesh` | `definitions.rpy:5606` | `aichat_runtime.rpy:378`, `382` |
| `mas_getAbsenceLength` | `definitions.rpy:5584` (= current session start minus `mas_getLastSeshEnd`, 5633) | `aichat_runtime.rpy:392` |
| `mas_getSessionLength` | `definitions.rpy:5570` | `aichat_runtime.rpy:395` |
| `persistent.sessions` (`first_session`, `last_session_end`, `current_session_start`) | `definitions.rpy:8130-8136` (default); `last_session_end` written at `splash.rpy:333`, `current_session_start` at `splash.rpy:168` | `aichat_runtime.rpy:390` |
| `persistent.gender` (`"M"` / `"F"` / `"X"`, default `"M"`) | `definitions.rpy:8124`; set in label `mas_gender` (`script-story-events.rpy:21`, 33-49) and `monika_gender_redo` (`script-story-events.rpy:86`) | `aichat_runtime.rpy:398-402` (only trusted once either label was seen) |
| `MAS_PRONOUN_GENDER_MAP` | `script-ch30.rpy:297` | `aichat_runtime.rpy:414` |
| `persistent._mas_player_bday` (`datetime.date` or `None`) | `script-story-events.rpy:657` | `aichat_runtime.rpy:418` |
| `persistent._mas_mood_current` (mood event label, set when a mood is picked, never cleared) | `script-moods.rpy:8` (default), `108` (set) | `aichat_runtime.rpy:424` |
| `mas_moods.mood_db` (label -> `Event`; `.prompt` read at `script-moods.rpy:90`) | `script-moods.rpy:44` (in `init -1 python in mas_moods`, line 41) | `aichat_runtime.rpy:427` |
| `renpy.music.get_playing` | `renpy/audio/music.py:360` (Ren'Py install) | `aichat_runtime.rpy:367` |
| `renpy.seen_label` | `renpy/exports.py:1928` (Ren'Py install) | `aichat_runtime.rpy:402` |

Not available in MAS 0.12.20 (so left out): a stored "current time of day" that is always fresh (`mas_globals.time_of_day_4state` is only refreshed by `mas_setTODVars`, so the hour is read directly), a MAS marker for "technical/hidden" accessories (the only signal is the absence of a selectable, which is what the submod uses), and Easter/Thanksgiving-style holidays (none have `mas_is*` checks).

## Ren'Py engine

| Symbol | Defined at | Used by the submod |
|---|---|---|
| `label_overrides` (config dict) | `renpy/config.py:332` | `aichat_talkmenu.rpy:9` |
| `label_overrides` lookups | `renpy/script.py:848`, `renpy/script.py:867` | — |
| `old_substitutions` | `renpy/config.py:455` | `aichat_runtime.rpy:558` (read); `aichat_core.rpy:823` (own parameter of `escape_renpy_text`) |
| `new_substitutions` | `renpy/config.py:452` | — |
| `def say` | `renpy/exports.py:1110` | `aichat_labels.rpy:14`, `27`, `37` (`renpy.say`) |
| `what % tag_quoting_dict` | `renpy/exports.py:1139` (inside `if renpy.config.old_substitutions:` at 1137) | — |
| `[[what]` substitution pattern | `renpy/character.py:867` (gated by `new_substitutions` at 866) | — |
| `def substitute` | `renpy/substitutions.py:197` (wrapper also at `renpy/exports.py:2993`) | `aichat_settings.rpy:55`, `104`, `145` (`substitute False` text property) |
| `new_compile_flags` | `renpy/python.py:513` | — |
| `def save_persistent` | `renpy/exports.py:2889` | `aichat_runtime.rpy:79`, `131`, `143` |
| `def restart_interaction` | `renpy/exports.py:1738` | `aichat_runtime.rpy:127`, `132`, `136` |
| `def notify` | `renpy/exports.py:2653` | — |
| `def get_screen` | `renpy/display/screen.py:912` | `aichat_settings.rpy:4` |
| `class FieldInputValue` | `renpy/common/00inputvalues.rpy:189` | `aichat_settings.rpy:6` |
| `def Toggle` (method) | `renpy/common/00inputvalues.rpy:111` | `aichat_settings.rpy:83` (`aichat_model_value.Toggle()`) |
| `class Tooltip` | `renpy/common/00action_other.rpy:275` | `aichat_settings.rpy:5` |
| `Tooltip.Action` (method) | `renpy/common/00action_other.rpy:292` | `aichat_settings.rpy:40`, `47`, `84` |
| `def autosave_thread` (bare `except: pass` at 336-337) | `renpy/loadsave.py:315` | — |
| `def _(s)` (translation function) | `renpy/minstore.py:49` | `aichat_runtime.rpy:100`, `111`, `114` |
| `RevertableObject as object` | `renpy/minstore.py:39` | — (submod's own `class _Runtime(__builtin__.object)` at `aichat_runtime.rpy:37`) |

## Notes

- The Gemini key is stored in `persistent._aichat_api_key` as the brief requires (unless `GEMINI_API_KEY` is set). MAS's own key store (`zz_apikeys.rpy`) was not reused: its file-top comment (`zz_apikeys.rpy:1-3`) prefers keeping keys out of persistent, but `save_keys` cannot persist clearing the last key (early return at `zz_apikeys.rpy:567`) and its API Keys screen shows keys up to 39 characters, i.e. a full Gemini key (`zz_apikeys.rpy:380-381`). See README › Privacy.
- `aichat_settings.rpy` declares `screen aichat_settings_pane` at line 3 and mirrors MAS's API Keys screen per the comment at line 1.
