import gi

gi.require_version("Gtk", "4.0")
gi.require_version("WebKit", "6.0")

from gi.repository import Gtk, Gdk, WebKit, Pango

from i18n import t


def on_key_pressed(controller, keyval, keycode, state, dialog):
        if keyval == Gdk.KEY_Escape:
            dialog.close()
            return True

        return False


def show_confirmation_dialog(
    parent, message, detail,
    cancel_text, confirm_text,
    on_response, user_data
):
    dialog = Gtk.Window(
        modal=True,
        transient_for=parent,
        title=t("DIALOG_CONFIRMATION"),
        resizable=False,
        icon_name="my-notes"
    )

    dialog_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=12, margin_start=20, margin_end=20,
        margin_top=20, margin_bottom=20
    )

    message_label = Gtk.Label(
        label=message, xalign=0,
        wrap=True, css_classes=["dialog-message"]
    )

    detail_label = Gtk.Label(
        label=detail, xalign=0,
        wrap=True, css_classes=["dialog-detail"]
    )


    def on_cancel_clicked(button):
        dialog.destroy()
        on_response(0, user_data)


    def on_confirm_clicked(button):
        dialog.destroy()
        on_response(1, user_data)


    def on_close_requested(window):
        on_response(0, user_data)
        return False


    buttons_box = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=8, halign=Gtk.Align.END
    )

    cancel_button = Gtk.Button(label=cancel_text, css_classes=["dialog-button"])
    confirm_button = Gtk.Button(label=confirm_text, css_classes=["dialog-button"])

    cancel_button.connect("clicked", on_cancel_clicked)
    confirm_button.connect("clicked", on_confirm_clicked)

    buttons_box.append(cancel_button)
    buttons_box.append(confirm_button)

    dialog_box.append(message_label)
    dialog_box.append(detail_label)
    dialog_box.append(buttons_box)


    key_controller = Gtk.EventControllerKey()
    key_controller.connect("key-pressed", on_key_pressed, dialog)
    dialog.add_controller(key_controller)

    dialog.set_child(dialog_box)
    dialog.connect("close-request", on_close_requested)
    dialog.present()


def show_info_dialog(parent, message, detail):
    dialog = Gtk.Window(
        modal=True,
        transient_for=parent,
        title=t("DIALOG_INFORMATION"),
        icon_name="my-notes",
        resizable=False
    )

    dialog_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=12, margin_start=20, margin_end=20,
        margin_top=20, margin_bottom=20
    )

    message_label = Gtk.Label(
        label=message,
        xalign=0,
        wrap=True,
        css_classes=["dialog-message"]
    )

    detail_label = Gtk.Label(
        label=detail,
        xalign=0,
        wrap=True,
        css_classes=["dialog-detail"]
    )

    ok_button = Gtk.Button(label=t("BTN_OK"), halign=Gtk.Align.END, css_classes=["dialog-button"])

    ok_button.connect(
        "clicked",
        lambda button: dialog.destroy()
    )

    dialog_box.append(message_label)
    dialog_box.append(detail_label)
    dialog_box.append(ok_button)

    key_controller = Gtk.EventControllerKey()
    key_controller.connect("key-pressed", on_key_pressed, dialog)
    dialog.add_controller(key_controller)

    dialog.set_child(dialog_box)
    dialog.present()


def create_header():
    header_box = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=10, margin_start=10,
        margin_end=10, margin_top=10,
        margin_bottom=10
    )

    new_note_button = Gtk.Button(
        label=t("BTN_NEW"),
        css_classes=["header-button"]
    )
    manage_tags_button = Gtk.Button(
        label=t("BTN_MANAGE_TAGS"),
        css_classes=["header-button"],
        sensitive=False
    )
    edit_note_button = Gtk.Button(
        label=t("BTN_EDIT"),
        css_classes=["header-button"],
        sensitive=False
    )
    delete_note_button = Gtk.Button(
        label=t("BTN_DELETE"),
        css_classes=["header-button"],
        sensitive=False
    )
    backup_button = Gtk.Button(
        label=t("BTN_BACKUP"),
        css_classes=["header-button"],
        sensitive=False
    )
    restore_button = Gtk.Button(
        label=t("BTN_RESTORE"),
        css_classes=["header-button"]
    )
    delete_all_button = Gtk.Button(
        label=t("BTN_DELETE_ALL"),
        css_classes=["danger-button"]
    )

    more_actions_button = Gtk.MenuButton(label=t("BTN_MORE_ACTIONS"))

    actions_popover_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=8
    )

    actions_popover_box.append(manage_tags_button)
    actions_popover_box.append(backup_button)
    actions_popover_box.append(restore_button)
    actions_popover_box.append(delete_all_button)


    for button in (
        manage_tags_button,
        backup_button,
        restore_button,
        delete_all_button
    ):
        button.connect(
            "clicked",
            lambda btn: actions_popover.popdown()
        )

    actions_popover = Gtk.Popover(child=actions_popover_box)
    more_actions_button.set_popover(actions_popover)

    filter_button = Gtk.MenuButton(sensitive=False)
    filter_popover = Gtk.Popover()
    filter_button.set_popover(filter_popover)

    popover_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=8
    )

    filter_popover.set_child(popover_box)

    filter_title_label = Gtk.Label(
        label=t("FILTER_BY_TAGS"),
        xalign=0,
        css_classes=["filter-title"]
    )

    tags_filter_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=6
    )

    popover_box.append(filter_title_label)
    popover_box.append(tags_filter_box)

    filter_box = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=6,
        css_classes=["header-button"]
    )

    filter_icon = Gtk.Image.new_from_icon_name("tag")
    filter_label = Gtk.Label(label=t("BTN_FILTER"))

    filter_box.append(filter_icon)
    filter_box.append(filter_label)

    filter_button.set_child(filter_box)

    search_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=12, margin_top=6, margin_bottom=6
    )

    search_entry = Gtk.SearchEntry(
        placeholder_text=t("SEARCH_PLACEHOLDER"),
        width_chars=30, max_width_chars=100,
        halign=Gtk.Align.CENTER, hexpand=True,
        css_classes=["search-entry"],
        sensitive=False
    )

    search_help_label = Gtk.Label(
        label=t("SEARCH_HELP"),
        css_classes=["search-help"]
    )

    search_box.append(search_entry)
    search_box.append(search_help_label)

    header_box.append(search_box)
    header_box.append(filter_button)
    header_box.append(new_note_button)
    header_box.append(edit_note_button)
    header_box.append(delete_note_button)
    header_box.append(more_actions_button)


    return {
        "header_box": header_box,
        "search_entry": search_entry,
        "manage_tags_button": manage_tags_button,
        "new_note_button": new_note_button,
        "edit_note_button": edit_note_button,
        "delete_note_button": delete_note_button,
        "filter_button": filter_button,
        "tags_filter_box": tags_filter_box,
        "backup_button": backup_button,
        "restore_button": restore_button,
        "delete_all_button": delete_all_button
    }


def create_notes_panel():
    notes_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=10,
        margin_start=12, margin_end=12,
        margin_top=12, margin_bottom=12
    )

    notes_frame = Gtk.Frame(child=notes_box)
    notes_frame.set_size_request(240, -1)

    notes_label = Gtk.Label(
        label=t("NOTES_LIST_TITLE"),
        margin_bottom=12,
        xalign=0,
        css_classes=["section-title"]
    )

    notes_box.append(notes_label)

    notes_list = Gtk.ListBox()
    notes_box.append(notes_list)

    return {
        "notes_frame": notes_frame,
        "notes_list": notes_list
    }


def create_content_panel(on_copy_code, on_decide_policy):
    content_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        margin_start=10, margin_end=10,
        margin_top=10, margin_bottom=10
    )

    content_frame = Gtk.Frame(child=content_box, hexpand=True)

    note_title_label = Gtk.Label(
        label=t("NOTE_TITLE_PLACEHOLDER"),
        xalign=0,
        hexpand=True,
        ellipsize=Pango.EllipsizeMode.END,
        css_classes=["content-title"]
    )

    favorite_button = Gtk.ToggleButton(
        label="☆",
        tooltip_text=t("TOOLTIP_FAVORITE"),
        sensitive=False
    )

    content_manager = WebKit.UserContentManager()
    content_manager.register_script_message_handler("copy_code")
    content_manager.connect(
        "script-message-received::copy_code",
        on_copy_code
    )

    content_view = WebKit.WebView(
        user_content_manager=content_manager,
        hexpand=True, vexpand=True
    )
    
    content_view.connect(
        "context-menu",
        lambda *args: True
    )

    content_view.connect("decide-policy", on_decide_policy)

    note_header_box = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=10, hexpand=True
    )

    export_pdf_button = Gtk.Button(
        label=t("BTN_EXPORT_PDF"),
        css_classes=["header-button"],
        sensitive=False
    )
    
    theme_button = Gtk.ToggleButton(
        label="☀",
        tooltip_text=t("TOOLTIP_DARK_THEME"),
        css_classes=["header-button"]
    )
    
    note_actions_box = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=10
    )
    
    note_actions_box.append(favorite_button)
    note_actions_box.append(export_pdf_button)
    note_actions_box.append(theme_button)
    
    note_header_box.append(note_title_label)
    note_header_box.append(note_actions_box)
    
    tags_label = Gtk.Label(
        xalign=0,
        halign=Gtk.Align.START,
        visible=False,
        css_classes=["content-tags"]
    )

    content_box.append(note_header_box)
    content_box.append(tags_label)
    content_box.append(content_view)

    return {
        "content_frame": content_frame,
        "note_title_label": note_title_label,
        "tags_label": tags_label,
        "content_view": content_view,
        "export_pdf_button": export_pdf_button,
        "favorite_button": favorite_button,
        "theme_button": theme_button
    }


def create_note_window(title, parent_window):
    window = Gtk.Window(
        title=title,
        transient_for=parent_window,
        icon_name="my-notes",
        modal=True
    )
    window.set_default_size(700, 400)
    
    box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=10, margin_start=12, margin_end=12,
        margin_top=12, margin_bottom=12
    )

    window.set_child(box)

    return {
        "window": window,
        "box": box
    }


def create_note_content(on_copy_code, on_decide_policy):
    content_textview = Gtk.TextView(
        wrap_mode=Gtk.WrapMode.WORD_CHAR,
        css_classes=["note-editor"],
        bottom_margin=100
    )
    content_scrolled = Gtk.ScrolledWindow(child=content_textview, vexpand=True)
    content_buffer = content_textview.get_buffer()

    content_manager = WebKit.UserContentManager()
    content_manager.register_script_message_handler("copy_code")

    content_manager.connect(
        "script-message-received::copy_code",
        on_copy_code
    )

    preview_view = WebKit.WebView(
        user_content_manager=content_manager,
        vexpand=True, visible=False
    )

    preview_view.connect(
        "decide-policy",
        on_decide_policy
    )

    return {
        "content_scrolled": content_scrolled,
        "content_buffer": content_buffer,
        "preview_view": preview_view
    }


def create_new_note_buttons(window, save_label=None):
    buttons_box = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=8, halign=Gtk.Align.END
    )
    
    if save_label is None:
        save_label = t("BTN_SAVE")
        

    save_button = Gtk.Button(label=save_label)

    cancel_button = Gtk.Button(label=t("BTN_CANCEL"))
    cancel_button.connect(
        "clicked",
        lambda button: window.close()
    )

    buttons_box.append(save_button)
    buttons_box.append(cancel_button)

    return {
        "buttons_box": buttons_box,
        "save_button": save_button

    }


def create_note_tags(
    on_add_tag_clicked, get_tags,
    selected_tag_ids=None,
    tags_controls=None, notes=None
):
    tags_box = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=8, halign=Gtk.Align.START
    )

    new_tag_entry = Gtk.Entry(
        placeholder_text=t("NEW_TAG_PLACEHOLDER"),
        css_classes=["tag-entry"]
    )
    
    add_tag_button = Gtk.Button(
        label=t("BTN_ADD_TAG"),
        css_classes=["tag-button"]
    )

    new_tag_box = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=8
    )

    new_tag_box.append(new_tag_entry)
    new_tag_box.append(add_tag_button)

    selected_tags = []

    for tag in get_tags():
        tag_check = Gtk.CheckButton(label=tag["name"], css_classes=["note-tag"])

        if selected_tag_ids is not None and tag["id"] in selected_tag_ids:
            tag_check.set_active(True)

        tags_box.append(tag_check)

        selected_tags.append({
            "id": tag["id"],
            "name": tag["name"],
            "check": tag_check
        })

    add_tag_button.connect(
        "clicked", on_add_tag_clicked,
        new_tag_entry, tags_box,
        selected_tags,
        tags_controls, notes
    )

    return {
        "tags_box": tags_box,
        "new_tag_box": new_tag_box,
        "selected_tags": selected_tags
    }


def create_note_mode_buttons():
    mode_box = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=8
    )

    edit_button = Gtk.ToggleButton(
        label=t("BTN_EDIT"),
        active=True,
        css_classes=["note-mode-button"]
    )
    preview_button = Gtk.ToggleButton(
        label=t("BTN_PREVIEW"),
        group=edit_button,
        css_classes=["note-mode-button"]
    )
    
    help_button = Gtk.Button(
        label=t("BTN_MARKDOWN_HELP"),
        css_classes=["note-mode-button"]
    )
    
    mode_box.append(edit_button)
    mode_box.append(preview_button)
    mode_box.append(help_button)

    return {
        "mode_box": mode_box,
        "edit_button": edit_button,
        "preview_button": preview_button,
        "help_button": help_button
    }
