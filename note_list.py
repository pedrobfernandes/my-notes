import gi

gi.require_version("Gtk", "4.0")

from gi.repository import GLib, Gtk

from notes import (
    delete_note,
    get_note,
    get_note_tag_ids,
    get_note_tags,
    get_notes,
    search_notes,
    update_note_favorite,
)


def populate_notes_list(notes, notes_list, note_results):
    notes.clear()
    notes.extend(note_results)

    child = notes_list.get_first_child()

    while child is not None:
        next_child = child.get_next_sibling()
        notes_list.remove(child)
        child = next_child

    for note in notes:
        row = Gtk.ListBoxRow()

        row_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=8
        )

        note_label = Gtk.Label(label=note["title"], xalign=0)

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


def refresh_notes_list(notes, notes_list):
    note_results = get_notes()
    populate_notes_list(notes, notes_list, note_results)


def on_note_selected(
    list_box, row, notes,
    content_label,
    note_title_label,
    favorite_button,
    tags_label,
    update_note_content
):
    if row is not None:
        index = row.get_index()
        note_id = notes[index]["id"]
        note = get_note(note_id)

        if note is not None:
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
        favorite_button.set_active(False)
        favorite_button.set_label("☆")
        tags_label.set_visible(False)
        update_note_content(content_label, "")


def on_search_changed(search_entry, notes, notes_list, selected_tags):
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

    populate_notes_list(notes, notes_list, search_results)



def on_delete_note_clicked(
    button, notes_list, notes,
    note_title_label, content_label,
    update_note_content
):
    row = notes_list.get_selected_row()

    if row is None:
        return

    index = row.get_index()

    alert = Gtk.AlertDialog()

    alert.set_message("Eliminar nota?")
    alert.set_detail("Tem a certeza de que pretende eliminar esta nota?")

    alert.set_buttons(["Cancelar", "Eliminar"])
    alert.set_cancel_button(0)
    alert.set_default_button(1)

    alert.choose(
        notes_list.get_root(),
        None,
        on_delete_confirmation,
        (
            notes,
            notes_list,
            row,
            index,
            note_title_label,
            content_label,
            update_note_content
        )
    )


def on_delete_confirmation(
   alert, result, user_data
):
    (
        notes,
        notes_list,
        row,
        index,
        note_title_label,
        content_label,
        update_note_content
    ) = user_data

    response = alert.choose_finish(result)

    if response == 1:
        note_id = notes[index]["id"]
        delete_note(note_id)
        notes_list.remove(row)
        notes.pop(index)

        if notes:
            new_index = min(index, len(notes) - 1)
            new_row = notes_list.get_row_at_index(new_index)
            notes_list.select_row(new_row)
        else:
            note_title_label.set_text("")
            update_note_content(content_label, "")


def on_favorite_toggled(
    button, notes_list, notes,
    search_entry, selected_tags
):
    row = notes_list.get_selected_row()

    if row is not None:
        index = row.get_index()
        note_id = notes[index]["id"]
        note = get_note(note_id)

        if note is not None:
            is_favorite = int(button.get_active())

            if is_favorite != note["is_favorite"]:
                update_note_favorite(note, is_favorite)

                on_search_changed(
                    search_entry, notes, notes_list, selected_tags
                )

                for index, note in enumerate(notes):
                    if note["id"] == note_id:
                        row = notes_list.get_row_at_index(index)
                        notes_list.select_row(row)
                        break

#                 notes[index]["is_favorite"] = is_favorite
#
#             row_box = row.get_child()
#             favorite_label = row_box.get_first_child()
#
#             if is_favorite:
#                 favorite_label.set_text("★")
#                 button.set_label("★")
#             else:
#                 favorite_label.set_text("")
#                 button.set_label("☆")
