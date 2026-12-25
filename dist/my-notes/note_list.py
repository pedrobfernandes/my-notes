import gi

gi.require_version("Gtk", "4.0")

from gi.repository import GLib, Gtk, Pango

from notes import (
    delete_all_notes_and_tags,
    delete_note,
    get_note,
    get_note_tag_ids,
    get_note_tags,
    get_notes,
    search_notes,
    update_note_favorite,
)

from ui_components import show_confirmation_dialog
from markdown_view import toggle_theme


def on_theme_toggled(button, app_state):
    new_theme = toggle_theme()
    
    if new_theme == "dark":
        button.set_label("☾")
        button.set_tooltip_text("Mudar para tema claro")
    else:
        button.set_label("☀")
        button.set_tooltip_text("Mudar para tema escuro")
    
    notes_list = app_state["notes_list"]
    selected_row = notes_list.get_selected_row()
    
    on_note_selected(
        notes_list,
        selected_row,
        app_state
    )
        

def populate_notes_list(notes_list, note_results, visible_notes):
    visible_notes.clear()
    visible_notes.extend(note_results)

    child = notes_list.get_first_child()

    while child is not None:
        next_child = child.get_next_sibling()
        notes_list.remove(child)
        child = next_child

    for note in visible_notes:
        row = Gtk.ListBoxRow(css_classes=["note-row"])

        row_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=8
        )

        note_label = Gtk.Label(
            label=note["title"], xalign=0,
            css_classes=["note-title"],
            ellipsize=Pango.EllipsizeMode.END
        )

        favorite_label = Gtk.Label(
            label="★" if note["is_favorite"] else ""
        )

        row_box.append(favorite_label)
        row_box.append(note_label)

        row.set_child(row_box)
        notes_list.append(row)

    first_row = notes_list.get_row_at_index(0)

    if first_row is not None:
        notes_list.select_row(first_row)


def on_note_selected(
    list_box, row, app_state
):
    visible_notes = app_state["visible_notes"]
    content_label = app_state["content_view"]
    note_title_label = app_state["note_title_label"]
    tags_label = app_state["tags_label"]
    update_note_content = app_state["update_note_content"]
    note_buttons = app_state["note_buttons"]
    
    favorite_button = note_buttons[0]

    if row is not None:
        index = row.get_index()
        note_id = visible_notes[index]["id"]
        note = get_note(note_id)

        if note is not None:
            for button in note_buttons:
                button.set_sensitive(True)
            note_tags = get_note_tags(note_id)

            if note_tags:
                tags_text = "  ".join(
                    f"#{tag['name']}" for tag in note_tags
                )

                tags_label.set_text(tags_text)
                tags_label.set_visible(True)
            else:
                tags_label.set_visible(False)


            safe_title = GLib.markup_escape_text(note["title"])
            note_title_label.set_markup(
                f"<span size='large' weight='bold'>{safe_title}</span>"
            )

            if note["is_favorite"]:
                favorite_button.set_active(True)
                favorite_button.set_label("★")
            else:
                favorite_button.set_active(False)
                favorite_button.set_label("☆")

            update_note_content(content_label, note["content"])
    else:
        note_title_label.set_text("")

        for button in note_buttons:
            button.set_sensitive(False)

        favorite_button.set_active(False)
        favorite_button.set_label("☆")
        tags_label.set_visible(False)
        update_note_content(content_label, "")


def on_search_changed(search_entry, app_state):
    notes_list = app_state["notes_list"]
    selected_tags = app_state["selected_tags"]
    visible_notes = app_state["visible_notes"]
    
    search_term = search_entry.get_text()
    search_results, status = search_notes(search_term)

    if status == "empty":
        search_results = get_notes()

    elif status != "ok":
        search_results = []

    if selected_tags:
        filtered_notes = []

        for note in search_results:
            note_tag_ids = get_note_tag_ids(note["id"])

            for tag_id in selected_tags:
                if tag_id in note_tag_ids:
                    filtered_notes.append(note)
                    break

        search_results = filtered_notes

    populate_notes_list(notes_list, search_results, visible_notes)



def on_delete_note_clicked(button, app_state):
    notes_list = app_state["notes_list"]
    visible_notes = app_state["visible_notes"]

    row = notes_list.get_selected_row()

    if row is None:
        return

    index = row.get_index()

    show_confirmation_dialog(
        notes_list.get_root(),
        "Eliminar nota?",
        "Tem a certeza que pretende eliminar esta nota?",
        "Cancelar", "Eliminar",
        on_delete_confirmation,(
            app_state, row, index,
            app_state["refresh_app_state"]
        )
    )


def on_delete_confirmation(response, user_data):
    app_state, row, index, refresh_app_state = user_data

    if response == 1:
        visible_notes = app_state["visible_notes"]
        note_id = visible_notes[index]["id"]

        selected_note_id = None

        if len(visible_notes) > 1:
            next_index = index + 1

            if next_index >= len(visible_notes):
                next_index = index - 1

            selected_note_id = visible_notes[next_index]["id"]

        delete_note(note_id)
        refresh_app_state(app_state, selected_note_id)


def on_favorite_toggled(button, app_state):
    notes_list = app_state["notes_list"]
    visible_notes = app_state["visible_notes"]
    search_entry = app_state["notes_controls"][0]
    selected_tags = app_state["selected_tags"]
    
    row = notes_list.get_selected_row()

    if row is not None:
        index = row.get_index()
        note_id = visible_notes[index]["id"]
        note = get_note(note_id)

        if note is not None:
            is_favorite = int(button.get_active())

            if is_favorite != note["is_favorite"]:
                update_note_favorite(note, is_favorite)

                on_search_changed(
                    search_entry, app_state
                )

                for index, note in enumerate(visible_notes):
                    if note["id"] == note_id:
                        row = notes_list.get_row_at_index(index)
                        notes_list.select_row(row)
                        break


def on_delete_all_confirmation(response, app_state):
    if response == 1:
        delete_all_notes_and_tags()
        app_state["refresh_app_state"](app_state)
        


def on_delete_all_clicked(button, app_state):
    show_confirmation_dialog(
        app_state["notes_list"].get_root(),
        "Eliminar tudo?",
        "Tem a certeza de que pretende eliminar todas as notas e tags?"
        " Esta ação não pode ser desfeita.",
        "Cancelar", "Eliminar tudo",
        on_delete_all_confirmation,
        app_state
    )
