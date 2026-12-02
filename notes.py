from database import (
    get_notes as db_get_notes,
    add_note as db_add_note,
    update_note as db_update_note,
    delete_note as db_delete_note,
    search_notes as db_search_notes,
    get_tags as db_get_tags,
    add_tag as db_add_tag,
    delete_tag as db_delete_tag,
    add_tag_to_note as db_add_tag_to_note,
    remove_tag_from_note as db_remove_tag_from_note,
    get_note_tags as db_get_note_tags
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


def get_tags():
    return db_get_tags()


def add_tag(name):
    return db_add_tag(name)


def delete_tag(tag_id):
    db_delete_tag(tag_id)


def add_tag_to_note(note_id, tag_id):
    db_add_tag_to_note(note_id, tag_id)


def remove_tag_from_note(note_id, tag_id):
    db_remove_tag_from_note(note_id, tag_id)


def get_note_tags(note_id):
    return db_get_note_tags(note_id)


def get_note_tag_ids(note_id):
    tags = get_note_tags(note_id)
    tag_ids = []
    
    for tag in tags:
        tag_ids.append(tag["id"])
    
    return tag_ids
