from gi.repository import Gtk

from notes import get_tags
from note_list import on_search_changed


def on_tag_filter_changed(app_state):
    on_search_changed(
        app_state["notes_controls"][0],
        app_state
    )


def on_tag_filter_toggled(check_button, tag_id, app_state):
    selected_tags = app_state["selected_tags"]
    
    if check_button.get_active():
        if tag_id not in selected_tags:
            selected_tags.append(tag_id)
    else:
        if tag_id in selected_tags:
            selected_tags.remove(tag_id)
    
    on_tag_filter_changed(app_state)


def populate_tag_filters(tags_filter_box, app_state):
    child = tags_filter_box.get_first_child()
    
    while child is not None:
        next_child = child.get_next_sibling()
        tags_filter_box.remove(child)
        child = next_child
        
    tags = get_tags()
    selected_tags = []
    
    for tag in tags:
        tag_check = Gtk.CheckButton(
            label=tag["name"],
            css_classes=["tag-filter"]
        )
        
        tag_check.connect(
            "toggled",
            on_tag_filter_toggled,
            tag["id"],
            app_state
        )
        
        tags_filter_box.append(tag_check)
