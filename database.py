import sqlite3
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "notes.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def connect_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    
    connection.execute("PRAGMA foreign_keys = ON")
    
    return connection


def create_table():
    connection = connect_db()
    cursor = connection.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            content TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tags (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE COLLATE NOCASE
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS note_tags (
            note_id INTEGER NOT NULL,
            tag_id INTEGER NOT NULL,
            PRIMARY KEY (note_id, tag_id),
            FOREIGN KEY (note_id) REFERENCES notes(id) ON DELETE CASCADE,
            FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
        )
    """)
    
    connection.commit()
    connection.close()


def init_db():
    create_table()


def get_notes():
    connection = connect_db()
    
    cursor = connection.cursor()
    
    cursor.execute("SELECT * FROM notes ORDER BY updated_at DESC")
    
    rows = cursor.fetchall()
    
    notes = [dict(row) for row in rows]
    
    connection.close()
    
    return notes


def add_note(title, content):
    connection = connect_db()
    
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cursor = connection.cursor()
    
    cursor.execute("""
        INSERT INTO notes (title, content, created_at, updated_at)
        VALUES (?, ?, ?, ?)
    """, (title, content, now, now))
    
    connection.commit()
    
    note_id = cursor.lastrowid
    connection.close()
    
    return note_id


def update_note(note_id, title, content):
    connection = connect_db()
    
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cursor = connection.cursor()
    
    cursor.execute("""
        UPDATE notes
        SET title = ?, content = ?, updated_at = ?
        WHERE id = ?
    """, (title, content, now, note_id))

    connection.commit()
    connection.close()


def delete_note(note_id):
    connection = connect_db()
    cursor = connection.cursor()
    
    cursor.execute(
        "DELETE FROM notes WHERE id = ?",
        (note_id,)
    )
    
    connection.commit()
    connection.close()


def get_search_type(search_term):
    if search_term.startswith("#"):
        return "keyword"
    
    return "title"


def is_valid_search(search_term):
    words = search_term.split()
    
    has_keyword = any(word.startswith("#") for word in words)
    has_normal_word = any(not word.startswith("#") for word in words)
    
    return not (has_keyword and has_normal_word)


def has_valid_keywords(search_term):
    words = search_term.split()
    
    return all(
        word.startswith("#") and len(word) > 1
        and not word.startswith("##")
        for word in words
    )


def extract_keywords(search_term):
    words = search_term.split()
    
    keywords = [
        word[1:]
        for word in words
    ]
    
    return keywords


def search_notes_by_keywords(keywords):
    connection = connect_db()
    cursor = connection.cursor()
    
    conditions = " OR ".join(
        ["title LIKE ?" for keyowrd in keywords]
    )
    
    query = f"""
        SELECT *
        FROM notes
        WHERE {conditions}
        ORDER BY updated_at DESC
    """
    
    parameters = tuple(f"%{keyword}%" for keyword in keywords)
    
    cursor.execute(query, parameters)
    
    rows = cursor.fetchall()
    notes = [dict(row) for row in rows]
    
    connection.close()
    return notes


def search_notes_by_title(search_term):
    connection = connect_db()
    cursor = connection.cursor()
    
    cursor.execute("""
        SELECT *
        FROM notes
        WHERE title LIKE ?
        ORDER BY updated_at DESC
    """, (f"%{search_term}%",))
    
    rows = cursor.fetchall()
    notes = [dict(row) for row in rows]
    
    connection.close()
    
    return notes


def validate_search(search_term):
    search_term = search_term.strip()
    
    if not search_term:
        return "empty"
    
    
    search_type = get_search_type(search_term)
    
    if not is_valid_search(search_term):
        return "invalid"
    
    if search_type == "keyword":
        if not has_valid_keywords(search_term):
            return "invalid_keywords"
    
    return "ok"


def search_notes(search_term):
    status = validate_search(search_term)
    
    if status != "ok":
        return [], status
    
    search_term = search_term.strip()
    search_type = get_search_type(search_term)
    
    if search_type == "title":
        notes = search_notes_by_title(search_term)
    else:
        keywords = extract_keywords(search_term)
        notes = search_notes_by_keywords(keywords)
    
    return notes, status


def add_tag(name):
    connection = connect_db()
    cursor = connection.cursor()
    
    cursor.execute(
        "INSERT OR IGNORE INTO tags (name) VALUES (?)",
        (name,)
    )
    
    cursor.execute(
        "SELECT id FROM tags WHERE name = ?",
        (name,)
    )
    
    tag_id = cursor.fetchone()["id"]
    
    connection.commit()
    connection.close()
    
    return tag_id


def get_tags():
    connection = connect_db()
    cursor = connection.cursor()
    
    cursor.execute("""
        SELECT id, name
        FROM tags
        ORDER BY name COLLATE NOCASE
    """)
    
    tags = cursor.fetchall()
    
    connection.close()
    return tags


def delete_tag(tag_id):
    connection = connect_db()
    cursor = connection.cursor()
    
    cursor.execute(
        "DELETE FROM tags WHERE id = ?",
        (tag_id,)
    )
    
    connection.commit()
    connection.close()


def add_tag_to_note(note_id, tag_id):
    connection = connect_db()
    cursor = connection.cursor()
    
    cursor.execute(
        """
        INSERT OR IGNORE INTO note_tags (note_id, tag_id)
        VALUES (?, ?)
        """,
        (note_id, tag_id)
    )
    
    connection.commit()
    connection.close()


def remove_tag_from_note(note_id, tag_id):
    connection = connect_db()
    cursor = connection.cursor()
    
    cursor.execute(
        """
        DELETE FROM note_tags
        WHERE note_id = ? AND tag_id = ?
        """,
        (note_id, tag_id)
    )
    
    connection.commit()
    connection.close()


def get_note_tags(note_id):
    connection = connect_db()
    cursor = connection.cursor()
    
    cursor.execute(
        """
        SELECT tags.id, tags.name
        FROM tags
        INNER JOIN note_tags
            ON tags.id = note_tags.tag_id
        WHERE note_tags.note_id = ?
        ORDER BY tags.name COLLATE NOCASE
        """,
        (note_id,)
    )
    
    tags = cursor.fetchall()
    connection.close()
    
    return tags
