import gi

gi.require_version("Gtk", "4.0")

from gi.repository import Gtk, GLib

from notes import (
    add_tag,
    delete_tag,
    get_note_tags,
    get_tags,
)

from i18n import t
from app_state import update_tags_controls
from ui_components import show_confirmation_dialog


def on_add_tag_clicked(
    button, new_tag_entry, tags_box,
    selected_tags, tags_controls, notes
):
    name = new_tag_entry.get_text().strip()

    if name:
        tag_exists = False

        for tag in selected_tags:
            if tag["name"].casefold() == name.casefold():
                tag_exists = True
                tag["check"].set_active(True)

        if tag_exists == False:
            tag_check = Gtk.CheckButton(label=name)
            tag_check.set_active(True)
            tags_box.append(tag_check)

            selected_tags.append({
                "id": None,
                "name": name,
                "check": tag_check
            })

        new_tag_entry.set_text("")


def on_delete_tag_confirmation(response, user_data):
    if response == 1:
        (
            tag, tags_list, tag_box,
            tags_label, notes_list, notes,
            visible_notes, tags_controls,
            app_state

        ) = user_data

        delete_tag(tag["id"])
        
        app_state["populate_tag_filters"](
            app_state["tags_filter_box"],
            app_state
        )
        
        update_tags_controls(
            tags_controls,
            bool(notes),
            bool(get_tags())
        )
        
        tags_list.remove(tag_box.get_parent())

        row = notes_list.get_selected_row()

        if row is not None:
            index = row.get_index()
            note_id = visible_notes[index]["id"]

            note_tags = get_note_tags(note_id)

            if note_tags:
                tags_text = "  ".join(
                    f"#{tag['name']}" for tag in note_tags
                )

                tags_label.set_text(tags_text)
                tags_label.set_visible(True)
            else:
                tags_label.set_visible(False)


def on_delete_tag_clicked(
    button, tag, tags_list,
    tag_box, tags_label, notes_list,
    notes, visible_notes, tags_controls,
    app_state
):
    show_confirmation_dialog(
        button.get_root(),
        t("CONFIRM_DELETE_TAG"),
        t("CONFIRM_DELETE_TAG_DETAIL").format(
            name=tag["name"]
        ),
        t("BTN_CANCEL"),
        t("BTN_DELETE"),
        on_delete_tag_confirmation,
        (
            tag, tags_list, tag_box,
            tags_label, notes_list,
            notes, visible_notes,
            tags_controls, app_state
        )
    )


def on_manage_tags_clicked(button, app_state, parent_window):
    tags_label = app_state["tags_label"]
    notes_list = app_state["notes_list"]
    notes = app_state["notes"]
    visible_notes = app_state["visible_notes"]
    tags_controls = app_state["tags_controls"]
    
    manage_tags_window = Gtk.Window(
        icon_name="my-notes",
        transient_for=parent_window,
        modal=True
    )
    manage_tags_window.set_title(t("WINDOW_MANAGE_TAGS"))
    manage_tags_window.set_default_size(400, 300)

    manage_tags_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL
    )

    manage_tags_box.set_spacing(10)
    manage_tags_box.set_margin_start(12)
    manage_tags_box.set_margin_end(12)
    manage_tags_box.set_margin_top(12)
    manage_tags_box.set_margin_bottom(12)

    tags_list = Gtk.ListBox(css_classes=["manage-tags-list"])
    tags_list.set_selection_mode(Gtk.SelectionMode.NONE)

    tags_scrolled = Gtk.ScrolledWindow()
    tags_scrolled.set_child(tags_list)
    tags_scrolled.set_vexpand(True)

    for tag in get_tags():
        tag_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=10
        )

        tag_label = Gtk.Label(
            label=tag["name"],
            xalign=0, hexpand=True,
            css_classes=["manage-tag-label"]
        )

        delete_button = Gtk.Button(
            label=t("BTN_DELETE"),
            css_classes=["manage-tag-button"],
        )

        delete_button.connect(
            "clicked",
            on_delete_tag_clicked,
            tag,
            tags_list,
            tag_box,
            tags_label,
            notes_list,
            notes,
            visible_notes,
            tags_controls,
            app_state
        )

        tag_box.append(tag_label)
        tag_box.append(delete_button)

        tags_list.append(tag_box)

    manage_tags_box.append(tags_scrolled)

    manage_tags_window.set_child(manage_tags_box)

    manage_tags_window.present()
