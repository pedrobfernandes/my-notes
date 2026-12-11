from gi.repository import Gtk

from notes import get_tags
from note_list import on_search_changed


def on_tag_filter_changed(
    selected_tags, search_entry,
    notes, notes_list
):
    on_search_changed(
        search_entry, notes,
        notes_list, selected_tags
    )


def on_tag_filter_toggled(
    check_button, tag_id, selected_tags,
    search_entry, notes, notes_list
):
    if check_button.get_active():
        if tag_id not in selected_tags:
            selected_tags.append(tag_id)
    else:
        if tag_id in selected_tags:
            selected_tags.remove(tag_id)
    
    on_tag_filter_changed(
        selected_tags, search_entry,
        notes, notes_list
    )


def populate_tag_filters(
    tags_filter_box, search_entry,
    notes, notes_list
):
    tags = get_tags()
    selected_tags = []
    
    for tag in tags:
        tag_check = Gtk.CheckButton(label=tag["name"], css_classes=["tag-filter"])
        
        tag_check.connect(
            "toggled",
            on_tag_filter_toggled,
            tag["id"],
            selected_tags,
            search_entry,
            notes,
            notes_list
        )
        
        tags_filter_box.append(tag_check)
    
    return selected_tags
