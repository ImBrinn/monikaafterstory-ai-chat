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
| `functionplugin` | `zz_submods.rpy:359` | `aichat_runtime.rpy:678` (`functionplugin("ch30_loop", priority=100)`) |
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
| `label ch30_loop` | `script-ch30.rpy:2069` | `aichat_runtime.rpy:678` (name string passed to `functionplugin`) |
| `jump ch30_loop` (loop re-entry) | `script-ch30.rpy:2237` (inside `label post_pick_random_topic`, 2233) | — |
| `label ch30_visual_skip` | `script-ch30.rpy:2098` | — |
| `MASAsyncWrapper` class | `zz_threading.rpy:6` | `aichat_runtime.rpy:17` (import), `545`, `652` |
| `MASAsyncWrapper._th_start` | `zz_threading.rpy:149` | — (not referenced by the submod) |
| `mas_can_import` store | `0imports.rpy:3` | `aichat_runtime.rpy:217`, `238` |
| `MASImport_ssl` class | `0imports.rpy:224` | — (reached via `mas_can_import.ssl()`, `aichat_runtime.rpy:238`) |
| `MASImport_certifi` class | `0imports.rpy:25` | `aichat_runtime.rpy:217` (via `mas_can_import.certifi`) |
| `cert_available` property | `0imports.rpy:61` | `aichat_runtime.rpy:218` |
| `mas_utils.can_use_https` | `0utils.rpy:13` | — |
| `certifi.where` | `python-packages/certifi/core.py:29` (installed game only; not in MAS source tree) | `aichat_runtime.rpy:220` |
| `mas_gainAffection` | `script-affection.rpy:2433` | `aichat_runtime.rpy:606` |
| `_mas_getAffection` | `script-affection.rpy:2019` | `aichat_runtime.rpy:605`, `607`; `aichat_talkmenu.rpy:112` |
| `mas_curr_affection` | `script-affection.rpy:49` (init); reassigned at `script-affection.rpy:2397` in `mas_updateAffectionExp` (def at 2360) | `aichat_runtime.rpy:170` (`getattr`); `aichat_talkmenu.rpy:65`, `91` |
| Affection level constants `BROKEN`..`LOVE` | `script-affection.rpy:72-79` (inside `init -900 python in mas_affection`) | — (not referenced by the submod) |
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
| `define m = DynamicCharacter(...)` | `sprite-chart.rpy:134` | `aichat_labels.rpy:14`, `27`, `37`, `43`, `50` (`renpy.say(m, ...)`) |
| `default player` | `definitions.rpy:8028` | `aichat_runtime.rpy:536`, `645` (`store.player`) |
| `default m_name` | `definitions.rpy:8059` | `aichat_runtime.rpy:537`, `646` (`store.m_name`) |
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

`gather_context()` (`aichat_runtime.rpy:485`, called from `start_request` at `aichat_runtime.rpy:541`) reads these on the main thread before every request. All reads are read-only; each field has its own try/except and is simply omitted on failure. MAS paths are relative to the MAS `game/` folder.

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
| `mas_selspr.get_sel_clothes` / `get_sel_hair` / `get_sel_acs` | `zz_selector.rpy:1503` / `1515` / `1491` (in `init -10 python in mas_selspr`, line 635) | `aichat_runtime.rpy:326`, `330`, `346` |
| `MASSelectableSprite.display_name` | `zz_selector.rpy:366` (class at 294) | `aichat_runtime.rpy:290-291`, `339-341` |
| `MASSelectableAccessory.remover` | `zz_selector.rpy:379` (base default), `484` | `aichat_runtime.rpy:347` |
| Default clothes display name `"School Uniform"` | `zz_spriteobjects.rpy:2437-2439` (`mas_clothes_def` at 2421) | — (resolved through the selectable) |
| `mas_current_background` | `zz_backgrounds.rpy:3169` (`= None`), set in `mas_setBackground` (def at 2898, assignment at 2917) | `aichat_runtime.rpy:364`, `391`, `397` |
| `MASFilterableBackground.prompt` (button label = display name) | `zz_backgrounds.rpy:2033` (class at 1927); `"Spaceroom"` at 3174; `"Living room"` at `script-islands-event.rpy:1938` | `aichat_runtime.rpy:394` |
| `MASFilterableBackground.isFltDay` (True day / False night / None) | `zz_backgrounds.rpy:2459` | `aichat_runtime.rpy:400` |
| `mas_current_weather` | `zz_weather.rpy:1076` (`= None`), set at 1006-1008 and 1101-1102 | `aichat_runtime.rpy:367`, `406` |
| `MASFilterableWeather.prompt` (display name) | `zz_weather.rpy:582` (class at 528); names `"Clear"` 933, `"Rain"` 943, `"Snow"` 955, `"Thunder/Lightning"` 967, `"Overcast"` 979 | `aichat_runtime.rpy:409` |
| `songs.getPlayingMusicName` | `zz_music_selector.rpy:115` (in `init -1 python in songs`, line 14); reads `renpy.music.get_playing()` at 128 | `aichat_runtime.rpy:415` |
| `songs.hasMusicMuted` | `zz_music_selector.rpy:106` | `aichat_runtime.rpy:419` |
| `mas_getFirstSesh` | `definitions.rpy:5606` | `aichat_runtime.rpy:424`, `428` |
| `mas_getAbsenceLength` | `definitions.rpy:5584` (= current session start minus `mas_getLastSeshEnd`, 5633) | `aichat_runtime.rpy:438` |
| `mas_getSessionLength` | `definitions.rpy:5570` | `aichat_runtime.rpy:441` |
| `persistent.sessions` (`first_session`, `last_session_end`, `current_session_start`) | `definitions.rpy:8130-8136` (default); `last_session_end` written at `splash.rpy:333`, `current_session_start` at `splash.rpy:168` | `aichat_runtime.rpy:436` |
| `persistent.gender` (`"M"` / `"F"` / `"X"`, default `"M"`) | `definitions.rpy:8124`; set in label `mas_gender` (`script-story-events.rpy:21`, 33-49) and `monika_gender_redo` (`script-story-events.rpy:86`) | `aichat_runtime.rpy:444`, `447-448` (only trusted once either label was seen) |
| `MAS_PRONOUN_GENDER_MAP` | `script-ch30.rpy:297` | `aichat_runtime.rpy:460` |
| `persistent._mas_player_bday` (`datetime.date` or `None`) | `script-story-events.rpy:657` | `aichat_runtime.rpy:464` |
| `persistent._mas_mood_current` (mood event label, set when a mood is picked, never cleared) | `script-moods.rpy:8` (default), `108` (set) | `aichat_runtime.rpy:470` |
| `mas_moods.mood_db` (label -> `Event`; `.prompt` read at `script-moods.rpy:90`) | `script-moods.rpy:44` (in `init -1 python in mas_moods`, line 41) | `aichat_runtime.rpy:473` |
| `renpy.music.get_playing` | `renpy/audio/music.py:360` (Ren'Py install) | `aichat_runtime.rpy:413` |
| `renpy.seen_label` | `renpy/exports.py:1928` (Ren'Py install) | `aichat_runtime.rpy:448` |

Not available in MAS 0.12.20 (so left out): a stored "current time of day" that is always fresh (`mas_globals.time_of_day_4state` is only refreshed by `mas_setTODVars`, so the hour is read directly), a MAS marker for "technical/hidden" accessories (the only signal is the absence of a selectable, which is what the submod uses), and Easter/Thanksgiving-style holidays (none have `mas_is*` checks).

## Scene awareness

`_read_scene()` in `aichat_runtime.rpy` reads what is on screen: the room background, the weather and precipitation, the light filter, the decoration tags that are showing, the props and accessories Monika and the desk carry, the candy bucket count, the gift count and whether the birthday cake is lit. `describe_scene()` and `build_scene_block()` in `aichat_core.rpy` turn it into sentences, with `{player}` standing for the player's name. The descriptions were written from the art in `game/mod_assets`.

| Symbol | Defined at | Used by the submod |
|---|---|---|
| `renpy.showing` | `renpy/exports.py:445` | `aichat_runtime.rpy:375` (`renpy.showing(tag)` for each deco tag) |
| `mas_sprites.get_filter` | `sprite-chart-matrix.rpy:879` | `aichat_runtime.rpy:372` |
| `FLT_DAY` (`"day"`) | `sprite-chart-matrix.rpy:790` | `aichat_core.rpy:446` (`SPACEROOM_LIGHT` key) |
| `FLT_NIGHT` (`"night"`) | `sprite-chart-matrix.rpy:791` | `aichat_core.rpy:454` (`SPACEROOM_LIGHT` key) |
| `FLT_SUNSET` (`"sunset"`) | `sprite-chart-matrix.rpy:792` | `aichat_core.rpy:450` (`SPACEROOM_LIGHT` key) |
| sunset->day fallback map `FLT_FB` | `sprite-chart-matrix.rpy:804-805` | `aichat_core.rpy:444` (comment: sunset skies fall back to day ones) |
| `mas_isNightNow` | `definitions.rpy:6089` | `aichat_runtime.rpy:374` |
| `background_id` attribute | `zz_backgrounds.rpy:2032` | `aichat_runtime.rpy:366` |
| `MBG_DEF = "spaceroom"` | `zz_backgrounds.rpy:3164` | `aichat_core.rpy:435` (`SPACEROOM_ID`) |
| `precip_type` attribute | `zz_weather.rpy:585` | `aichat_runtime.rpy:369` |
| `PRECIP_TYPE_DEF` (`"def"`) | `zz_weather.rpy:201` | — (string value only, the `"def"` key of `SPACEROOM_LIGHT` and `WINDOW_VIEWS` at `aichat_core.rpy` lines 446 and 460) |
| `PRECIP_TYPE_RAIN` (`"rain"`) | `zz_weather.rpy:202` | `aichat_core.rpy:447` (`SPACEROOM_LIGHT` key) |
| `PRECIP_TYPE_OVERCAST` (`"overcast"`) | `zz_weather.rpy:203` | `aichat_core.rpy:448` (`SPACEROOM_LIGHT` key) |
| `PRECIP_TYPE_SNOW` (`"snow"`) | `zz_weather.rpy:204` | `aichat_core.rpy:449` (`SPACEROOM_LIGHT` key) |
| `"thunder"` weather object (`mas_weather_thunder`) | `zz_weather.rpy:966` | `aichat_core.rpy:616` (`== u"thunder"`) |
| `monika_day_room` image | `zz_backgrounds.rpy:3254` | — (not named; the room is read through `background_id` above) |
| `monika_room` image | `zz_backgrounds.rpy:3255` | — (not named; the room is read through `background_id` above) |
| `monika_rain_room` image | `zz_backgrounds.rpy:3261` | — (not named; the room is read through `background_id` above) |
| `monika_snow_room_day` image | `zz_backgrounds.rpy:3267` | — (not named; the room is read through `background_id` above) |
| `def_weather` window sky image | `zz_weather.rpy:7` | — (not named; the sky is described from `precip_type` and the light filter) |
| `rain_weather` window sky image | `zz_weather.rpy:29` | — (not named; the sky is described from `precip_type` and the light filter) |
| `overcast_weather` window sky image | `zz_weather.rpy:46` | — (not named; the sky is described from `precip_type` and the light filter) |
| `snow_weather` window sky image | `zz_weather.rpy:63` | — (not named; the sky is described from `precip_type` and the light filter) |
| `mas_d25_tree` | `script-holidays.rpy:2250` (image), `script-holidays.rpy:2307` (register_img) | `aichat_core.rpy:476` (`DECO_DESCRIPTIONS`) |
| `mas_d25_banners` | `script-holidays.rpy:2201` (image), `script-holidays.rpy:2295` (register_img) | `aichat_core.rpy:482` (`DECO_DESCRIPTIONS`) |
| `mas_d25_garlands` | `script-holidays.rpy:2231` (image), `script-holidays.rpy:2301` (register_img) | `aichat_core.rpy:486` (`DECO_DESCRIPTIONS`) |
| `mas_d25_lights` | `script-holidays.rpy:2211` (image), `script-holidays.rpy:2319` (register_img) | `aichat_core.rpy:490` (`DECO_DESCRIPTIONS`) |
| `mas_mistletoe` | `script-holidays.rpy:2205` (image), `script-holidays.rpy:3336` (`show` line) | `aichat_core.rpy:494` (`DECO_DESCRIPTIONS`) |
| `mas_o31_garlands` | `script-holidays.rpy:262` (image), `script-holidays.rpy:316` (register_img) | `aichat_core.rpy:495` (`DECO_DESCRIPTIONS`) |
| `mas_o31_ceiling_lights` | `script-holidays.rpy:218` (image), `script-holidays.rpy:323` (register_img) | `aichat_core.rpy:496` (`DECO_DESCRIPTIONS`) |
| `mas_o31_ceiling_deco` | `script-holidays.rpy:265` (image), `script-holidays.rpy:330` (register_img) | `aichat_core.rpy:497` (`DECO_DESCRIPTIONS`) |
| `mas_o31_cobwebs` | `script-holidays.rpy:263` (image), `script-holidays.rpy:297` (register_img) | `aichat_core.rpy:498` (`DECO_DESCRIPTIONS`) |
| `mas_o31_cat_frame` | `script-holidays.rpy:238` (image), `script-holidays.rpy:279` (register_img) | `aichat_core.rpy:499` (`DECO_DESCRIPTIONS`) |
| `mas_o31_wall_bats` | `script-holidays.rpy:266` (image), `script-holidays.rpy:285` (register_img) | `aichat_core.rpy:502` (`DECO_DESCRIPTIONS`) |
| `mas_o31_wall_candle` | `script-holidays.rpy:233` (image), `script-holidays.rpy:273` (register_img) | `aichat_core.rpy:503` (`DECO_DESCRIPTIONS`) |
| `mas_o31_window_ghost` | `script-holidays.rpy:264` (image), `script-holidays.rpy:291` (register_img) | `aichat_core.rpy:504` (`DECO_DESCRIPTIONS`) |
| `mas_o31_jack_o_lantern` | `script-holidays.rpy:228` (image), `script-holidays.rpy:310` (register_img) | `aichat_core.rpy:505` (`DECO_DESCRIPTIONS`) |
| `mas_o31_candles` | `script-holidays.rpy:223` (image), `script-holidays.rpy:304` (register_img) | `aichat_core.rpy:507` (`DECO_DESCRIPTIONS`) |
| `mas_o31_vignette` | `script-holidays.rpy:268` (image), `script-holidays.rpy:337` (register_img) | `aichat_core.rpy:510` (`DECO_DESCRIPTIONS`) |
| `mas_bday_banners` | `script-holidays.rpy:7225` (image), `script-holidays.rpy:7309` (`renpy.show` line) | `aichat_core.rpy:511` (`DECO_DESCRIPTIONS`) |
| `mas_bday_balloons` | `script-holidays.rpy:7229` (image), `script-holidays.rpy:7310` (`renpy.show` line) | `aichat_core.rpy:513` (`DECO_DESCRIPTIONS`) |
| `mas_bday_cake_monika` | `script-holidays.rpy:7207` (image), `script-holidays.rpy:7307` (`renpy.show` line) | `aichat_core.rpy:516` (`DECO_DESCRIPTIONS`) |
| `mas_bday_cake_player` | `script-holidays.rpy:7216` (image), `script-holidays.rpy:5599` (`renpy.show` line) | `aichat_core.rpy:522` (`DECO_DESCRIPTIONS`) |
| `mas_d25_gifts` | `script-holidays.rpy:2274` (image), `script-holidays.rpy:2313` (register_img) | `aichat_core.rpy:529` (`SCENE_DECO_TAGS`), `aichat_core.rpy:625` (`"mas_d25_gifts" in decos`) |
| `persistent._mas_d25_gifts_given` | `script-holidays.rpy:1734` | `aichat_runtime.rpy:376` |
| gift-pile thresholds in the `mas_d25_gifts` ConditionSwitch (0 / 1-2 / 3-4 / 5 or more) | `script-holidays.rpy:2275-2278` | `aichat_core.rpy:625` (gift count), `aichat_core.rpy:629` (pile sentence) |
| `mas_bday_cake_lit` | `script-holidays.rpy:7203` | `aichat_runtime.rpy:377` |
| `mas_getGiftStatsForDate` | `zz_reactions.rpy:768` | `aichat_runtime.rpy:360` (candy bucket count) |
| `persistent._mas_o31_tt_count` | `script-holidays.rpy:180` | `aichat_runtime.rpy:360` (candy bucket count) |
| `mug` | `zz_spriteobjects.rpy:1088` | `aichat_core.rpy:532` (`PROP_DESCRIPTIONS`) |
| `hotchoc_mug` | `zz_spriteobjects.rpy:1218` | `aichat_core.rpy:533` (`PROP_DESCRIPTIONS`) |
| `thermos_mug` | `zz_spriteobjects.rpy:1106` | `aichat_core.rpy:534` (`PROP_DESCRIPTIONS`) |
| `roses` | `zz_spriteobjects.rpy:2283` | `aichat_core.rpy:537` (`PROP_DESCRIPTIONS`) |
| `quetzalplushie` | `zz_spriteobjects.rpy:1538` | `aichat_core.rpy:538` (`PROP_DESCRIPTIONS`) |
| `quetzalplushie_mid` | `zz_spriteobjects.rpy:1574` | `aichat_core.rpy:539` (`PROP_DESCRIPTIONS`) |
| `quetzalplushie_antlers` | `zz_spriteobjects.rpy:1558` | `aichat_core.rpy:540` (`PROP_DESCRIPTIONS`) |
| `quetzalplushie_santahat` | `zz_spriteobjects.rpy:1594` | `aichat_core.rpy:541` (`PROP_DESCRIPTIONS`) |
| `quetzalplushie_santahat_mid` | `zz_spriteobjects.rpy:1612` | `aichat_core.rpy:542` (`PROP_DESCRIPTIONS`) |
| `candycane` | `zz_spriteobjects.rpy:1052` | `aichat_core.rpy:543` (`PROP_DESCRIPTIONS`) |
| `christmas_cookies` | `zz_spriteobjects.rpy:1070` | `aichat_core.rpy:544` (`PROP_DESCRIPTIONS`) |
| `heartchoc` | `zz_spriteobjects.rpy:1200` | `aichat_core.rpy:547` (`PROP_DESCRIPTIONS`) |
| `desk_lantern` | `zz_spriteobjects.rpy:2327` | `aichat_core.rpy:548` (`PROP_DESCRIPTIONS`) |
| `promisering` | `zz_spriteobjects.rpy:1507` | `aichat_core.rpy:552` (`PROP_DESCRIPTIONS`) |
| `ear_rose` | `zz_spriteobjects.rpy:1128` | `aichat_core.rpy:553` (`PROP_DESCRIPTIONS`) |
| `flower_crown` | `zz_spriteobjects.rpy:1490` | `aichat_core.rpy:554` (`PROP_DESCRIPTIONS`) |
| `grayhearts_hairclip` | `zz_spriteobjects.rpy:1408` | `aichat_core.rpy:555` (`PROP_DESCRIPTIONS`) |
| `pinkdiamonds_hairclip` | `zz_spriteobjects.rpy:1436` | `aichat_core.rpy:556` (`PROP_DESCRIPTIONS`) |
| `holly_hairclip` | `zz_spriteobjects.rpy:1463` | `aichat_core.rpy:557` (`PROP_DESCRIPTIONS`) |
| `musicnote_necklace_gold` | `zz_spriteobjects.rpy:1236` | `aichat_core.rpy:558` (`PROP_DESCRIPTIONS`) |
| `diamond_necklace_pink` | `zz_spriteobjects.rpy:1267` | `aichat_core.rpy:559` (`PROP_DESCRIPTIONS`) |
| `earrings_diamond_pink` | `zz_spriteobjects.rpy:2349` | `aichat_core.rpy:560` (`PROP_DESCRIPTIONS`) |
| `hairties_bracelet_brown` | `zz_spriteobjects.rpy:1165` | `aichat_core.rpy:561` (`PROP_DESCRIPTIONS`) |
| `marisa_witchhat` | `zz_spriteobjects.rpy:1319` | `aichat_core.rpy:562` (`PROP_DESCRIPTIONS`) |
| `marisa_strandbow` | `zz_spriteobjects.rpy:1298` | `aichat_core.rpy:563` (`PROP_DESCRIPTIONS`) |
| `rin_ears` | `zz_spriteobjects.rpy:1390` | `aichat_core.rpy:564` (`PROP_DESCRIPTIONS`) |
| `rin_bows_front` | `zz_spriteobjects.rpy:1353` | `aichat_core.rpy:565` (`PROP_DESCRIPTIONS`) |
| `water_drops` | `zz_spriteobjects.rpy:2377` | `aichat_core.rpy:566` (`PROP_DESCRIPTIONS`) |
| `ahoge_heart` | `zz_spriteobjects.rpy:931` | `aichat_core.rpy:567` (`PROP_DESCRIPTIONS`), `aichat_core.rpy:642` |
| `desk_candy_jack` | `zz_spriteobjects.rpy:2301` | `aichat_core.rpy:575` (`SCENE_PROP_NAMES`), `aichat_core.rpy:639` |
| other ahoge accessories (`ahoge_*`, read through `is_ahoge`) | `zz_spriteobjects.rpy:880`, `zz_spriteobjects.rpy:1035` | `aichat_core.rpy:597` (`is_ahoge`), `aichat_runtime.rpy:343` |

## Player facts

`_read_player_facts()` in `aichat_runtime.rpy` reads each name in `PLAYER_FACT_ATTRS` (the raw `persistent` values, `None` when the name is missing); `describe_player_facts()` in `aichat_core.rpy` turns them into sentences using the `PLAYER_FACTS` entries. Unknown or never-asked values produce nothing.

| Symbol | Defined at | Used by the submod |
|---|---|---|
| `persistent._mas_pm_a_hater` | `script-topics.rpy:5752` | `aichat_core.rpy:1061` |
| `persistent._mas_pm_added_custom_bgm` | `zz_music_selector.rpy:11` | `aichat_core.rpy:1125` |
| `persistent._mas_pm_bakes` | `script-topics.rpy:5706` | `aichat_core.rpy:913` |
| `persistent._mas_pm_called_moni_a_bad_name` | `script-affection.rpy:2795` | `aichat_core.rpy:1088` |
| `persistent._mas_pm_cares_about_dokis` | `script-topics.rpy:13653` | `aichat_core.rpy:1046` |
| `persistent._mas_pm_cares_island_progress` | `script-islands-event.rpy:2017` | `aichat_core.rpy:1104` |
| `persistent._mas_pm_currently_bullied` | `script-topics.rpy:10974` | `aichat_core.rpy:776` |
| `persistent._mas_pm_d25_mistletoe_kiss` | `script-holidays.rpy:3191` | `aichat_core.rpy:1102` |
| `persistent._mas_pm_do_smoke` | `script-topics.rpy:8671` | `aichat_core.rpy:849` |
| `persistent._mas_pm_do_smoke_quit` | `script-topics.rpy:8674` | `aichat_core.rpy:849` |
| `persistent._mas_pm_do_smoke_quit_succeeded_before` | `script-topics.rpy:8677` | `aichat_core.rpy:850` |
| `persistent._mas_pm_donate_charity` | `script-topics.rpy:8890` | `aichat_core.rpy:863` |
| `persistent._mas_pm_drawn_art` | `script-topics.rpy:4373` | `aichat_core.rpy:1070` |
| `persistent._mas_pm_drinks_soda` | `script-topics.rpy:7388` | `aichat_core.rpy:1038` |
| `persistent._mas_pm_driving_been_in_accident` | `script-topics.rpy:10792` | `aichat_core.rpy:796` |
| `persistent._mas_pm_driving_can_drive` | `script-topics.rpy:10786` | `aichat_core.rpy:795` |
| `persistent._mas_pm_driving_learning` | `script-topics.rpy:10789` | `aichat_core.rpy:795` |
| `persistent._mas_pm_driving_post_accident` | `script-topics.rpy:10795` | `aichat_core.rpy:796` |
| `persistent._mas_pm_eat_fast_food` | `script-topics.rpy:10479` | `aichat_core.rpy:1040` |
| `persistent._mas_pm_ever_let_monika_win_on_purpose` | `pong.rpy:6` | `aichat_core.rpy:1127` |
| `persistent._mas_pm_eye_color` | `script-topics.rpy:12187` | `aichat_core.rpy:686` |
| `persistent._mas_pm_fam_like_monika` | `script-topics.rpy:10424` | `aichat_core.rpy:1067` |
| `persistent._mas_pm_feels_lonely_sometimes` | `script-topics.rpy:11158` | `aichat_core.rpy:773` |
| `persistent._mas_pm_few_friends` | `script-topics.rpy:11155` | `aichat_core.rpy:765` |
| `persistent._mas_pm_gets_snow` | `script-topics.rpy:14014` | `aichat_core.rpy:730` |
| `persistent._mas_pm_given_false_justice` | `script-topics.rpy:11688` | `aichat_core.rpy:960` |
| `persistent._mas_pm_gone_to_anime_con` | `script-topics.rpy:17866` | `aichat_core.rpy:946` |
| `persistent._mas_pm_gone_to_comic_con` | `script-topics.rpy:17865` | `aichat_core.rpy:946` |
| `persistent._mas_pm_gone_to_prom` | `script-topics.rpy:9589` | `aichat_core.rpy:876` |
| `persistent._mas_pm_got_a_fresh_start` | `script-holidays.rpy:4276` | `aichat_core.rpy:1092` |
| `persistent._mas_pm_had_prom_date` | `script-topics.rpy:9595` | `aichat_core.rpy:876` |
| `persistent._mas_pm_had_relationships_just_one` | `script-topics.rpy:10328` | `aichat_core.rpy:837` |
| `persistent._mas_pm_had_relationships_many` | `script-topics.rpy:10327` | `aichat_core.rpy:837` |
| `persistent._mas_pm_hair_color` | `script-topics.rpy:12188` | `aichat_core.rpy:703` |
| `persistent._mas_pm_hair_length` | `script-topics.rpy:12189` | `aichat_core.rpy:688` |
| `persistent._mas_pm_hangs_d25_lights` | `script-holidays.rpy:3003` | `aichat_core.rpy:1099` |
| `persistent._mas_pm_has_been_to_amusement_park` | `script-topics.rpy:10231` | `aichat_core.rpy:958` |
| `persistent._mas_pm_has_bullied_people` | `script-topics.rpy:10971` | `aichat_core.rpy:777` |
| `persistent._mas_pm_has_code_experience` | `script-topics.rpy:15024` | `aichat_core.rpy:911` |
| `persistent._mas_pm_has_contributed_to_mas` | `script-topics.rpy:4189` | `aichat_core.rpy:1073` |
| `persistent._mas_pm_has_friends` | `script-topics.rpy:11152` | `aichat_core.rpy:765` |
| `persistent._mas_pm_has_piano_experience` | `script-topics.rpy:7677` | `aichat_core.rpy:929` |
| `persistent._mas_pm_have_fam` | `script-topics.rpy:9010` | `aichat_core.rpy:733` |
| `persistent._mas_pm_have_fam_mess` | `script-topics.rpy:9019` | `aichat_core.rpy:733` |
| `persistent._mas_pm_have_fam_mess_better` | `script-topics.rpy:9023` | `aichat_core.rpy:734` |
| `persistent._mas_pm_have_fam_sibs` | `script-topics.rpy:9013` | `aichat_core.rpy:733` |
| `persistent._mas_pm_height` | `script-topics.rpy:12197` | `aichat_core.rpy:684` |
| `persistent._mas_pm_is_bullying_victim` | `script-topics.rpy:10968` | `aichat_core.rpy:776` |
| `persistent._mas_pm_is_fast_reader` | `script-story-events.rpy:2010` | `aichat_core.rpy:943` |
| `persistent._mas_pm_is_trans` | `script-story-events.rpy:7` | `aichat_core.rpy:681` |
| `persistent._mas_pm_lang_jpn` | `script-topics.rpy:6110` | `aichat_core.rpy:916` |
| `persistent._mas_pm_lang_other` | `script-topics.rpy:6107` | `aichat_core.rpy:916` |
| `persistent._mas_pm_last_promoted_d` | `script-greetings.rpy:3153` | `aichat_core.rpy:1095` |
| `persistent._mas_pm_like_jazz` | `script-topics.rpy:7833` | `aichat_core.rpy:1021` |
| `persistent._mas_pm_like_mint_ice_cream` | `script-topics.rpy:6500` | `aichat_core.rpy:1036` |
| `persistent._mas_pm_like_orchestral_music` | `script-topics.rpy:7671` | `aichat_core.rpy:1019` |
| `persistent._mas_pm_like_other_music` | `script-topics.rpy:9161` | `aichat_core.rpy:1034` |
| `persistent._mas_pm_like_other_music_history` | `script-topics.rpy:9164` | `aichat_core.rpy:1034` |
| `persistent._mas_pm_like_playing_sports` | `script-topics.rpy:7562` | `aichat_core.rpy:1000` |
| `persistent._mas_pm_like_playing_tennis` | `script-topics.rpy:7565` | `aichat_core.rpy:1000` |
| `persistent._mas_pm_like_rap` | `script-topics.rpy:1879` | `aichat_core.rpy:1013` |
| `persistent._mas_pm_like_rock_n_roll` | `script-topics.rpy:7283` | `aichat_core.rpy:1015` |
| `persistent._mas_pm_like_vocaloids` | `script-topics.rpy:5914` | `aichat_core.rpy:1017` |
| `persistent._mas_pm_liked_grad_speech` | `script-topics.rpy:11368` | `aichat_core.rpy:1108` |
| `persistent._mas_pm_likes_board_games` | `script-topics.rpy:14848` | `aichat_core.rpy:998` |
| `persistent._mas_pm_likes_horror` | `script-topics.rpy:1808` | `aichat_core.rpy:972` |
| `persistent._mas_pm_likes_nature` | `script-topics.rpy:16683` | `aichat_core.rpy:984` |
| `persistent._mas_pm_likes_poetry` | `script-topics.rpy:13487` | `aichat_core.rpy:991` |
| `persistent._mas_pm_likes_rain` | `script-topics.rpy:2262` | `aichat_core.rpy:970` |
| `persistent._mas_pm_likes_singing_d25_carols` | `script-holidays.rpy:2926` | `aichat_core.rpy:1097` |
| `persistent._mas_pm_likes_spoops` | `script-topics.rpy:1809` | `aichat_core.rpy:972` |
| `persistent._mas_pm_likes_travelling` | `script-topics.rpy:10263` | `aichat_core.rpy:986` |
| `persistent._mas_pm_listened_to_grad_speech` | `script-topics.rpy:11365` | `aichat_core.rpy:1108` |
| `persistent._mas_pm_live_in_city` | `script-topics.rpy:5279` | `aichat_core.rpy:724` |
| `persistent._mas_pm_live_near_beach` | `script-topics.rpy:9332` | `aichat_core.rpy:726` |
| `persistent._mas_pm_live_south_hemisphere` | `script-topics.rpy:14013` | `aichat_core.rpy:728` |
| `persistent._mas_pm_longest_held_monika` | `script-topics.rpy:2344` | `aichat_core.rpy:1132` |
| `persistent._mas_pm_love_yourself` | `script-topics.rpy:940` | `aichat_core.rpy:965` |
| `persistent._mas_pm_meditates` | `script-topics.rpy:7627` | `aichat_core.rpy:792` |
| `persistent._mas_pm_monika_cute_as_natsuki` | `script-compliments.rpy:645` | `aichat_core.rpy:1090` |
| `persistent._mas_pm_monika_deletion_justice` | `script-topics.rpy:11691` | `aichat_core.rpy:1058` |
| `persistent._mas_pm_monika_evil` | `script-topics.rpy:10667` | `aichat_core.rpy:1049` |
| `persistent._mas_pm_monika_evil_but_ok` | `script-topics.rpy:10671` | `aichat_core.rpy:1049` |
| `persistent._mas_pm_no_fam_bother` | `script-topics.rpy:9016` | `aichat_core.rpy:734` |
| `persistent._mas_pm_no_prom` | `script-topics.rpy:9607` | `aichat_core.rpy:878` |
| `persistent._mas_pm_owns_car` | `script-topics.rpy:12007` | `aichat_core.rpy:816` |
| `persistent._mas_pm_owns_car_type` | `script-topics.rpy:12010` | `aichat_core.rpy:816` |
| `persistent._mas_pm_play_jazz` | `script-topics.rpy:7836` | `aichat_core.rpy:1021` |
| `persistent._mas_pm_plays_instrument` | `script-topics.rpy:7674` | `aichat_core.rpy:929` |
| `persistent._mas_pm_prom_good` | `script-topics.rpy:9592` | `aichat_core.rpy:876` |
| `persistent._mas_pm_prom_monika` | `script-topics.rpy:9598` | `aichat_core.rpy:877` |
| `persistent._mas_pm_prom_not_interested` | `script-topics.rpy:9601` | `aichat_core.rpy:877` |
| `persistent._mas_pm_prom_shy` | `script-topics.rpy:9604` | `aichat_core.rpy:878` |
| `persistent._mas_pm_read_jekyll_hyde` | `script-topics.rpy:17771` | `aichat_core.rpy:995` |
| `persistent._mas_pm_read_yellow_wp` | `script-topics.rpy:10570` | `aichat_core.rpy:993` |
| `persistent._mas_pm_religious` | `script-topics.rpy:847` | `aichat_core.rpy:963` |
| `persistent._mas_pm_see_therapist` | `script-topics.rpy:9762` | `aichat_core.rpy:788` |
| `persistent._mas_pm_shaves_hair` | none declared | `aichat_core.rpy:695` |
| `persistent._mas_pm_skin_tone` | `script-topics.rpy:12190` | `aichat_core.rpy:705` |
| `persistent._mas_pm_social_personality` | `script-topics.rpy:16507` | `aichat_core.rpy:716` |
| `persistent._mas_pm_swear_frequency` | `script-topics.rpy:17090` | `aichat_core.rpy:1118` |
| `persistent._mas_pm_taken_monika_out` | `zz_dockingstation.rpy:12` | `aichat_core.rpy:1123` |
| `persistent._mas_pm_total_held_monika` | `script-topics.rpy:2347` | `aichat_core.rpy:1132` |
| `persistent._mas_pm_units_height_metric` | `script-topics.rpy:12200` | `aichat_core.rpy:684` |
| `persistent._mas_pm_volunteer_charity` | `script-topics.rpy:8893` | `aichat_core.rpy:863` |
| `persistent._mas_pm_wants_to_contribute_to_mas` | `script-topics.rpy:4192` | `aichat_core.rpy:1073` |
| `persistent._mas_pm_watch_mangime` | `script-topics.rpy:7890` | `aichat_core.rpy:1011` |
| `persistent._mas_pm_wearsRing` | `script-topics.rpy:7463` | `aichat_core.rpy:1044` |
| `persistent._mas_pm_will_change` | `script-greetings.rpy:1276` | `aichat_core.rpy:1085` |
| `persistent._mas_pm_works_out` | `script-topics.rpy:15305` | `aichat_core.rpy:790` |
| `persistent._mas_pm_would_come_to_spaceroom` | `script-topics.rpy:11924` | `aichat_core.rpy:1064` |
| `persistent._mas_pm_would_like_mt_peak` | `script-topics.rpy:4822` | `aichat_core.rpy:988` |
| `persistent._mas_penname` | `script-topics.rpy:6162` | `aichat_core.rpy:710` |
| `persistent._mas_player_nicknames` | `script-affection.rpy:2995` | `aichat_core.rpy:712` |
| `persistent._mas_monika_nickname` | `definitions.rpy:8046` | `aichat_core.rpy:714` |
| `persistent._mas_first_kiss` | `special-effects.rpy:1064` | `aichat_core.rpy:1129` |
| `persistent.sessions` | `definitions.rpy:8132` | `aichat_core.rpy:1137` |
| `persistent._mas_chess_stats` | `chess.rpy:2` | `aichat_core.rpy:1138` |
| `persistent._mas_pong_difficulty` | `pong.rpy:2` | `aichat_core.rpy:1139` |
| `persistent._mas_game_nou_wins` | `zz_cardgames.rpy:6` | `aichat_core.rpy:1140` |
| `persistent._mas_ever_won` | `definitions.rpy:8129` | `aichat_core.rpy:1141` |
| `persistent._mas_filereacts_historic` | `zz_reactions.rpy:16` | `aichat_core.rpy:1144` |

Skipped `_mas_pm_*` variables (not in the fact list):

- `_mas_pm_accomplished_resolutions`: migrated to _mas_nye_* and deleted in updates.rpy:585
- `_mas_pm_ate_breakfast_times`: counter; the increments are commented out (script-farewells.rpy:1529-1556), never changes from [0,0,0]
- `_mas_pm_ate_dinner_times`: counter, increments commented out
- `_mas_pm_ate_late_times`: counter, increment commented out
- `_mas_pm_ate_lunch_times`: counter, increments commented out
- `_mas_pm_ate_snack_times`: counter, increments commented out
- `_mas_pm_boop_stats`: declared in zz_extrasmenu.rpy:232 but never written anywhere
- `_mas_pm_failed_fresh_start`: affection-state flag at New Year (script-holidays.rpy:4346,4399), not a stated fact
- `_mas_pm_gamed_late`: counter, increment commented out
- `_mas_pm_has_new_years_res`: migrated to _mas_nye_* and deleted in updates.rpy:593
- `_mas_pm_has_rpy`: technical: .rpy files present in install (script-story-events.rpy:1797-1837)
- `_mas_pm_has_went_back_in_time`: technical clock-jump detection (script-ch30.rpy:39)
- `_mas_pm_is_righty`: only read (zz_cardgames.rpy:579), never set or declared
- `_mas_pm_likes_islands`: only in commented-out code
- `_mas_pm_likes_panties`: deliberately withheld: topic is flagged sensitive=True in MAS (script-topics.rpy:6813); still catalogued below in sensitive note
- `_mas_pm_live_north_hemisphere`: only appears in comments, never set
- `_mas_pm_no_hair_no_talk`: player declined to discuss hair loss; not a fact
- `_mas_pm_no_talk_fam`: declined to discuss family; not a fact
- `_mas_pm_no_talk_panties`: declined to discuss; not a fact
- `_mas_pm_shared_appearance`: consent flag for the appearance questions, not a fact
- `_mas_pm_shaved_hair`: declared (script-topics.rpy:12192) but never set; real var is _mas_pm_shaves_hair
- `_mas_pm_snitched_on_chibika`: one-off gag choice with two different set sites; ambiguous
- `_mas_pm_zoomed_in`: first-time-use gate for the extra-menu zoom dialogue
- `_mas_pm_zoomed_in_max`: first-time-use gate
- `_mas_pm_zoomed_out`: first-time-use gate

Other persistents considered and skipped:
- `_mas_chess_difficulty/_quicksave/_dlg_actions/_timed_disable/_3_edit_sorry/_mangle_all/_skip_file_checks` (settings/technical)
- `_mas_pong_difficulty_change_next_game*` (temporary powerup)
- `_mas_game_nou_points/_abandoned/_house_rules` (in-progress match state/settings)
- `_mas_hangman_playername` (technical)
- `_mas_piano_keymaps/_mas_pnml_data` (key bindings/song data)
- `_mas_d25_gifts_given` (decoration counter, reset yearly)
- `_mas_filereacts_* other maps` (bookkeeping)
- `_mas_filereacts_sprite_reacted` (pending queue)

## Ren'Py engine

| Symbol | Defined at | Used by the submod |
|---|---|---|
| `label_overrides` (config dict) | `renpy/config.py:332` | `aichat_talkmenu.rpy:9` |
| `label_overrides` lookups | `renpy/script.py:848`, `renpy/script.py:867` | — |
| `old_substitutions` | `renpy/config.py:455` | `aichat_runtime.rpy:617` (read); `aichat_core.rpy:2031` (own parameter of `escape_renpy_text`) |
| `new_substitutions` | `renpy/config.py:452` | — |
| `def say` | `renpy/exports.py:1110` | `aichat_labels.rpy:14`, `27`, `37`, `43`, `50` (`renpy.say`) |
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
| `def _(s)` (translation function) | `renpy/minstore.py:49` | `aichat_runtime.rpy:102`, `113`, `116` |
| `RevertableObject as object` | `renpy/minstore.py:39` | — (submod's own `class _Runtime(__builtin__.object)` at `aichat_runtime.rpy:38`) |

## Notes

- The Gemini key is stored in `persistent._aichat_api_key` as the brief requires (unless `GEMINI_API_KEY` is set). MAS's own key store (`zz_apikeys.rpy`) was not reused: its file-top comment (`zz_apikeys.rpy:1-3`) prefers keeping keys out of persistent, but `save_keys` cannot persist clearing the last key (early return at `zz_apikeys.rpy:567`) and its API Keys screen shows keys up to 39 characters, i.e. a full Gemini key (`zz_apikeys.rpy:380-381`). See README › Privacy.
- `aichat_settings.rpy` declares `screen aichat_settings_pane` at line 3 and mirrors MAS's API Keys screen per the comment at line 1.
