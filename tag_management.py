import gi

gi.require_version("Gtk", "4.0")

from gi.repository import Gtk, GLib

from notes import (
    add_tag,
    delete_tag,
    get_note_tags,
    get_tags,
)


def on_add_tag_clicked(button, new_tag_entry, tags_box, selected_tags):
    name = new_tag_entry.get_text().strip()
    
    if name:
        tag_id = add_tag(name)
        
        tag_exists = False
        
        for tag in selected_tags:
            if tag["id"] == tag_id:
                tag_exists = True
                tag["check"].set_active(True)
        
        if not tag_exists:
            tag_check = Gtk.CheckButton(label=name)
            tag_check.set_active(True)
            tags_box.append(tag_check)
            
            selected_tags.append({
                "id": tag_id,
                "check": tag_check
            })
        
        new_tag_entry.set_text("")


def on_delete_tag_confirmation(alert, result, user_data):
    try:
        response = alert.choose_finish(result)
    except GLib.Error:
        return
    
    if response == 1:
        (
            tag, tags_list, tag_box,
            tags_label, notes_list, notes
        
        ) = user_data
                
        delete_tag(tag["id"])
        tags_list.remove(tag_box.get_parent())
        
        row = notes_list.get_selected_row()
        
        if row is not None:
            index = row.get_index()
            note_id = notes[index]["id"]
            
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
    button, tag, tags_list, tag_box, tags_label, notes_list, notes
):
    alert = Gtk.AlertDialog()
    
    alert.set_message("Eliminar tag?")
    alert.set_detail(
        f"A tag #{tag['name']} será removida de todas as notas associadas."
    )
    
    alert.set_buttons(["Cancelar", "Eliminar"])
    alert.set_cancel_button(0)
    alert.set_default_button(1)
    
    alert.choose(
        button.get_root(),
        None,
        on_delete_tag_confirmation,
        (tag, tags_list, tag_box, tags_label, notes_list, notes)
    )


def on_manage_tags_clicked(button, tags_label, notes_list, notes):
    manage_tags_window = Gtk.Window()
    manage_tags_window.set_title("Gerir tags")
    manage_tags_window.set_default_size(400, 300)
    
    manage_tags_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL
    )
    
    manage_tags_box.set_spacing(10)
    manage_tags_box.set_margin_start(12)
    manage_tags_box.set_margin_end(12)
    manage_tags_box.set_margin_top(12)
    manage_tags_box.set_margin_bottom(12)
    
    tags_list = Gtk.ListBox()
    tags_list.set_selection_mode(Gtk.SelectionMode.NONE)

    tags_scrolled = Gtk.ScrolledWindow()
    tags_scrolled.set_child(tags_list)
    tags_scrolled.set_vexpand(True)
    
    for tag in get_tags():
        tag_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL
        )
        
        tag_box.set_spacing(10)
        
        
        tag_label = Gtk.Label(label=tag["name"])
        tag_label.set_xalign(0)
        tag_label.set_hexpand(True)
        
        delete_button = Gtk.Button(label="Eliminar")
        
        delete_button.connect(
            "clicked",
            on_delete_tag_clicked,
            tag,
            tags_list,
            tag_box,
            tags_label,
            notes_list,
            notes
        )
        
        tag_box.append(tag_label)
        tag_box.append(delete_button)
        
        tags_list.append(tag_box)

    manage_tags_box.append(tags_scrolled)
    
    manage_tags_window.set_child(manage_tags_box)
    
    manage_tags_window.present()
