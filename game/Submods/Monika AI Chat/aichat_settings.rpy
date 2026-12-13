# Submods settings pane. Rows mirror MAS's own API Keys screen (screens.rpy:3198-3238):
# label, then a TEXT_FIELD_BG frame holding mas_button_simple buttons and mono-font text.
screen aichat_settings_pane():
    $ aichat_submods_screen = renpy.get_screen("submods", "screens")
    $ aichat_tt = (aichat_submods_screen.scope.get("tooltip") if aichat_submods_screen else None) or Tooltip("")
    $ aichat_model_value = FieldInputValue(persistent, "_aichat_model_id", default=False)
    $ aichat_model_note = aichat.model_status_text()

    vbox:
        box_wrap False
        xfill True
        xmaximum 1000
        spacing 10

        hbox:
            spacing 20

            label _("API key"):
                xalign 0
                xmaximum 250
                xsize 250
                text_text_align 0.0

            frame:
                xmaximum 730
                xsize 730
                xfill True
                ysize 43
                ymaximum 43
                yalign 0.0
                background Solid(store.mas_ui.TEXT_FIELD_BG)

                hbox:
                    spacing 10

                    textbutton _("Paste"):
                        style "mas_button_simple"
                        yalign 0.5
                        action Function(aichat.settings_paste_key)
                        hovered aichat_tt.Action(_("Save the API key that's on your clipboard."))

                    if aichat.has_saved_key():
                        textbutton _("Clear"):
                            style "mas_button_simple"
                            yalign 0.5
                            action Function(aichat.settings_clear_key)
                            hovered aichat_tt.Action(_("Remove the saved key. A GEMINI_API_KEY environment variable still takes priority."))

                    text aichat.key_status_text():
                        xalign 0
                        yalign 0.5
                        size 20
                        ymaximum 43
                        layout "nobreak"
                        substitute False
                        color mas_globals.button_text_insensitive_color
                        font mas_ui.MONO_FONT

        hbox:
            spacing 20

            label _("Model"):
                xalign 0
                xmaximum 250
                xsize 250
                text_text_align 0.0

            frame:
                xmaximum 730
                xsize 730
                xfill True
                ysize 43
                ymaximum 43
                yalign 0.0
                background Solid(store.mas_ui.TEXT_FIELD_BG)

                hbox:
                    spacing 10

                    textbutton _("Edit"):
                        style "mas_button_simple"
                        yalign 0.5
                        action aichat_model_value.Toggle()
                        hovered aichat_tt.Action(_("Click, type a Gemini model ID, then click Edit again."))

                    textbutton _("Reset"):
                        style "mas_button_simple"
                        yalign 0.5
                        action Function(aichat.settings_reset_model)
                        hovered aichat_tt.Action(_("Go back to the default model."))

                    input:
                        value aichat_model_value
                        length 80
                        allow aichat.MODEL_ID_CHARS + "/"
                        xalign 0
                        yalign 0.5
                        size 20
                        font mas_ui.MONO_FONT

        if aichat_model_note:
            text aichat_model_note:
                style "main_menu_version"
                substitute False

        hbox:
            spacing 20

            label _("Memories"):
                xalign 0
                xmaximum 250
                xsize 250
                text_text_align 0.0

            frame:
                xmaximum 730
                xsize 730
                xfill True
                ysize 43
                ymaximum 43
                yalign 0.0
                background Solid(store.mas_ui.TEXT_FIELD_BG)

                hbox:
                    spacing 10

                    if aichat.has_memories():
                        textbutton _("Forget"):
                            style "mas_button_simple"
                            yalign 0.5
                            hovered aichat_tt.Action(_("Erase your saved chats and Monika's memory notes."))
                            action Show(
                                "confirm",
                                message=_("Make Monika forget all of your chats?\nThis can't be undone."),
                                yes_action=[Function(aichat.settings_forget), Hide("confirm")],
                                no_action=Hide("confirm"),
                            )

                    text aichat.memory_status_text():
                        xalign 0
                        yalign 0.5
                        size 20
                        ymaximum 43
                        layout "nobreak"
                        substitute False
                        color mas_globals.button_text_insensitive_color
                        font mas_ui.MONO_FONT
