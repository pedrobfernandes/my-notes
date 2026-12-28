import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, GLib, Gio

from ui_components import (
    create_note_window,
    create_note_tags,
    create_note_content,
    create_new_note_buttons,
    create_note_mode_buttons,
    show_confirmation_dialog,
    show_info_dialog
)

from notes import (
    get_tags,
    add_note,
    add_tag_to_note,
    get_note,
    get_note_tags,
    update_note,
    remove_tag_from_note
)

from i18n import t
from database import add_tag
from tag_management import on_add_tag_clicked
from app_state import refresh_app_state
from markdown_view import (
    update_note_content,
    on_copy_code,
    on_decide_policy
)


def open_markdown_help(button):
    url = (
        "https://docs.github.com/en/get-started/"
        "writing-on-github/getting-started-with-writing-and-formatting-on-github/"
        "basic-writing-and-formatting-syntax"
    )
    
    Gio.AppInfo.launch_default_for_uri(url, None)


def on_note_mode_changed(
    button, content_scrolled,
    preview_view, content_buffer,
    is_preview
):
    if button.get_active():
        if is_preview:
            start_iter = content_buffer.get_start_iter()
            end_iter = content_buffer.get_end_iter()
            
            content = content_buffer.get_text(
                start_iter,
                end_iter,
                True
            )
            
            update_note_content(preview_view, content)
            
            content_scrolled.set_visible(False)
            preview_view.set_visible(True)
        else:
            content_scrolled.set_visible(True)
            preview_view.set_visible(False)
            
        
            
        





def on_edit_discard_confirmation(response, close_data):
    edit_note_window, close_state = close_data

    if response == 1:
        close_state["allow_close"] = True
        edit_note_window.close()


def on_edit_window_close_request(
    window, title_entry, content_buffer,
    original_title, original_content,
    close_state, selected_tags, selected_note_tags
):
    if close_state["allow_close"]:
        return False

    current_title = title_entry.get_text().strip()

    start_iter = content_buffer.get_start_iter()
    end_iter = content_buffer.get_end_iter()

    current_content = content_buffer.get_text(
        start_iter, end_iter, True
    )

    current_tag_ids = []

    for tag in selected_tags:
        if tag["check"].get_active():
            current_tag_ids.append(tag["id"])

    tags_changed = set(current_tag_ids) != set(selected_note_tags)


    has_changed = (
        current_title != original_title
        or current_content != original_content
        or tags_changed
    )

    if not has_changed:
        return False

    show_confirmation_dialog(
        window,
        t("CONFIRM_DISCARD_CHANGES"),
        t("CONFIRM_DISCARD_DETAIL"),
        t("BTN_CONTINUE_EDITING"),
        t("BTN_DISCARD_CHANGES"),
        on_edit_discard_confirmation,
        (window, close_state)
    )

    return True


def setup_edit_note_shortcuts(
    window, title_entry, content_buffer,
    note, app_state, close_state, selected_tags
):
    shortcut_controller = Gtk.ShortcutController()

    save_shortcut = Gtk.Shortcut.new(
        Gtk.ShortcutTrigger.parse_string("<Control>s"),
        Gtk.CallbackAction.new(
            lambda widget, args: (
                on_save_edit_clicked(
                    None,
                    title_entry,
                    content_buffer,
                    note,
                    app_state,
                    window,
                    close_state,
                    selected_tags
                ),
                True
            )[1]
        )
    )

    cancel_shortcut = Gtk.Shortcut.new(
        Gtk.ShortcutTrigger.parse_string("Escape"),
        Gtk.CallbackAction.new(
            lambda widget, args: (
                window.close(),
                True
            )[1]
        )
    )

    shortcut_controller.add_shortcut(save_shortcut)
    shortcut_controller.add_shortcut(cancel_shortcut)

    window.add_controller(shortcut_controller)


def on_save_note_clicked(
    button, title_entry,
    content_buffer,
    app_state,
    new_note_window,
    selected_tags,
):
    title = title_entry.get_text().strip()

    if not title:
        show_info_dialog(
            new_note_window,
            t("ERROR_REQUIRED_TITLE"),
            t("ERROR_TITLE_MESSAGE")
        )

        return

    start_iter = content_buffer.get_start_iter()
    end_iter = content_buffer.get_end_iter()

    content = content_buffer.get_text(start_iter, end_iter, True)

    note = add_note(title, content)

    if note is not None:
        for tag in selected_tags:
            if tag["check"].get_active():
                tag_id = tag["id"]
                
                if tag_id is None:
                    tag_id = add_tag(tag["name"])
                    
                add_tag_to_note(note["id"], tag_id)

        refresh_app_state(app_state, note["id"])
        app_state["populate_tag_filters"](
            app_state["tags_filter_box"],
            app_state
        )
        new_note_window.close()


def setup_new_note_shortcuts(
    window, title_entry, content_buffer,
    app_state, selected_tags
):
    shortcut_controller = Gtk.ShortcutController()

    save_shortcut = Gtk.Shortcut.new(
        Gtk.ShortcutTrigger.parse_string("<Control>s"),
        Gtk.CallbackAction.new(
            lambda widget, args: (
                on_save_note_clicked(
                    None, title_entry,
                    content_buffer, app_state,
                    window,
                    selected_tags
                ),
                True
            )[1]
        )
    )

    cancel_shortcut = Gtk.Shortcut.new(
        Gtk.ShortcutTrigger.parse_string("Escape"),
        Gtk.CallbackAction.new(
            lambda widget, args: (
                window.close(),
                True
            )[1]
        )
    )

    shortcut_controller.add_shortcut(save_shortcut)
    shortcut_controller.add_shortcut(cancel_shortcut)

    window.add_controller(shortcut_controller)


def on_save_edit_clicked(
    button, title_entry, content_buffer,
    note, app_state, edit_note_window,
    close_state, selected_tags
):
    note_title_label = app_state["note_title_label"]
    tags_label = app_state["tags_label"]
    content_label = app_state["content_view"]
    search_entry = app_state["notes_controls"][0]
    
    title = title_entry.get_text().strip()

    if not title:
        show_info_dialog(
        edit_note_window,
        t("ERROR_REQUIRED_TITLE"),
        t("ERROR_TITLE_MESSAGE")
    )

        return

    start_iter = content_buffer.get_start_iter()
    end_iter = content_buffer.get_end_iter()

    content = content_buffer.get_text(start_iter, end_iter, True)

    update_note(note, title, content)

    current_tags = get_note_tags(note["id"])

    current_tag_ids = [
        tag["id"] for tag in current_tags
    ]

    for tag in selected_tags:
        tag_id = tag["id"]

        if tag["check"].get_active():
            if tag_id is None:
                tag_id = add_tag(tag["name"])
                
            if tag_id not in current_tag_ids:
                add_tag_to_note(note["id"], tag_id)

        else:
            if tag_id in current_tag_ids:
                remove_tag_from_note(note["id"], tag_id)

    search_entry.set_text("")
    refresh_app_state(app_state, note["id"])
    
    app_state["populate_tag_filters"](
        app_state["tags_filter_box"],
        app_state
    )
    
    close_state["allow_close"] = True
    edit_note_window.close()


def on_edit_note_clicked(
    button, app_state, parent_window
):
    notes_list = app_state["notes_list"]
    visible_notes = app_state["visible_notes"]
    tags_controls = app_state["tags_controls"]
    
    row = notes_list.get_selected_row()

    if row is not None:
        index = row.get_index()
        note_id = visible_notes[index]["id"]
        note = get_note(note_id)

        if note is not None:
            note_window = create_note_window(t("WINDOW_EDIT_NOTE"), parent_window)

            edit_note_window = note_window["window"]
            edit_note_box = note_window["box"]

            title_entry = Gtk.Entry(
                text=note["title"],
                css_classes=["note-title-entry"]
            )

            selected_note_tags = [
                tag["id"] for tag in get_note_tags(note_id)
            ]

            tags = create_note_tags(
                on_add_tag_clicked,
                get_tags,
                selected_note_tags,
                tags_controls=tags_controls,
                notes=visible_notes
            )

            tags_box = tags["tags_box"]
            new_tag_box = tags["new_tag_box"]
            selected_tags = tags["selected_tags"]


            content = create_note_content(
                on_copy_code,
                on_decide_policy
            )

            content_scrolled = content["content_scrolled"]
            content_buffer = content["content_buffer"]

            preview_view = content["preview_view"]
            mode_buttons = create_note_mode_buttons()
            mode_box = mode_buttons["mode_box"]

            edit_button = mode_buttons["edit_button"]
            preview_button = mode_buttons["preview_button"]
            help_button = mode_buttons["help_button"]

            edit_button.connect(
                "toggled",
                on_note_mode_changed,
                content_scrolled,
                preview_view,
                content_buffer,
                False
            )

            preview_button.connect(
                "toggled",
                on_note_mode_changed,
                content_scrolled,
                preview_view,
                content_buffer,
                True
            )
            
            help_button.connect(
                "clicked",
                open_markdown_help
            )

            content_buffer.set_text(note["content"])

            original_title = note["title"]
            original_content = note["content"]

            close_state = {"allow_close": False}

            edit_note_box.append(title_entry)
            edit_note_box.append(tags_box)
            edit_note_box.append(new_tag_box)
            edit_note_box.append(mode_box)
            edit_note_box.append(content_scrolled)
            edit_note_box.append(preview_view)


            buttons = create_new_note_buttons(
                edit_note_window,
                t("BTN_SAVE_CHANGES")
            )

            buttons_box = buttons["buttons_box"]
            save_button = buttons["save_button"]

            edit_note_window.connect(
                "close-request",
                on_edit_window_close_request,
                title_entry,
                content_buffer,
                original_title,
                original_content,
                close_state,
                selected_tags,
                selected_note_tags
            )

            save_button.connect(
                "clicked", on_save_edit_clicked,
                title_entry, content_buffer,
                note, app_state, edit_note_window,
                close_state, selected_tags
            )

            setup_edit_note_shortcuts(
                edit_note_window,
                title_entry,
                content_buffer,
                note,
                app_state,
                close_state,
                selected_tags
            )

            edit_note_box.append(buttons_box)
            edit_note_window.present()


def on_new_note_clicked(
    button, app_state, parent_window
):
    notes = app_state["notes"]
    notes_list = app_state["notes_list"]
    visible_notes = app_state["visible_notes"]
    notes_controls = app_state["notes_controls"]
    tags_controls = app_state["tags_controls"]
    
    note_window = create_note_window(t("WINDOW_NEW_NOTE"), parent_window)

    new_note_window = note_window["window"]
    new_note_box = note_window["box"]

    title_entry = Gtk.Entry(
        placeholder_text=t("NOTE_TITLE_PLACEHOLDER"),
        css_classes=["note-title-entry"]
    )

    tags = create_note_tags(
        on_add_tag_clicked, get_tags,
        tags_controls=tags_controls,
        notes=notes
    )

    tags_box = tags["tags_box"]
    new_tag_box = tags["new_tag_box"]
    selected_tags = tags["selected_tags"]

    content = create_note_content(
        on_copy_code,
        on_decide_policy
    )

    content_scrolled = content["content_scrolled"]
    content_buffer = content["content_buffer"]

    preview_view = content["preview_view"]
    mode_buttons = create_note_mode_buttons()
    mode_box = mode_buttons["mode_box"]

    edit_button = mode_buttons["edit_button"]
    preview_button = mode_buttons["preview_button"]
    help_button = mode_buttons["help_button"]

    edit_button.connect(
        "toggled",
        on_note_mode_changed,
        content_scrolled,
        preview_view,
        content_buffer,
        False
    )

    preview_button.connect(
        "toggled",
        on_note_mode_changed,
        content_scrolled,
        preview_view,
        content_buffer,
        True
    )
    
    help_button.connect(
        "clicked",
        open_markdown_help
    )

    buttons = create_new_note_buttons(new_note_window)

    buttons_box = buttons["buttons_box"]
    save_button = buttons["save_button"]

    save_button.connect(
        "clicked", on_save_note_clicked,
        title_entry, content_buffer,
        app_state, new_note_window, selected_tags,
    )

    setup_new_note_shortcuts(
        new_note_window,
        title_entry,
        content_buffer,
        app_state,
        selected_tags
    )


    new_note_box.append(title_entry)
    new_note_box.append(tags_box)
    new_note_box.append(new_tag_box)
    new_note_box.append(mode_box)
    new_note_box.append(content_scrolled)
    new_note_box.append(preview_view)
    new_note_box.append(buttons_box)

    new_note_window.present()
