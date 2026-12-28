import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk
from pathlib import Path

from app_state import (
    update_notes_controls,
    update_tags_controls,
    refresh_app_state
)

from backup_ui import on_backup_clicked, on_restore_clicked
from database import init_db
from markdown_view import (
    on_copy_code,
    on_decide_policy,
    update_note_content,
)
from note_list import (
    on_delete_all_clicked,
    on_delete_note_clicked,
    on_favorite_toggled,
    on_note_selected,
    on_search_changed,
    populate_notes_list,
    on_theme_toggled
)
from note_windows import (
    on_edit_note_clicked,
    on_new_note_clicked,
)
from notes import get_notes, get_tags
from pdf_export import on_export_pdf_clicked
from tag_filter import populate_tag_filters
from tag_management import on_manage_tags_clicked
from ui_components import (
    create_content_panel,
    create_header,
    create_notes_panel,
)
from settings import load_theme
from i18n import t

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

    body_box = Gtk.Paned(
        orientation=Gtk.Orientation.HORIZONTAL,
        vexpand=True, wide_handle=True,
        position=230,
    )

    body_box.set_start_child(notes_frame)
    body_box.set_end_child(content_frame)
    body_box.set_shrink_start_child(False)

    main_box.append(header_box)
    main_box.append(body_box)

    return main_box


def setup_shortcuts(window, app_state):
    shortcut_controller = Gtk.ShortcutController()
    shortcut_controller.set_scope(Gtk.ShortcutScope.GLOBAL)

    new_note_shortcut = Gtk.Shortcut.new(
        Gtk.ShortcutTrigger.parse_string("<Control>n"),
        Gtk.CallbackAction.new(
            lambda widget, args: (
                on_new_note_clicked(None, app_state, window),
                True
            )[1]
        )
    )

    edit_shortcut = Gtk.Shortcut.new(
        Gtk.ShortcutTrigger.parse_string("<Control>e"),
        Gtk.CallbackAction.new(
            lambda widget, args: (
                on_edit_note_clicked(None, app_state, window),
                True
            )[1]
        )
    )

    delete_shortcut = Gtk.Shortcut.new(
        Gtk.ShortcutTrigger.parse_string("Delete"),
        Gtk.CallbackAction.new(
            lambda widget, args: (
                on_delete_note_clicked(None, app_state),
                True
            )[1]
        )
    )

    search_shortcut = Gtk.Shortcut.new(
        Gtk.ShortcutTrigger.parse_string("<Control>f"),
        Gtk.CallbackAction.new(
            lambda widget, args: (
                app_state["notes_controls"][0].grab_focus(),
                True
            )[1]
        )
    )

    shortcut_controller.add_shortcut(new_note_shortcut)
    shortcut_controller.add_shortcut(edit_shortcut)
    shortcut_controller.add_shortcut(delete_shortcut)
    shortcut_controller.add_shortcut(search_shortcut)

    window.add_controller(shortcut_controller)


def connect_signals(
    new_note_button, restore_button,
    theme_button, window, app_state
):    
    (
        favorite_button, export_pdf_button,
        edit_note_button, delete_note_button

    ) = app_state["note_buttons"]
    
    search_entry, backup_button, delete_all_button = app_state["notes_controls"]
    manage_tags_button = app_state["tags_controls"][1]
    notes_list = app_state["notes_list"]

    notes_list.connect(
        "row-selected", on_note_selected,
        app_state
    )

    favorite_button.connect(
        "toggled", on_favorite_toggled,
        app_state
    )

    search_entry.connect(
        "search-changed", on_search_changed,
        app_state
    )

    edit_note_button.connect(
        "clicked", on_edit_note_clicked,
        app_state, window
    )

    new_note_button.connect(
        "clicked", on_new_note_clicked,
        app_state, window
    )

    delete_note_button.connect(
        "clicked", on_delete_note_clicked, app_state
    )

    manage_tags_button.connect(
        "clicked", on_manage_tags_clicked,
        app_state, window
    )

    export_pdf_button.connect(
        "clicked", on_export_pdf_clicked,
        app_state, window
    )
    
    theme_button.connect(
        "toggled",
        on_theme_toggled,
        app_state
    )

    backup_button.connect(
        "clicked",
        on_backup_clicked,
        window
    )

    restore_button.connect(
        "clicked",
        on_restore_clicked,
        app_state, window
    )
    
    delete_all_button.connect(
        "clicked",
        on_delete_all_clicked,
        app_state
    )


def on_activate(app):
    load_css()
    init_db()
    notes = get_notes()
    visible_notes = []

    window = Gtk.ApplicationWindow(
        application=app,
        title="My Notes",
        icon_name="my-notes"
    )
    window.set_default_size(800, 600)

    header = create_header()

    header_box = header["header_box"]
    search_entry = header["search_entry"]
    manage_tags_button = header["manage_tags_button"]
    new_note_button = header["new_note_button"]
    edit_note_button = header["edit_note_button"]
    delete_note_button = header["delete_note_button"]
    filter_button = header["filter_button"]
    tags_filter_box = header["tags_filter_box"]
    backup_button = header["backup_button"]
    restore_button = header["restore_button"]
    delete_all_button = header["delete_all_button"]

    notes_panel = create_notes_panel()

    notes_frame = notes_panel["notes_frame"]
    notes_list = notes_panel["notes_list"]
    
    selected_tags = []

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
    theme_button = content_panel["theme_button"]
    
    theme = load_theme()
    
    if theme == "dark":
        theme_button.set_label("☾")
        theme_button.set_tooltip_text(t("TOOLTIP_LIGHT_THEME"))
        theme_button.set_active(True)
    else:
        theme_button.set_label("☀")
        theme_button.set_tooltip_text(t("TOOLTIP_DARK_THEME"))
        theme_button.set_active(False)
        

    main_box = create_main_layout(
        header_box,
        notes_frame,
        content_frame
    )

    note_buttons = (
        favorite_button, export_pdf_button,
        edit_note_button, delete_note_button
    )

    notes_controls = (search_entry, backup_button, delete_all_button)
    tags_controls = (filter_button, manage_tags_button)

    update_notes_controls(notes_controls, bool(notes))
    update_tags_controls(
        tags_controls,
        bool(notes),
        bool(get_tags())
    )


    app_state = {
        "notes": notes,
        "visible_notes": visible_notes,
        "notes_list": notes_list,
        "selected_tags": selected_tags,
        "notes_controls": notes_controls,
        "tags_filter_box": tags_filter_box,
        "tags_controls": tags_controls,
        "note_buttons": note_buttons,
        "note_title_label": note_title_label,
        "tags_label": tags_label,
        "content_view": content_view,
        "update_note_content": update_note_content,
        "populate_tag_filters": populate_tag_filters,
        "refresh_app_state": refresh_app_state,
        "delete_all_button": delete_all_button,
        "theme_button": theme_button
    }
    
    update_note_content(app_state["content_view"], "")
    
    populate_tag_filters(
        tags_filter_box,
        app_state
    )

    connect_signals(
       new_note_button,
       restore_button,
       theme_button,
       window, app_state
    )

    populate_notes_list(notes_list, notes.copy(), visible_notes)
    window.set_child(main_box)
    
    setup_shortcuts(window, app_state)

    window.present()
