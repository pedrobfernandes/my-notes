from notes import get_notes, get_tags
from note_list import on_search_changed


def update_notes_controls(notes_controls, has_notes):
    for control in notes_controls:
        control.set_sensitive(has_notes)


def update_tags_controls(tags_controls, has_notes, has_tags):
    filter_button, manage_tags_button = tags_controls

    filter_button.set_sensitive(has_notes and has_tags)
    manage_tags_button.set_sensitive(has_tags)


def refresh_app_state(app_state, selected_note_id=None):
    notes = app_state["notes"]
    visible_notes = app_state["visible_notes"]
    notes_list = app_state["notes_list"]
    notes_controls = app_state["notes_controls"]
    tags_controls = app_state["tags_controls"]
    
    selected_row = notes_list.get_selected_row()
    previous_note_id = None
    
    if selected_row is not None:
        index = selected_row.get_index()
        previous_note_id = visible_notes[index]["id"]
    
    if selected_note_id is None:
        selected_note_id = previous_note_id
        
        
    
    note_results = get_notes()
    notes[:] = note_results
    
    on_search_changed(
        notes_controls[0],
        app_state
    )
    
    for index, note in enumerate(visible_notes):
        if note["id"] == selected_note_id:
            row = notes_list.get_row_at_index(index)
            notes_list.select_row(row)
            break
            
    
    update_notes_controls(notes_controls, bool(note_results))
    
    update_tags_controls(
        tags_controls,
        bool(note_results),
        bool(get_tags())
    )
