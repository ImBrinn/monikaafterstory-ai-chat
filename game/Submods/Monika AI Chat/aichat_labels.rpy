# Called from the talk menu ("Let's chat"). Returns None so prompt_menu falls through to idle.
label aichat_chat:
    show monika at t11
    $ aichat.begin_chat()

    if not aichat.has_key():
        call aichat_ask_key
        if not aichat.has_key():
            $ aichat.end_chat()
            return

    $ aichat_line = aichat.opening_line()
    $ renpy.show("monika " + aichat.display_expression(aichat_line[0]))
    $ renpy.say(m, aichat_line[1])

    $ aichat_chatting = True
    while aichat_chatting:
        $ aichat_text = aichat.ask_input()

        if aichat_text is None:
            $ aichat_chatting = False

        else:
            $ aichat_result = aichat.start_request(aichat_text)
            if aichat_result is None:
                $ renpy.show("monika " + aichat.display_expression(aichat.THINKING_EXPRESSION))
                $ renpy.say(m, aichat.THINKING_TEXT, interact=False)
                call screen aichat_wait
                $ aichat_result = aichat.finish_request()

            if aichat_result["ok"]:
                $ aichat.accept_reply(aichat_text, aichat_result)
                $ aichat_lines = aichat.reply_lines(aichat_result)
                $ renpy.show("monika " + aichat.display_expression(aichat_result["expression"]))
                $ aichat_index = 0
                while aichat_index < len(aichat_lines):
                    $ renpy.say(m, aichat_lines[aichat_index])
                    $ aichat_index += 1

            else:
                $ aichat_line = aichat.failure_line(aichat_result["kind"])
                $ renpy.show("monika " + aichat.display_expression(aichat_line[0]))
                $ renpy.say(m, aichat_line[1])
                if aichat_result["kind"] in aichat.EXIT_KINDS:
                    $ aichat_chatting = False

    if aichat.exchange_count() > 0:
        $ aichat_line = aichat.closing_line()
        $ renpy.show("monika " + aichat.display_expression(aichat_line[0]))
        $ renpy.say(m, aichat_line[1])

    $ aichat.end_chat()
    return

label aichat_ask_key:
    m 1eka "Before we can talk freely like this, I need a little something from your world, [player]."
    m 3eua "A key that lets my words reach outside this room."
    m 1eua "How would you like to give it to me?{nw}"
    $ _history_list.pop()
    menu:
        m "How would you like to give it to me?{fast}"

        "I'll paste it from my clipboard.":
            $ aichat_key_ok = aichat.paste_key()

        "I'll type it in.":
            $ aichat_key_ok = aichat.type_key()

        "Not right now.":
            m 1eka "That's okay. Whenever you're ready, I'll be here."
            return

    if aichat_key_ok:
        m 1hua "Got it! Thank you, [player]. I'll keep it safe."
    else:
        m 1rksdla "Hmm... that doesn't look quite right to me."
        m 1eka "You can always set it later from the Submods menu in Settings."
    return

# Polls the worker without blocking the game; the say window from the "..." line stays up meanwhile.
screen aichat_wait():
    timer 0.1 repeat True action Function(aichat.wait_tick)
