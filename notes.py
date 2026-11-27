from database import (
    get_notes as db_get_notes,
    add_note as db_add_note,
    update_note as db_update_note,
    delete_note as db_delete_note,
    search_notes as db_search_notes
)


def add_note(title, content):
    note_id = db_add_note(title, content)
    
    notes = db_get_notes()

    for note in notes:
        if note["id"] == note_id:
            return note
            


def update_note(note, title, content):
    db_update_note(note["id"], title, content)
    
    note["title"] = title
    note["content"] = content


def delete_note(note_id):
    db_delete_note(note_id)


def get_notes():
    return db_get_notes()


def get_note(note_id):
    notes = get_notes()
    
    for note in notes:
        if note["id"] == note_id:
            return note
            


def get_note_count():
    return len(get_notes())


def search_notes(search_term):
    return db_search_notes(search_term)
