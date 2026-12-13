# Adds "Let's chat" to the talk menu.
# MAS 0.12.20 builds the menu inline in `label prompt_menu` (event-handler.rpy:3229-3370) with no
# hook for extra buttons, so this overrides it with config.label_overrides, which MAS supports for
# submods (zz_submods.rpy:608-620, 643-657). The label below is an exact copy of the 0.12.20 label;
# the only changes are marked "aichat:". Re-copy it if MAS changes prompt_menu.

# Before -980 so other submods' function plugins on "prompt_menu" register against the override.
init -985 python:
    config.label_overrides["prompt_menu"] = "aichat_prompt_menu"

# aichat: label renamed from prompt_menu
label aichat_prompt_menu:

    $ mas_RaiseShield_dlg()

    if store.mas_globals.in_idle_mode:
        # if talk is hit here, then we retrieve label from mailbox and
        # call it.
        # after the event is over, we drop shields return to idle flow
        $ cb_label = mas_idle_mailbox.get_idle_cb()

        # NOTE: we call the label directly instead of pushing to event stack
        #   so that if the user quits during the event, we get the appropriate
        #   greeting instead of the regular reload greeting.
        #
        #   This also prevents the end-of-idle label from being saved and
        #   restored on a relaunch, which would make no sense lol.

        # Only call the label if it exists
        if cb_label is not None and renpy.has_label(cb_label):
            call expression cb_label

        # Otherwise reset rv
        else:
            $ _return = None

        # If we want to resume idle mode, we don't reset
        if _return != "idle":
            $ mas_resetIdleMode()
            # NOTE: Clear this here because closing during idle
            # or idle callback could launch a specific greeting
            $ persistent._mas_greeting_type = None

        # Otherwise we have to send the callback label again
        elif cb_label is not None:
            $ mas_idle_mailbox.send_idle_cb(cb_label)

        #Show idle exp here so we dissolve like other topics
        if not renpy.showing("monika idle"):
            show monika idle at t11 zorder MAS_MONIKA_Z with dissolve_monika

        # NOTE: we only need to enable music hotkey since we are in dlg mode
        #$ mas_DropShield_idle()
        $ store.mas_hotkeys.music_enabled = True

        jump prompt_menu_end

    python:
        #We want to adjust the time of day vars
        mas_setTODVars()

        unlocked_events = Event.filterEvents(
            evhand.event_database,
            unlocked=True,
            aff=mas_curr_affection
        )
        sorted_event_labels = Event.getSortedKeys(unlocked_events,include_none=True)

        # we exclude 'mas_show_unseen' from the unseen list since it's only unlocked when the unseen menu is hidden
        # having it added to the unseen list just messes up the counter in the 'mas_show_unseen' prompt
        unseen_event_labels = [
            ev_label
            for ev_label in sorted_event_labels
            if not seen_event(ev_label) and ev_label != "mas_show_unseen"
        ]

        if len(unseen_event_labels) > 0 and persistent._mas_unsee_unseen:
            mas_showEVL('mas_show_unseen','EVE',unlock=True)
            unseen_num = len(unseen_event_labels)
            mas_setEVLPropValues(
                "mas_show_unseen",
                prompt="I would like to see 'Unseen' ([unseen_num]) again"
            )
        else:
            mas_hideEVL('mas_show_unseen','EVE',lock=True)

        repeatable_events = Event.filterEvents(
            evhand.event_database,
            unlocked=True,
            pool=False,
            aff=mas_curr_affection
        )

    #Top level menu
    # NOTE: should we force this to a particualr exp considering that
    # monika now rotates
    # NOTE: actually we could use boredom setup in here.
    show monika at t21
    #To make the menu line up right we have to build it up manually
    python:
        talk_menu = []
        if len(unseen_event_labels)>0 and not persistent._mas_unsee_unseen:
            # show unseen if we have unseen events and the player hasn't chosen to hide it
            talk_menu.append((_("{b}Unseen{/b}"), "unseen"))
        if mas_hasBookmarks():
            talk_menu.append((_("Bookmarks"),"bookmarks"))
        talk_menu.append((_("Hey, [m_name]..."), "prompt"))
        # aichat: new button
        talk_menu.append((_("Let's chat"), "aichat"))
        if len(repeatable_events)>0:
            talk_menu.append((_("Repeat conversation"), "repeat"))
        if _mas_getAffection() > -50:
            if mas_passedILY(pass_time=datetime.timedelta(0,10)):
                talk_menu.append((_("I love you too!"),"love_too"))
            else:
                talk_menu.append((_("I love you!"), "love"))
        talk_menu.append((_("I feel..."), "moods"))
        talk_menu.append((_("Goodbye"), "goodbye"))
        talk_menu.append((_("Nevermind"),"nevermind"))

        renpy.say(m, store.mas_affection.talk_quip()[1], interact=False)
        madechoice = renpy.display_menu(talk_menu, screen="talk_choice")

    if madechoice == "unseen":
        call show_prompt_list(unseen_event_labels)

    elif madechoice == "bookmarks":
        call mas_bookmarks

    elif madechoice == "prompt":
        call prompts_categories(True)

    elif madechoice == "repeat":
        call prompts_categories(False)

    elif madechoice == "love":
        $ MASEventList.push("monika_love", skipeval=True)
        $ _return = True

    elif madechoice == "love_too":
        $ MASEventList.push("monika_love_too", skipeval=True)
        $ _return = True

    elif madechoice == "moods":
        call mas_mood_start

    elif madechoice == "goodbye":
        call mas_farewell_start

    # aichat: new button handler
    elif madechoice == "aichat":
        call aichat_chat

    else: #nevermind
        $ _return = None

    # check explicitly for False here due to how farewells return
    if _return is False:
        jump prompt_menu

    # aichat: the original falls through into prompt_menu_end
    jump prompt_menu_end
