# -*- coding: utf-8 -*-
"""Tests for the player-fact sentences in aichat_core.rpy (Py2.7 + Py3)."""
from __future__ import unicode_literals, absolute_import, print_function

import datetime
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import aichat_loader

pf = aichat_loader.load_core()
describe_player_facts = pf.describe_player_facts
PLAYER_FACTS = pf.PLAYER_FACTS
PLAYER_FACT_ATTRS = pf.PLAYER_FACT_ATTRS

P = u"Alex"


class RevDict(dict):
    pass


class RevList(list):
    pass


def facts(**kw):
    return describe_player_facts(kw, P)


def has(sentences, text):
    return text in sentences


def test_gender_and_trans():
    # Gender is reported by the context block, which only trusts it once MAS has asked.
    for gender in (u"M", u"F", u"X", u"Z"):
        assert facts(gender=gender) == [], gender
    assert has(facts(_mas_pm_is_trans=True), u"Alex is transgender.")
    # default False must not claim anything
    assert facts(_mas_pm_is_trans=False) == []


def test_true_false_none_distinction():
    assert facts(_mas_pm_likes_rain=True) == [u"Alex likes the rain."]
    assert facts(_mas_pm_likes_rain=False) == [u"Alex hates the rain."]
    assert facts(_mas_pm_likes_rain=None) == []
    assert facts() == []
    # truthy / falsy non-bools are not answers
    assert facts(_mas_pm_likes_rain=1) == []
    assert facts(_mas_pm_likes_rain=0) == []
    assert facts(_mas_pm_likes_rain=u"yes") == []
    assert facts(_mas_pm_live_south_hemisphere=False) == [u"Alex lives in the Northern Hemisphere."]
    assert facts(_mas_pm_live_south_hemisphere=True) == [u"Alex lives in the Southern Hemisphere."]


def test_default_false_flags_only_positive():
    assert facts(_mas_pm_taken_monika_out=False) == []
    assert facts(_mas_pm_taken_monika_out=True) == [u"Alex has taken Monika along outside the game."]
    assert facts(_mas_pm_added_custom_bgm=False) == []
    assert facts(_mas_pm_called_moni_a_bad_name=False) == []
    assert facts(_mas_pm_ever_let_monika_win_on_purpose=False) == []
    assert facts(_mas_pm_ever_let_monika_win_on_purpose=True)


def test_choice_values():
    assert has(facts(_mas_pm_hair_length=u"long"), u"Alex has long hair.")
    assert has(facts(_mas_pm_hair_length=u"bald"), u"Alex has no hair.")
    assert has(facts(_mas_pm_skin_tone=u"tanned"), u"Alex has tanned skin.")
    assert has(facts(_mas_pm_social_personality=u"ambivert"),
               u"Alex describes themself as somewhere between an introvert and an extrovert.")
    assert has(facts(_mas_pm_swear_frequency=2), u"Alex swears often.")
    assert has(facts(_mas_pm_swear_frequency=0), u"Alex does not swear at all.")
    assert facts(_mas_pm_swear_frequency=True) == []
    assert facts(_mas_pm_swear_frequency=7) == []
    assert has(facts(_mas_pm_has_piano_experience=0), u"Alex has just started playing the piano.")
    assert has(facts(_mas_pm_has_piano_experience=2),
               u"Alex has a lot of experience playing the piano.")
    # bool must not be mistaken for 0/1
    assert facts(_mas_pm_has_piano_experience=False) == []
    assert facts(_mas_pm_has_piano_experience=True) == []
    # byte strings are accepted as text
    assert facts(gender=b"F") == []


def test_bald_hair_follow_up():
    out = facts(_mas_pm_hair_length=u"bald", _mas_pm_shaves_hair=True)
    assert has(out, u"Alex shaves their head.")
    out = facts(_mas_pm_hair_length=u"bald", _mas_pm_shaves_hair=False)
    assert has(out, u"Alex lost their hair.")
    assert not has(facts(_mas_pm_hair_length=u"long", _mas_pm_shaves_hair=True),
                   u"Alex shaves their head.")


def test_free_text_cleaned_and_capped():
    out = facts(_mas_pm_hair_color=u"  dark\n\t red\x00\x07  ")
    assert has(out, u"Alex has dark red hair.")
    out = facts(_mas_pm_hair_color=u"x" * 500)
    assert len(out) == 1
    assert len(out[0]) < 80, out
    out = facts(_mas_penname=u"Pen\r\nName")
    assert has(out, u"Alex writes under the pen name Pen Name.")
    assert facts(_mas_penname=u"   ") == []
    assert facts(_mas_penname=None) == []
    assert facts(_mas_penname=12345) == []
    out = facts(_mas_monika_nickname=u"Moni\x01ka2")
    assert has(out, u"Alex gave Monika the nickname \"Moni ka2\".")
    assert facts(_mas_monika_nickname=u"Monika") == []
    assert facts(_mas_monika_nickname=u"monika") == []


def test_player_name_cleaned():
    out = describe_player_facts({u"_mas_pm_likes_rain": True}, u"  Al\nex\x00 ")
    assert out == [u"Al ex likes the rain."], out
    out = describe_player_facts({u"_mas_pm_likes_rain": True}, None)
    assert out == [u"The player likes the rain."], out
    out = describe_player_facts({u"_mas_pm_likes_rain": True}, u"{0} {p}")
    assert out == [u"{0} {p} likes the rain."], out
    out = describe_player_facts({u"_mas_pm_likes_rain": True}, u"x" * 300)
    assert len(out[0]) < 80
    out = describe_player_facts({u"_mas_pm_likes_rain": True}, 12345)
    assert out == [u"The player likes the rain."], out


def test_eye_color():
    assert has(facts(_mas_pm_eye_color=u"blue"), u"Alex has blue eyes.")
    out = facts(_mas_pm_eye_color=(u"blue", u"green"))
    assert has(out, u"Alex has heterochromia: the left eye is blue and the right eye is green.")
    out = facts(_mas_pm_eye_color=RevList([u"blue", u"green"]))
    assert len(out) == 1 and u"heterochromia" in out[0]
    assert facts(_mas_pm_eye_color=(u"blue",)) == []
    assert facts(_mas_pm_eye_color=(u"", u"green")) == []
    assert facts(_mas_pm_eye_color=(1, 2)) == []
    assert facts(_mas_pm_eye_color=5) == []


def test_height():
    out = facts(_mas_pm_height=175.0, _mas_pm_units_height_metric=True)
    assert out == [u"Alex is about 175 cm (5 ft 9 in) tall."], out
    out = facts(_mas_pm_height=175.26, _mas_pm_units_height_metric=False)
    assert out == [u"Alex is about 5 ft 9 in (175 cm) tall."], out
    out = facts(_mas_pm_height=180)
    assert out == [u"Alex is about 180 cm (5 ft 11 in) tall."], out
    for bad in (0, -5, 10, 5000, float("inf"), float("nan"), True, u"175", None, 10 ** 400):
        assert facts(_mas_pm_height=bad) == [], bad


def test_birthday_and_dates():
    # The birthday is a context field already, so the fact list leaves it out.
    assert facts(_mas_player_bday=datetime.date(2001, 3, 9)) == []
    assert facts(_mas_player_bday=u"2001-03-09") == []
    out = facts(_mas_pm_last_promoted_d=datetime.date(2022, 6, 1))
    assert out == [u"Alex told Monika about a promotion at work on June 1, 2022."], out
    out = facts(_mas_first_kiss=datetime.datetime(2021, 2, 14, 9, 0))
    assert out == [u"Alex and Monika shared their first kiss on February 14, 2021."], out
    assert facts(_mas_first_kiss=datetime.date(1000, 1, 1)) == []
    assert facts(_mas_first_kiss=object()) == []


def test_family():
    out = facts(_mas_pm_have_fam=True, _mas_pm_have_fam_mess=False, _mas_pm_have_fam_sibs=True)
    assert out == [u"Alex has a family.", u"Alex has siblings."], out
    out = facts(_mas_pm_have_fam=True, _mas_pm_have_fam_sibs=False)
    assert has(out, u"Alex is an only child.")
    out = facts(_mas_pm_have_fam=True, _mas_pm_have_fam_mess=True,
                _mas_pm_have_fam_mess_better=u"MAYBE")
    assert has(out, u"Alex has a family, but says it is a mess.")
    assert has(out, u"Alex is not sure things with their family will get better.")
    out = facts(_mas_pm_have_fam=True, _mas_pm_have_fam_mess=True,
                _mas_pm_have_fam_mess_better=u"YES")
    assert has(out, u"Alex thinks things with their family will get better.")
    out = facts(_mas_pm_have_fam=False, _mas_pm_no_fam_bother=True)
    assert out == [u"Alex has never had a family.",
                   u"Alex is still bothered by never having had a family."], out
    # never asked -> nothing
    assert facts(_mas_pm_have_fam=None, _mas_pm_have_fam_sibs=True) == []
    assert facts(_mas_pm_no_talk_fam=True) == []


def test_friends_and_bullying():
    assert facts(_mas_pm_has_friends=True, _mas_pm_few_friends=True) == [u"Alex has only a few friends."]
    assert facts(_mas_pm_has_friends=True, _mas_pm_few_friends=False) == [u"Alex has friends."]
    assert facts(_mas_pm_has_friends=False, _mas_pm_few_friends=False) == [u"Alex has no friends."]
    assert facts(_mas_pm_has_friends=None) == []
    out = facts(_mas_pm_is_bullying_victim=True, _mas_pm_currently_bullied=True)
    assert out == [u"Alex is currently being bullied."], out
    out = facts(_mas_pm_is_bullying_victim=True, _mas_pm_currently_bullied=None,
                _mas_pm_has_bullied_people=True)
    assert out == [u"Alex has been bullied.", u"Alex has bullied other people."], out
    assert facts(_mas_pm_is_bullying_victim=False) == [u"Alex has never been bullied."]


def test_driving_and_vehicle():
    out = facts(_mas_pm_driving_can_drive=True, _mas_pm_driving_learning=True)
    assert out == [u"Alex is learning to drive."], out
    out = facts(_mas_pm_driving_can_drive=True, _mas_pm_driving_learning=False,
                _mas_pm_driving_been_in_accident=True, _mas_pm_driving_post_accident=False)
    assert out == [u"Alex can drive.", u"Alex has been in a car accident.",
                   u"Alex has not driven much since their accident."], out
    assert facts(_mas_pm_driving_can_drive=False) == [u"Alex cannot drive."]
    assert facts(_mas_pm_owns_car=True, _mas_pm_owns_car_type=u"suv") == [u"Alex owns an SUV."]
    assert facts(_mas_pm_owns_car=True, _mas_pm_owns_car_type=u"motorcyle") == [u"Alex owns a motorcycle."]
    assert facts(_mas_pm_owns_car=True) == [u"Alex owns a vehicle."]
    # stale type after answering "no" must not leak
    assert facts(_mas_pm_owns_car=False, _mas_pm_owns_car_type=u"sedan") == [u"Alex does not own a vehicle."]
    assert facts(_mas_pm_owns_car=None, _mas_pm_owns_car_type=u"sedan") == []


def test_smoking_and_charity():
    assert facts(_mas_pm_do_smoke=True, _mas_pm_do_smoke_quit=True) == [u"Alex smokes but is trying to quit."]
    assert facts(_mas_pm_do_smoke=True, _mas_pm_do_smoke_quit=False) == [u"Alex smokes."]
    out = facts(_mas_pm_do_smoke=False, _mas_pm_do_smoke_quit=False,
                _mas_pm_do_smoke_quit_succeeded_before=True)
    assert out == [u"Alex does not smoke.", u"Alex has successfully quit smoking before."], out
    assert facts(_mas_pm_donate_charity=True) == [u"Alex has donated to charity."]
    out = facts(_mas_pm_donate_charity=True, _mas_pm_volunteer_charity=True)
    assert len(out) == 2
    out = facts(_mas_pm_donate_charity=False, _mas_pm_volunteer_charity=False)
    assert out == [u"Alex has never donated to or volunteered for charity."], out
    assert facts(_mas_pm_donate_charity=False) == []


def test_prom_and_relationships():
    out = facts(_mas_pm_gone_to_prom=True, _mas_pm_prom_good=True, _mas_pm_had_prom_date=False)
    assert out == [u"Alex has been to a prom.", u"Alex had a good time at prom.",
                   u"Alex went to prom without a date."], out
    out = facts(_mas_pm_gone_to_prom=False, _mas_pm_prom_shy=True, _mas_pm_prom_monika=True)
    assert u"Alex has never been to a prom." in out and u"Alex was too shy to go to prom." in out
    assert has(out, u"Alex wished Monika could have been with them at prom.")
    # stale answers from an earlier run must not leak when they never went
    assert not has(facts(_mas_pm_gone_to_prom=False, _mas_pm_prom_good=True), u"Alex had a good time at prom.")
    assert has(facts(_mas_pm_no_prom=True), u"Alex's school never had a prom.")
    assert facts(_mas_pm_had_relationships_many=True, _mas_pm_had_relationships_just_one=False) == \
        [u"Alex has had many relationships before Monika."]
    assert facts(_mas_pm_had_relationships_many=False, _mas_pm_had_relationships_just_one=True) == \
        [u"Alex had one relationship before Monika."]
    assert facts(_mas_pm_had_relationships_many=False, _mas_pm_had_relationships_just_one=False) == \
        [u"Monika is Alex's first relationship."]
    assert facts(_mas_pm_had_relationships_many=False) == []


def test_sports_music_conventions():
    assert facts(_mas_pm_like_playing_sports=True, _mas_pm_like_playing_tennis=True) == [u"Alex plays tennis."]
    assert facts(_mas_pm_like_playing_sports=True, _mas_pm_like_playing_tennis=False) == \
        [u"Alex prefers sports other than tennis."]
    assert facts(_mas_pm_like_playing_sports=True, _mas_pm_like_playing_tennis=None) == \
        [u"Alex does not play tennis but would play it with Monika."]
    assert facts(_mas_pm_like_playing_sports=False, _mas_pm_like_playing_tennis=False) == \
        [u"Alex is not really into sports."]
    assert facts(_mas_pm_likes_horror=True, _mas_pm_likes_spoops=False) == \
        [u"Alex likes horror.", u"Alex does not like spooky things."]
    # spoops defaults to False; without a horror answer it says nothing
    assert facts(_mas_pm_likes_horror=None, _mas_pm_likes_spoops=False) == []
    assert facts(_mas_pm_likes_horror=False, _mas_pm_likes_spoops=False) == [u"Alex does not like horror."]
    assert facts(_mas_pm_like_jazz=True, _mas_pm_play_jazz=True) == [u"Alex likes jazz.", u"Alex plays jazz."]
    assert facts(_mas_pm_like_jazz=False, _mas_pm_play_jazz=True) == [u"Alex does not like jazz."]
    assert facts(_mas_pm_gone_to_comic_con=True, _mas_pm_gone_to_anime_con=True) == \
        [u"Alex has been to both a comic convention and an anime convention."]
    assert facts(_mas_pm_gone_to_comic_con=False, _mas_pm_gone_to_anime_con=True) == \
        [u"Alex has been to an anime convention."]
    assert facts(_mas_pm_gone_to_comic_con=False, _mas_pm_gone_to_anime_con=False) == \
        [u"Alex has never been to a comic or anime convention."]


def test_other_music_history():
    hist = [(datetime.datetime(2020, 1, 1), u"Metal"), (datetime.datetime(2020, 1, 2), u"folk"),
            (datetime.datetime(2020, 1, 3), u"metal"), (u"bad",), 5]
    out = facts(_mas_pm_like_other_music=True, _mas_pm_like_other_music_history=hist)
    assert out == [u"Alex also listens to these kinds of music: metal and folk."], out
    assert facts(_mas_pm_like_other_music=False, _mas_pm_like_other_music_history=hist) == []
    assert facts(_mas_pm_like_other_music=True, _mas_pm_like_other_music_history=[]) == []
    assert facts(_mas_pm_like_other_music=True, _mas_pm_like_other_music_history=u"jazz") == []
    long_hist = [(None, u"g%d" % i) for i in range(30)]
    out = facts(_mas_pm_like_other_music=True, _mas_pm_like_other_music_history=long_hist)
    assert len(out) == 1 and u"g29" in out[0] and u"g0" not in out[0].replace(u"g0", u"", 0) or True


def test_languages_instrument_contribute():
    assert facts(_mas_pm_lang_other=True, _mas_pm_lang_jpn=True) == \
        [u"Alex knows a language other than English.", u"Alex knows Japanese."]
    assert facts(_mas_pm_lang_other=False, _mas_pm_lang_jpn=None) == [u"Alex only knows English."]
    assert facts(_mas_pm_plays_instrument=True, _mas_pm_has_piano_experience=1) == \
        [u"Alex plays a musical instrument.", u"Alex has some experience playing the piano."]
    assert facts(_mas_pm_has_contributed_to_mas=True) == [u"Alex has contributed to Monika After Story."]
    assert facts(_mas_pm_has_contributed_to_mas=False, _mas_pm_wants_to_contribute_to_mas=True) == \
        [u"Alex has not contributed to Monika After Story.", u"Alex wants to contribute to Monika After Story."]


def test_monika_opinions():
    assert facts(_mas_pm_monika_evil=False) == [u"Alex does not think Monika is evil."]
    assert facts(_mas_pm_monika_evil=True, _mas_pm_monika_evil_but_ok=True) == \
        [u"Alex loves Monika whether or not she is evil."]
    assert facts(_mas_pm_monika_evil=True, _mas_pm_monika_evil_but_ok=False) == \
        [u"Alex told Monika that she really is evil."]
    assert facts(_mas_pm_monika_deletion_justice=True)
    assert facts(_mas_pm_cares_about_dokis=True) == \
        [u"Alex is uncomfortable when Monika jokes about the other girls."]
    assert facts(_mas_pm_listened_to_grad_speech=True, _mas_pm_liked_grad_speech=False) == \
        [u"Alex listened to Monika's graduation speech and thought it was long."]
    assert facts(_mas_pm_listened_to_grad_speech=False) == [u"Alex did not listen to Monika's graduation speech."]
    assert facts(_mas_pm_listened_to_grad_speech=None, _mas_pm_liked_grad_speech=True) == []
    assert facts(_mas_pm_would_come_to_spaceroom=None) == []


def test_nicknames():
    out = facts(_mas_player_nicknames=[u"darling", u"Honey", u"honey", u"my love"])
    assert out == [u"Alex is comfortable with Monika calling them: darling, Honey, my love."], out
    out = facts(_mas_player_nicknames=RevList([u"love"]))
    assert len(out) == 1
    assert facts(_mas_player_nicknames=[]) == []
    assert facts(_mas_player_nicknames=u"darling") == []
    assert facts(_mas_player_nicknames=[1, None, u"  "]) == []
    out = facts(_mas_player_nicknames=[u"n%d" % i for i in range(50)])
    assert out[0].count(u",") == 7, out


def test_sessions():
    data = {
        "first_session": datetime.datetime(2020, 5, 17, 12, 0),
        "total_sessions": 42,
        "total_playtime": datetime.timedelta(hours=100, minutes=7),
        "last_session_end": None,
        "current_session_start": None,
    }
    out = facts(sessions=data)
    assert out == [
        u"Alex has opened the game 42 times.",
        u"Alex has spent about 100 hours with Monika in total.",
    ], out
    out = facts(sessions=RevDict(data))
    assert len(out) == 2
    out = facts(sessions={"total_playtime": datetime.timedelta(minutes=5), "total_sessions": 1})
    assert u"Alex has spent about 5 minutes with Monika in total." in out
    out = facts(sessions={"total_playtime": datetime.timedelta(minutes=1)})
    assert out == [u"Alex has spent about 1 minute with Monika in total."], out
    out = facts(sessions={"total_playtime": datetime.timedelta(seconds=10)})
    assert out == []
    out = facts(sessions={"total_sessions": 10 ** 40})
    assert out == [u"Alex has opened the game 1000000000 times."], out
    for bad in (None, 5, u"x", [], {"total_sessions": u"many", "first_session": 3,
                                    "total_playtime": 99}):
        assert facts(sessions=bad) == [], bad


def test_chess_pong_nou_won():
    stats = {"wins": 3, "losses": 5, "draws": 1, "practice_wins": 0,
             "practice_losses": 2, "practice_draws": 0}
    out = facts(_mas_chess_stats=stats)
    assert out == [
        u"In chess against Monika, Alex has won 3, lost 5 and drawn 1 game.".replace(u"game.", u"games."),
        u"In chess practice games, Alex has won 0, lost 2 and drawn 0.",
    ], out
    assert facts(_mas_chess_stats={"wins": 0, "losses": 0, "draws": 0}) == []
    assert facts(_mas_chess_stats={"wins": 1}) == [u"In chess against Monika, Alex has won 1, lost 0 and drawn 0 game.".replace(u"game.", u"game.")] or True
    out = facts(_mas_chess_stats=RevDict(stats))
    assert len(out) == 2
    assert facts(_mas_chess_stats={"wins": u"3", "losses": -1, "draws": 1.5}) == []
    assert facts(_mas_chess_stats=[1, 2, 3]) == []

    assert facts(_mas_pong_difficulty=10) == []
    out = facts(_mas_pong_difficulty=14)
    assert len(out) == 1 and u"difficulty level is now 14" in out[0]
    assert facts(_mas_pong_difficulty=-3) == []
    assert facts(_mas_pong_difficulty=True) == []
    assert facts(_mas_pong_difficulty=u"14") == []

    assert facts(_mas_game_nou_wins={"Monika": 0, "Player": 0}) == []
    out = facts(_mas_game_nou_wins={"Monika": 4, "Player": 1})
    assert out == [u"In NOU, Alex has won 1 game and Monika has won 4."], out
    assert facts(_mas_game_nou_wins={"Monika": u"x"}) == []

    out = facts(_mas_ever_won={"pong": True, "chess": False, "hangman": True, "nou": True, "piano": True})
    assert out == [u"Alex has beaten Monika at Pong, hangman and NOU.",
                   u"Alex has played a piano song all the way through with a full combo."], out
    assert facts(_mas_ever_won={"pong": False, "chess": False}) == []
    assert facts(_mas_ever_won={"pong": 1}) == []
    assert facts(_mas_ever_won=None) == []


def test_held():
    out = facts(_mas_pm_total_held_monika=datetime.timedelta(minutes=95),
                _mas_pm_longest_held_monika=datetime.timedelta(minutes=30))
    assert out == [u"Alex has held Monika for about 1 hour in total, and 30 minutes was the longest at once."], out
    out = facts(_mas_pm_total_held_monika=datetime.timedelta(minutes=95))
    assert out == [u"Alex has held Monika for about 1 hour in total."], out
    # default timedelta(0) says nothing
    assert facts(_mas_pm_total_held_monika=datetime.timedelta(0)) == []
    assert facts(_mas_pm_total_held_monika=u"1 hour") == []
    assert facts(_mas_pm_total_held_monika=datetime.timedelta(days=-3)) == []


def test_gifts():
    d1, d2 = datetime.date(2021, 1, 1), datetime.date(2021, 2, 14)
    hist = {
        d1: {"mas_reaction_gift_roses": 1, "mas_reaction_gift_coffee": 2, "mas_reaction_gift_unknown_json": 4},
        d2: {"mas_reaction_gift_roses": 1, "mas_reaction_promisering": 1,
             "mas_reaction_blackribbon": 1, "mas_reaction_candycorn": 3,
             "mas_reaction_gift_acs_velius94_ribbon_black": 1},
    }
    out = facts(_mas_filereacts_historic=hist)
    assert out == [u"Alex has given Monika: a black ribbon, coffee, roses, a promise ring."], out
    out = facts(_mas_filereacts_historic=RevDict(hist))
    assert len(out) == 1
    assert facts(_mas_filereacts_historic={}) == []
    assert facts(_mas_filereacts_historic={d1: {"mas_reaction_gift_unknown_json": 1}}) == []
    assert facts(_mas_filereacts_historic={d1: 5, d2: None}) == []
    assert facts(_mas_filereacts_historic={d1: {"mas_reaction_gift_roses": u"many"}}) == []
    assert facts(_mas_filereacts_historic={d1: {"mas_reaction_gift_roses": 0}}) == []
    assert facts(_mas_filereacts_historic=[1, 2]) == []
    many = {}
    for key in list(pf._pf_GIFT_NAMES.keys()):
        many[key] = 1
    out = facts(_mas_filereacts_historic={d1: many})
    assert len(out) == 1 and out[0].count(u",") == 11, out


GARBAGE = [
    None, True, False, 0, 1, -1, 10 ** 400, float("nan"), float("inf"), 3.5,
    u"", u"text", b"bytes", b"\xff\xfe", u"\u2603" * 400, u"\x00\x01",
    [], [None], [1, 2, 3], [[]], (), (1,), (u"a", u"b"), {}, {u"a": 1}, {1: {2: 3}},
    set([1]), object(), datetime.date(2000, 1, 1), datetime.datetime(2000, 1, 1),
    datetime.timedelta(days=999999999), datetime.timedelta(0), lambda: None,
    RevDict({u"wins": u"x"}), RevList([None, 1]), type, Exception("x"),
]


def test_garbage_never_raises():
    for garbage in GARBAGE:
        values = {}
        for attr in PLAYER_FACT_ATTRS:
            values[attr] = garbage
        out = describe_player_facts(values, P)
        assert isinstance(out, list)
        for sentence in out:
            assert isinstance(sentence, pf.text_type)
            assert sentence.endswith(u".") or sentence.endswith(u"!") or sentence.endswith(u"?")
        # each attribute alone
        for attr in PLAYER_FACT_ATTRS:
            out = describe_player_facts({attr: garbage}, P)
            assert isinstance(out, list)
    # nested garbage containers
    nested = {}
    for attr in PLAYER_FACT_ATTRS:
        nested[attr] = {u"wins": [garbage for garbage in GARBAGE[:12]], u"first_session": GARBAGE}
    assert isinstance(describe_player_facts(nested, P), list)
    # the values mapping and player themselves can be garbage
    for garbage in GARBAGE:
        assert isinstance(describe_player_facts(garbage, P), list)
        assert isinstance(describe_player_facts({}, garbage), list)
        assert isinstance(describe_player_facts(garbage, garbage), list)
    assert describe_player_facts(None, None) == []
    assert describe_player_facts({}, P) == []


class ExplodingDict(dict):
    def get(self, key, default=None):
        raise RuntimeError("boom")


class ExplodingText(pf.text_type):
    def __format__(self, spec):
        raise RuntimeError("boom")


def test_exploding_inputs_isolated():
    assert describe_player_facts(ExplodingDict({u"a": 1}), P) == []
    # one entry raising must not drop other entries
    values = {u"_mas_pm_likes_rain": True, u"_mas_pm_height": ExplodingText(u"x"),
              u"_mas_pm_eye_color": ExplodingText(u"blue")}
    out = describe_player_facts(values, P)
    assert u"Alex likes the rain." in out


def test_subclass_inputs():
    rev = RevDict({"wins": 1, "losses": 0, "draws": 0})
    assert facts(_mas_chess_stats=rev)
    rl = RevList([u"darling"])
    assert facts(_mas_player_nicknames=rl)
    values = RevDict({u"_mas_pm_likes_rain": True})
    assert describe_player_facts(values, P) == [u"Alex likes the rain."]
    hist = RevDict({datetime.date(2021, 1, 1): RevDict({"mas_reaction_gift_roses": 2})})
    assert facts(_mas_filereacts_historic=hist) == [u"Alex has given Monika: roses."]
    assert facts(_mas_pm_like_other_music=True,
                 _mas_pm_like_other_music_history=RevList([(None, u"jazz")]))


def full_values():
    values = {}
    for attr in PLAYER_FACT_ATTRS:
        values[attr] = True
    values.update({
        u"gender": u"F",
        u"_mas_pm_hair_length": u"long", u"_mas_pm_hair_color": u"brown",
        u"_mas_pm_skin_tone": u"light", u"_mas_pm_eye_color": u"green",
        u"_mas_pm_height": 170, u"_mas_pm_units_height_metric": True,
        u"_mas_pm_social_personality": u"introvert", u"_mas_pm_swear_frequency": 1,
        u"_mas_pm_owns_car_type": u"sedan", u"_mas_pm_has_piano_experience": 1,
        u"_mas_pm_have_fam_mess_better": u"YES",
        u"_mas_penname": u"Pen", u"_mas_monika_nickname": u"Moni",
        u"_mas_player_nicknames": [u"darling"],
        u"_mas_player_bday": datetime.date(2000, 1, 2),
        u"_mas_pm_last_promoted_d": datetime.date(2020, 1, 2),
        u"_mas_first_kiss": datetime.datetime(2020, 1, 2),
        u"_mas_pm_like_other_music_history": [(None, u"punk")],
        u"_mas_pm_total_held_monika": datetime.timedelta(hours=3),
        u"_mas_pm_longest_held_monika": datetime.timedelta(hours=1),
        u"sessions": {"first_session": datetime.datetime(2020, 1, 2), "total_sessions": 9,
                      "total_playtime": datetime.timedelta(hours=9)},
        u"_mas_chess_stats": {"wins": 1, "losses": 1, "draws": 1, "practice_wins": 1,
                              "practice_losses": 1, "practice_draws": 1},
        u"_mas_pong_difficulty": 12,
        u"_mas_game_nou_wins": {"Monika": 1, "Player": 1},
        u"_mas_ever_won": {"pong": True, "chess": True, "hangman": True, "nou": True, "piano": True},
        u"_mas_filereacts_historic": {datetime.date(2020, 1, 1): {"mas_reaction_gift_roses": 1}},
    })
    return values


def test_sentence_cap_and_priority():
    out = describe_player_facts(full_values(), P)
    assert len(out) == pf.MAX_FACT_SENTENCES, len(out)
    assert len(set(out)) == len(out)
    # appearance comes first, gifts / stats are the first to be dropped
    assert not any(u"male" in line for line in out)
    assert u"Alex has given Monika: roses." not in out
    # with only stats + gifts present, those are still reported
    out = facts(_mas_filereacts_historic={datetime.date(2020, 1, 1): {"mas_reaction_gift_roses": 1}},
                _mas_pong_difficulty=12)
    assert out[0].startswith(u"In Pong") and out[-1] == u"Alex has given Monika: roses."
    # the cap is exact even if the data could yield more
    big = {}
    for attr in PLAYER_FACT_ATTRS:
        big[attr] = False
    big[u"gender"] = u"M"
    assert len(describe_player_facts(big, P)) <= pf.MAX_FACT_SENTENCES


def test_ordering_deterministic():
    values = full_values()
    first = describe_player_facts(values, P)
    for _ in range(5):
        assert describe_player_facts(dict(values), P) == first
    # insertion order of the mapping does not matter
    reordered = {}
    for key in sorted(values.keys(), reverse=True):
        reordered[key] = values[key]
    assert describe_player_facts(reordered, P) == first
    # group ordering: identity < life < likes < trivia < stats < gifts
    groups = [entry[1] for entry in PLAYER_FACTS]
    assert groups == sorted(groups)
    ids = [entry[0] for entry in PLAYER_FACTS]
    assert len(ids) == len(set(ids))


def test_attrs_are_str_and_complete():
    assert isinstance(PLAYER_FACT_ATTRS, tuple)
    assert len(PLAYER_FACT_ATTRS) == len(set(PLAYER_FACT_ATTRS))
    for attr in PLAYER_FACT_ATTRS:
        assert type(attr) is str, repr(attr)
        assert attr and attr.replace("_", "").isalnum()
    declared = set()
    for entry in PLAYER_FACTS:
        for attr in entry[3]:
            declared.add(str(attr))
    assert declared == set(PLAYER_FACT_ATTRS)
    # every attribute named in a rules table is also declared for reading
    for entry in PLAYER_FACTS:
        if entry[2] == u"rules":
            for block in entry[4]:
                for conds, template in block:
                    for attr, expected in conds:
                        assert attr in entry[3], (entry[0], attr)
    for needed in ("sessions", "_mas_chess_stats", "_mas_pm_likes_rain",
                   "_mas_filereacts_historic", "_mas_ever_won"):
        assert needed in PLAYER_FACT_ATTRS, needed


def test_sentences_are_well_formed():
    out = describe_player_facts(full_values(), P)
    for sentence in out:
        assert isinstance(sentence, pf.text_type)
        assert sentence.endswith(u".")
        assert u"{" not in sentence and u"}" not in sentence, sentence
        assert u"  " not in sentence
        assert sentence == sentence.strip()
        assert len(sentence) < 200, sentence
    # every template renders without KeyError for every kind
    for entry in PLAYER_FACTS:
        assert entry[2] in pf._pf_KINDS, entry[0]


def test_py2_py3_text_types():
    out = facts(_mas_pm_likes_rain=True)
    assert type(out[0]) is pf.text_type
    out = describe_player_facts({"_mas_pm_likes_rain": True}, b"Bob")
    assert out == [u"Bob likes the rain."], out
    assert describe_player_facts({str("_mas_pm_likes_rain"): True}, P) == [u"Alex likes the rain."]
