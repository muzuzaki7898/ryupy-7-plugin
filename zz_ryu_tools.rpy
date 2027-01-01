init -999 python:
    # Paksa fitur developer & rollback aktif
    config.developer = True
    config.console = True
    config.rollback_enabled = True
    config.allow_skipping = True

    if "ryu_tools_overlay" not in config.overlay_screens:
        config.overlay_screens.append("ryu_tools_overlay")

    # Helper keyboard Android (Ren'Py 7 & 8)
    _ryu_kb_open = False

    def ryu_toggle_keyboard():
        global _ryu_kb_open
        try:
            import pygame_sdl2 as pg
        except Exception:
            try:
                import pygame as pg
            except Exception:
                pg = None

        if pg is None:
            renpy.notify("Keyboard API tidak tersedia")
            return

        try:
            if not _ryu_kb_open:
                pg.key.start_text_input()
                _ryu_kb_open = True
                renpy.notify("Keyboard: ON")
            else:
                pg.key.stop_text_input()
                _ryu_kb_open = False
                renpy.notify("Keyboard: OFF")
        except Exception as e:
            renpy.notify("Gagal toggle KB: {0}".format(e))

    def ryu_send_key(key_name):
        # Kirim event keydown+keyup standar Ren'Py / Pygame
        try:
            renpy.queue_event(key_name)
        except Exception:
            pass

    def ryu_reset_layout():
        persistent.ryu_dpad_x = 0.02
        persistent.ryu_dpad_y = 0.94
        persistent.ryu_act_x = 0.98
        persistent.ryu_act_y = 0.94
        persistent.ryu_pad_scale = 1.0
        persistent.ryu_pad_alpha = 0.75
        persistent.ryu_btn_custom1 = "dismiss"
        persistent.ryu_btn_custom2 = "hide_windows"
        renpy.notify("Layout controller di-reset")

    _ryu_custom_choices = [
        ("OK / Enter", "dismiss"),
        ("Hide UI", "hide_windows"),
        ("Quick Save", "quick_save"),
        ("Quick Load", "quick_load"),
        ("Menu / Esc", "game_menu"),
        ("Toggle Skip", "toggle_skip"),
        ("Screenshot", "screenshot"),
        ("Rollback", "rollback"),
    ]

    def ryu_cycle_custom(slot_name):
        cur = getattr(persistent, slot_name, "dismiss")
        keys = [k for (_, k) in _ryu_custom_choices]
        try:
            idx = keys.index(cur)
        except ValueError:
            idx = -1
        nxt = keys[(idx + 1) % len(keys)]
        setattr(persistent, slot_name, nxt)
        label = dict((k, lbl) for (lbl, k) in _ryu_custom_choices).get(nxt, nxt)
        renpy.notify("{0} -> {1}".format(slot_name, label))

    def ryu_custom_label(slot_name):
        cur = getattr(persistent, slot_name, "dismiss")
        return dict((k, lbl) for (lbl, k) in _ryu_custom_choices).get(cur, cur)

    def ryu_set_var(name, value_str):
        try:
            val = eval(value_str, {"__builtins__": {}})
        except Exception:
            val = value_str
        setattr(renpy.store, name, val)
        renpy.notify("{0} = {1}".format(name, val))


# Default persistent settings (aman kalau baru pertama kali jalan)
default persistent.ryu_show_dpad = True
default persistent.ryu_show_actions = True
default persistent.ryu_show_debug = True
default persistent.ryu_dpad_x = 0.02
default persistent.ryu_dpad_y = 0.94
default persistent.ryu_act_x = 0.98
default persistent.ryu_act_y = 0.94
default persistent.ryu_pad_scale = 1.0
default persistent.ryu_pad_alpha = 0.75
default persistent.ryu_btn_custom1 = "dismiss"
default persistent.ryu_btn_custom2 = "hide_windows"

default ryu_menu_open = False
default ryu_var_open = False
default ryu_var_name = ""
default ryu_var_val = ""


screen ryu_tools_overlay():
    zorder 999

    # 1. Tombol Utama (Pojok Kiri Atas) - Selalu Muncul
    hbox:
        xalign 0.01
        yalign 0.015
        spacing 6

        frame:
            background "#0f172acc"
            padding (10, 5)
            textbutton ("✖ RYU" if ryu_menu_open else "⚙ RYU"):
                text_size 18
                text_color "#38bdf8"
                action ToggleVariable("ryu_menu_open")

        frame:
            background "#0f172acc"
            padding (10, 5)
            textbutton "⌨ KB":
                text_size 18
                text_color "#a78bfa"
                action Function(ryu_toggle_keyboard)

    # 2. Panel Toggle & Custom Controller (di dalam plugin)
    if ryu_menu_open:
        frame:
            background "#0f172aee"
            xalign 0.01
            yalign 0.08
            xsize 400
            padding (14, 12)

            vbox:
                spacing 8
                text "RyuPy Plugin Controls" size 20 color "#38bdf8"

                # Toggle komponen
                hbox:
                    spacing 10
                    textbutton ("Debug: ON" if persistent.ryu_show_debug else "Debug: OFF"):
                        text_size 16
                        text_color ("#4ade80" if persistent.ryu_show_debug else "#f87171")
                        action ToggleField(persistent, "ryu_show_debug")
                    textbutton ("D-Pad: ON" if persistent.ryu_show_dpad else "D-Pad: OFF"):
                        text_size 16
                        text_color ("#4ade80" if persistent.ryu_show_dpad else "#f87171")
                        action ToggleField(persistent, "ryu_show_dpad")
                    textbutton ("Aksi: ON" if persistent.ryu_show_actions else "Aksi: OFF"):
                        text_size 16
                        text_color ("#4ade80" if persistent.ryu_show_actions else "#f87171")
                        action ToggleField(persistent, "ryu_show_actions")

                null height 4
                text "Custom Controller" size 17 color "#cbd5e1"

                hbox:
                    spacing 8
                    text "Ukuran:" size 15 yalign 0.5
                    bar value FieldValue(persistent, "ryu_pad_scale", range=0.8, offset=0.6, style="slider") xsize 200
                    text "{0:.1f}x".format(persistent.ryu_pad_scale) size 15

                hbox:
                    spacing 8
                    text "Opasitas:" size 15 yalign 0.5
                    bar value FieldValue(persistent, "ryu_pad_alpha", range=0.75, offset=0.25, style="slider") xsize 190
                    text "{0}%".format(int(persistent.ryu_pad_alpha * 100)) size 15

                hbox:
                    spacing 8
                    text "D-Pad X:" size 14 yalign 0.5
                    bar value FieldValue(persistent, "ryu_dpad_x", range=0.8, offset=0.0, style="slider") xsize 110
                    text "Y:" size 14 yalign 0.5
                    bar value FieldValue(persistent, "ryu_dpad_y", range=0.85, offset=0.1, style="slider") xsize 110

                hbox:
                    spacing 8
                    text "Aksi X:" size 14 yalign 0.5
                    bar value FieldValue(persistent, "ryu_act_x", range=0.8, offset=0.2, style="slider") xsize 115
                    text "Y:" size 14 yalign 0.5
                    bar value FieldValue(persistent, "ryu_act_y", range=0.85, offset=0.1, style="slider") xsize 110

                hbox:
                    spacing 8
                    textbutton "C1: " + ryu_custom_label("ryu_btn_custom1"):
                        text_size 15
                        action Function(ryu_cycle_custom, "ryu_btn_custom1")
                    textbutton "C2: " + ryu_custom_label("ryu_btn_custom2"):
                        text_size 15
                        action Function(ryu_cycle_custom, "ryu_btn_custom2")

                hbox:
                    spacing 12
                    textbutton "Reset Layout" text_size 15 text_color "#facc15" action Function(ryu_reset_layout)
                    textbutton "Var Editor" text_size 15 text_color "#38bdf8" action ToggleVariable("ryu_var_open")

    # 3. Debug Bar (Kanan Atas)
    if persistent.ryu_show_debug:
        frame:
            background "#0f172acc"
            xalign 0.99
            yalign 0.015
            padding (8, 5)
            hbox:
                spacing 8
                textbutton "Console" text_size 16 action Function(renpy.invoke_in_new_context, renpy.show_screen, "_console")
                textbutton "Dev" text_size 16 action ShowMenu("_developer")
                textbutton "Reload" text_size 16 action Function(renpy.reload_script)
                textbutton "Skip" text_size 16 action Skip()
                textbutton "QS" text_size 16 action QuickSave()
                textbutton "QL" text_size 16 action QuickLoad()

    # 4. Panel Edit Variabel Sederhana (Cheat)
    if ryu_var_open:
        frame:
            background "#0f172aee"
            xalign 0.5
            yalign 0.25
            xsize 420
            padding (14, 12)
            vbox:
                spacing 8
                text "Edit Variabel Game (Tekan KB utk ketik)" size 16 color "#38bdf8"
                hbox:
                    spacing 6
                    text "Nama:" size 15 yalign 0.5
                    input value VariableInputValue("ryu_var_name") length 32 size 16
                hbox:
                    spacing 6
                    text "Nilai:" size 15 yalign 0.5
                    input value VariableInputValue("ryu_var_val") length 32 size 16
                hbox:
                    spacing 10
                    textbutton "Set" text_size 16 text_color "#4ade80" action Function(ryu_set_var, ryu_var_name, ryu_var_val)
                    textbutton "Tutup" text_size 16 text_color "#f87171" action ToggleVariable("ryu_var_open")

    # 5. Virtual D-Pad (Bisa di-resize, transparansi & geser X/Y)
    if persistent.ryu_show_dpad:
        frame:
            background "#0f172a88"
            xalign persistent.ryu_dpad_x
            yalign persistent.ryu_dpad_y
            at transform:
                zoom persistent.ryu_pad_scale
                alpha persistent.ryu_pad_alpha
            padding (8, 8)
            grid 3 3:
                spacing 4
                null
                textbutton "▲" text_size 24 action Function(ryu_send_key, "focus_up")
                null
                textbutton "◀" text_size 24 action Function(ryu_send_key, "focus_left")
                textbutton "OK" text_size 18 action Function(ryu_send_key, "dismiss")
                textbutton "▶" text_size 24 action Function(ryu_send_key, "focus_right")
                null
                textbutton "▼" text_size 24 action Function(ryu_send_key, "focus_down")
                null

    # 6. Tombol Aksi & Custom Buttons (Bisa di-resize, transparansi & geser X/Y)
    if persistent.ryu_show_actions:
        frame:
            background "#0f172a88"
            xalign persistent.ryu_act_x
            yalign persistent.ryu_act_y
            at transform:
                zoom persistent.ryu_pad_scale
                alpha persistent.ryu_pad_alpha
            padding (8, 8)
            vbox:
                spacing 6
                hbox:
                    spacing 8
                    textbutton "C1" text_size 17 text_color "#facc15" action Function(ryu_send_key, persistent.ryu_btn_custom1)
                    textbutton "C2" text_size 17 text_color "#38bdf8" action Function(ryu_send_key, persistent.ryu_btn_custom2)
                hbox:
                    spacing 8
                    textbutton "Back" text_size 17 action Rollback()
                    textbutton "Menu" text_size 17 action ShowMenu()
                    textbutton "Hide" text_size 17 action HideInterface()
