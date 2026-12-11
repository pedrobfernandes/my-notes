import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk
from pathlib import Path

from backup_ui import on_backup_clicked, on_restore_clicked
from database import init_db
from markdown_view import (
    on_copy_code,
    on_decide_policy,
    update_note_content,
)
from note_list import (
    on_delete_note_clicked,
    on_favorite_toggled,
    on_note_selected,
    on_search_changed,
    populate_notes_list,
)
from note_windows import (
    on_edit_note_clicked,
    on_new_note_clicked,
)
from notes import get_notes
from pdf_export import on_export_pdf_clicked
from tag_filter import populate_tag_filters
from tag_management import on_manage_tags_clicked
from ui_components import (
    create_content_panel,
    create_header,
    create_notes_panel,
)


BASE_DIR = Path(__file__).resolve().parent
CSS_PATH = BASE_DIR / "style.css"


def load_css():
    css_provider = Gtk.CssProvider()
    css_provider.load_from_path(str(CSS_PATH))
    
    display = Gdk.Display.get_default()
    
    if display is not None:
        Gtk.StyleContext.add_provider_for_display(
            display,
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )


def create_main_layout(header_box, notes_frame, content_frame):
    main_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=10
    )

    body_box = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=10, vexpand=True
    )

    body_box.append(notes_frame)
    body_box.append(content_frame)

    main_box.append(header_box)
    main_box.append(body_box)

    return main_box


def setup_shortcuts(
    window, notes, notes_list,
    note_title_label, content_view,
    search_entry, tags_label
):

    shortcut_controller = Gtk.ShortcutController()
    shortcut_controller.set_scope(Gtk.ShortcutScope.GLOBAL)

    new_note_shortcut = Gtk.Shortcut.new(
        Gtk.ShortcutTrigger.parse_string("<Control>n"),
        Gtk.CallbackAction.new(
            lambda widget, args: (
                on_new_note_clicked(None, notes, notes_list),
                True
            )[1]
        )
    )

    edit_shortcut = Gtk.Shortcut.new(
        Gtk.ShortcutTrigger.parse_string("<Control>e"),
        Gtk.CallbackAction.new(
            lambda widget, args: (
                on_edit_note_clicked(
                    None, notes_list,
                    notes, note_title_label,
                    content_view, search_entry,
                    tags_label
                ),
                True
            )[1]
        )
    )

    delete_shortcut = Gtk.Shortcut.new(
        Gtk.ShortcutTrigger.parse_string("Delete"),
        Gtk.CallbackAction.new(
            lambda widget, args: (
                on_delete_note_clicked(
                    None,
                    notes_list,
                    notes,
                    note_title_label,
                    content_view,
                    update_note_content
                ),
                True
            )[1]
        )
    )

    search_shortcut = Gtk.Shortcut.new(
        Gtk.ShortcutTrigger.parse_string("<Control>f"),
        Gtk.CallbackAction.new(
            lambda widget, args: search_entry.grab_focus()
        )
    )

    shortcut_controller.add_shortcut(new_note_shortcut)
    shortcut_controller.add_shortcut(edit_shortcut)
    shortcut_controller.add_shortcut(delete_shortcut)
    shortcut_controller.add_shortcut(search_shortcut)

    window.add_controller(shortcut_controller)


def connect_signals(
    notes_list, notes, content_view,
    note_title_label, favorite_button, tags_label,
    search_entry, edit_note_button,
    new_note_button, delete_note_button,
    manage_tags_button, export_pdf_button,
    backup_button, restore_button, window, selected_tags
):
    notes_list.connect(
        "row-selected", on_note_selected,
        notes, content_view, note_title_label,
        favorite_button, tags_label, update_note_content
    )

    favorite_button.connect(
        "toggled", on_favorite_toggled,
        notes_list, notes, search_entry, selected_tags
    )

    search_entry.connect(
        "search-changed", on_search_changed,
        notes, notes_list, selected_tags
    )

    edit_note_button.connect(
        "clicked", on_edit_note_clicked,
        notes_list, notes, note_title_label,
        content_view, search_entry, tags_label
    )

    new_note_button.connect(
        "clicked", on_new_note_clicked,
        notes, notes_list
    )

    delete_note_button.connect(
        "clicked", on_delete_note_clicked,
        notes_list, notes, note_title_label,
        content_view, update_note_content
    )

    manage_tags_button.connect(
        "clicked", on_manage_tags_clicked,
        tags_label, notes_list, notes
    )

    export_pdf_button.connect(
        "clicked", on_export_pdf_clicked,
        notes_list, notes, window, content_view
    )

    backup_button.connect(
        "clicked",
        on_backup_clicked,
        window
    )

    restore_button.connect(
        "clicked",
        on_restore_clicked,
        window, notes, notes_list
    )


def on_activate(app):
    load_css()
    init_db()
    notes = get_notes()

    window = Gtk.ApplicationWindow(application=app, title="My Notes")
    window.set_default_size(800, 600)

    header = create_header()

    header_box = header["header_box"]
    search_entry = header["search_entry"]
    manage_tags_button = header["manage_tags_button"]
    new_note_button = header["new_note_button"]
    edit_note_button = header["edit_note_button"]
    delete_note_button = header["delete_note_button"]
    header["filter_button"]
    tags_filter_box = header["tags_filter_box"]
    backup_button = header["backup_button"]
    restore_button = header["restore_button"]

    notes_panel = create_notes_panel()

    notes_frame = notes_panel["notes_frame"]
    notes_list = notes_panel["notes_list"]

    selected_tags = populate_tag_filters(
        tags_filter_box,
        search_entry,
        notes,
        notes_list
    )

    content_panel = create_content_panel(
        on_copy_code,
        on_decide_policy
    )

    content_frame = content_panel["content_frame"]
    note_title_label = content_panel["note_title_label"]
    tags_label = content_panel["tags_label"]
    content_view = content_panel["content_view"]
    export_pdf_button = content_panel["export_pdf_button"]
    favorite_button = content_panel["favorite_button"]

    main_box = create_main_layout(
        header_box,
        notes_frame,
        content_frame
    )

    connect_signals(
        notes_list,
        notes,
        content_view,
        note_title_label,
        favorite_button,
        tags_label,
        search_entry,
        edit_note_button,
        new_note_button,
        delete_note_button,
        manage_tags_button,
        export_pdf_button,
        backup_button,
        restore_button,
        window,
        selected_tags
    )

    populate_notes_list(notes, notes_list, notes.copy())
    window.set_child(main_box)

    setup_shortcuts(
        window, notes, notes_list,
        note_title_label, content_view,
        search_entry, tags_label
    )

    window.present()
