import gi

gi.require_version("Gtk", "4.0")
gi.require_version("WebKit", "6.0")

from html import escape
from pathlib import Path

from gi.repository import Gdk, Gio, GLib, Gtk, WebKit

from database import init_db
from markdown_utils import render_markdown
from notes import (
    add_note,
    add_tag,
    add_tag_to_note,
    delete_note,
    get_note,
    get_note_count,
    get_note_tags,
    get_notes,
    get_tags,
    remove_tag_from_note,
    delete_tag,
    search_notes,
    update_note,
)

BASE_DIR = Path(__file__).resolve().parent
CSS_PATH = BASE_DIR / "markdown.css"
PDF_CSS_PATH = BASE_DIR / "pdf.css"

pdf_load_handler_id = None
pdf_print_operation = None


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
        


def create_pdf_html(title, content):
    html_content = render_markdown(content)
    safe_title = escape(title)

    html = f"""
    <!DOCTYPE html>
    <html lang="pt">
        <head>
            <meta charset="UTF-8">
            <link rel="stylesheet" href="{PDF_CSS_PATH.name}">
            <link rel="stylesheet" href="assets/highlight/github.min.css">
            <title>{safe_title}</title>
        </head>
        <body>
            <h1>{safe_title}</h1>

            {html_content}

            <script src="assets/highlight/highlight.min.js"></script>
            <script>
                hljs.highlightAll();
            </script>
        </body>
    </html>
    """

    return html


def on_pdf_print_finished(operation, web_view, content):
    global pdf_print_operation

    update_note_content(web_view, content)

    pdf_print_operation = None


def on_pdf_print_failed(operation, error):
    print(f"Erro ao gerar PDF: {error.message}")


def on_pdf_html_loaded(web_view, load_event, window, content):
    global pdf_load_handler_id
    global pdf_print_operation

    if load_event != WebKit.LoadEvent.FINISHED:
        return

    web_view.disconnect(pdf_load_handler_id)
    pdf_load_handler_id = None

    pdf_print_operation = WebKit.PrintOperation.new(web_view)

    pdf_print_operation.connect(
        "finished", on_pdf_print_finished,
        web_view, content
    )

    pdf_print_operation.connect(
        "failed", on_pdf_print_failed
    )

    response = pdf_print_operation.run_dialog(window)

    if response == WebKit.PrintOperationResponse.CANCEL:
        update_note_content(web_view, content)
        pdf_print_operation = None




def on_export_pdf_clicked(
    button, notes_list, notes, window, content_view
):
    row = notes_list.get_selected_row()

    if row is not None:
        index = row.get_index()
        note_id = notes[index]["id"]

    note = get_note(note_id)

    if note is not None:
        title = note["title"]
        content = note["content"]


    global pdf_load_handler_id
    pdf_html = create_pdf_html(title, content)

    pdf_load_handler_id = content_view.connect(
        "load-changed",
        on_pdf_html_loaded,
        window,
        content
    )

    content_view.load_html(
        pdf_html,
        BASE_DIR.as_uri() + "/"
    )



def on_copy_code(manager, message):
    code = message.to_string()

    display = Gdk.Display.get_default()

    if display is not None:
        clipboard = display.get_clipboard()
        clipboard.set(code)


def on_decide_policy(web_view, decision, decision_type):
    if decision_type == WebKit.PolicyDecisionType.NAVIGATION_ACTION:
        navigation_action = decision.get_navigation_action()

        if navigation_action.get_navigation_type() == WebKit.NavigationType.LINK_CLICKED:
                uri = navigation_action.get_request().get_uri()

                try:
                    Gio.AppInfo.launch_default_for_uri(uri, None)
                except GLib.Error:
                    alert = Gtk.AlertDialog()
                    alert.set_message("Não foi possivel abrir o Link")
                    alert.set_detail(
                        "Não existe uma aplicação predefinida disponível "
                        "para abrir este endereço."
                    )
                    alert.set_buttons(["OK"])
                    alert.show(web_view.get_root())

                decision.ignore()
                return True

        return False



def update_note_content(content_view, content):
    html_content = render_markdown(content)

    html = f"""
    <!DOCTYPE html>
    <html lang="pt"
        <head>
            <meta charset="UTF-8">
            <link rel="stylesheet" href="{CSS_PATH.name}">
            <link rel="stylesheet" href="assets/highlight/github-dark.min.css">
        </head>
        <body>
            {html_content}
            <script src="assets/highlight/highlight.min.js"></script>
           <script>
                hljs.highlightAll();

                document.querySelectorAll("pre").forEach((pre) => {{
                    const code = pre.querySelector("code");

                    if (code) {{
                        const button = document.createElement("button");

                        button.textContent = "Copiar";
                        button.classList.add("copy-button")

                        button.addEventListener("click", () => {{
                            window.webkit.messageHandlers.copy_code.postMessage(
                                code.textContent
                            );

                            button.textContent = "Copiado!";

                            setTimeout(() => {{
                                button.textContent = "Copiar";
                            }}, 1500);
                        }});

                        pre.appendChild(button);
                    }}
                }});
            </script>
        </body>
    </html>
    """

    content_view.load_html(
        html,
        CSS_PATH.parent.as_uri() + "/"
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
        content_label
    ) = user_data

    response = alert.choose_finish(result)

    if response == 1:
        note_id = notes[index]["id"]
        delete_note(note_id)
        notes_list.remove(row)
        notes.pop(index)

        if notes:
            new_index = min(index, get_note_count() - 1)
            new_row = notes_list.get_row_at_index(new_index)
            notes_list.select_row(new_row)
        else:
            note_title_label.set_text("")
            update_note_content(content_label, "")


def on_delete_note_clicked(
    button, notes_list, notes,
    note_title_label, content_label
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
            content_label
        )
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

        note_label = Gtk.Label(label=note["title"])
        note_label.set_xalign(0)

        row.set_child(note_label)
        notes_list.append(row)

    first_row = notes_list.get_row_at_index(0)

    if first_row is not None:
        notes_list.select_row(first_row)


def refresh_notes_list(notes, notes_list):
    note_results = get_notes()
    populate_notes_list(notes, notes_list, note_results)


def on_edit_discard_confirmation(dialog, result, close_data):
    response = dialog.choose_finish(result)

    edit_note_window, close_state = close_data

    if response == 1:
        close_state["allow_close"] = True
        edit_note_window.close()


def on_edit_window_close_request(
    window, title_entry, content_buffer,
    original_title, original_content,
    close_state, selected_tags, selected_note_tags
):
    if close_state["allow_close"]:
        return False

    current_title =  title_entry.get_text().strip()

    start_iter = content_buffer.get_start_iter()
    end_iter = content_buffer.get_end_iter()

    current_content = content_buffer.get_text(
        start_iter, end_iter, True
    )
    
    current_tag_ids = []
    
    for tag in selected_tags:
        if tag["check"].get_active():
            current_tag_ids.append(tag["id"])
    
    tags_changed = set(current_tag_ids) != set(selected_note_tags)
            

    has_changed = (
        current_title != original_title
        or current_content != original_content
        or tags_changed
    )

    if not has_changed:
        return False

    alert = Gtk.AlertDialog()

    alert.set_message("Descartar alterações?")
    alert.set_detail(
        "Existem alterações que ainda não foram guardadas. "
        "Pretende descartá-las?"
    )

    alert.set_buttons([
        "Continuar a editar",
        "Descartar alterações"
    ])

    alert.set_cancel_button(0)
    alert.set_default_button(0)

    alert.choose(
        window,
        None,
        on_edit_discard_confirmation,
        (window, close_state)
    )

    return True


def on_save_edit_clicked(
    button, title_entry, content_buffer,
    note, row, notes, notes_list,
    note_title_label, tags_label, content_label,
    edit_note_window, search_entry,
    close_state, selected_tags
):
    title = title_entry.get_text().strip()

    if not title:
        alert = Gtk.AlertDialog()

        alert.set_message("Título obrigatório")
        alert.set_detail("Tem que indicar o título para a nota.")

        alert.set_buttons(["OK"])
        alert.show(edit_note_window)

        return

    start_iter = content_buffer.get_start_iter()
    end_iter = content_buffer.get_end_iter()

    content = content_buffer.get_text(start_iter, end_iter, True)

    update_note(note, title, content)
    
    current_tags = get_note_tags(note["id"])
    
    current_tag_ids = [
        tag["id"] for tag in current_tags
    ]
    
    for tag in selected_tags:
        tag_id = tag["id"]
        
        if tag["check"].get_active():
            if tag_id not in current_tag_ids:
                add_tag_to_note(note["id"], tag_id)
        
        else:
            if tag_id in current_tag_ids:
                remove_tag_from_note(note["id"], tag_id)
                
                
    updated_tags = get_note_tags(note["id"])
    
    if updated_tags:
        tags_text = "  ".join(
            f"#{tag['name']}" for tag in updated_tags
        )
        
        tags_label.set_text(tags_text)
        tags_label.set_visible(True)
    else:
        tags_label.set_visible(False)
        

    safe_title = GLib.markup_escape_text(title)
    note_title_label.set_markup(
        f"<span size='large' weight='bold'>{safe_title}</span>"
    )

    update_note_content(content_label, note["content"])

    search_entry.set_text("")
    close_state["allow_close"] = True
    edit_note_window.close()


def on_save_note_clicked(
    button, title_entry,
    content_buffer,
    notes,notes_list,
    new_note_window,
    selected_tags
):
    title = title_entry.get_text().strip()

    if not title:
        alert = Gtk.AlertDialog()

        alert.set_message("Título obrigatório")
        alert.set_detail("Tem que indicar um título para a nota")

        alert.set_buttons(["OK"])
        alert.show(new_note_window)

        return

    start_iter = content_buffer.get_start_iter()
    end_iter = content_buffer.get_end_iter()

    content = content_buffer.get_text(start_iter, end_iter, True)

    note = add_note(title, content)

    if note is not None:
        for tag in selected_tags:
            if tag["check"].get_active():
                add_tag_to_note(note["id"], tag["id"])
                
        refresh_notes_list(notes, notes_list)
        new_note_window.close()


def on_edit_note_clicked(
    button, notes_list, notes,
    note_title_label, content_label, search_entry, tags_label
):
    row = notes_list.get_selected_row()

    if row is not None:
        index = row.get_index()
        note_id = notes[index]["id"]
        note = get_note(note_id)

        if note is not None:
            edit_note_window = Gtk.Window()
            edit_note_window.set_title("Editar nota")
            edit_note_window.set_default_size(700, 400)

            edit_note_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)

            edit_note_box.set_spacing(10)
            edit_note_box.set_margin_start(12)
            edit_note_box.set_margin_end(12)
            edit_note_box.set_margin_top(12)
            edit_note_box.set_margin_bottom(12)

            edit_note_window.set_child(edit_note_box)

            title_entry = Gtk.Entry()
            title_entry.set_text(note["title"])
            
            tags_box = Gtk.Box(
                orientation=Gtk.Orientation.HORIZONTAL
            )
            
            tags_box.set_spacing(8)
            tags_box.set_halign(Gtk.Align.START)
            
            selected_note_tags = [
                tag["id"] for tag in get_note_tags(note_id)
            ]
            
            selected_tags = []
            
            for tag in get_tags():
                tag_check = Gtk.CheckButton(label=tag["name"])
                
                if tag["id"] in selected_note_tags:
                    tag_check.set_active(True)
                
                tags_box.append(tag_check)
                
                selected_tags.append({
                    "id": tag["id"],
                    "check": tag_check
                })
            
            new_tag_entry = Gtk.Entry()
            new_tag_entry.set_placeholder_text("Nova tag...")
            
            add_tag_button = Gtk.Button(label="Adicional tag")
            
            new_tag_box = Gtk.Box(
                orientation=Gtk.Orientation.HORIZONTAL
            )
            
            new_tag_box.set_spacing(8)
            
            new_tag_box.append(new_tag_entry)
            new_tag_box.append(add_tag_button)
            
            add_tag_button.connect(
                "clicked",
                on_add_tag_clicked,
                new_tag_entry,
                tags_box,
                selected_tags
            )
                    

            content_textview = Gtk.TextView()
            content_textview.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)

            content_buffer = content_textview.get_buffer()
            content_buffer.set_text(note["content"])

            original_title = note["title"]
            original_content = note["content"]

            close_state = {"allow_close": False}

            content_scrolled = Gtk.ScrolledWindow()
            content_scrolled.set_child(content_textview)
            content_scrolled.set_vexpand(True)

            edit_note_box.append(title_entry)
            edit_note_box.append(tags_box)
            edit_note_box.append(new_tag_box)
            edit_note_box.append(content_scrolled)

            save_button = Gtk.Button(label="Guardar alterações")

            buttons_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)

            buttons_box.set_spacing(8)
            buttons_box.set_halign(Gtk.Align.END)

            cancel_button = Gtk.Button(label="Cancelar")
            cancel_button.connect("clicked", lambda button: edit_note_window.close())

            edit_note_window.connect(
                "close-request",
                on_edit_window_close_request,
                title_entry,
                content_buffer,
                original_title,
                original_content,
                close_state,
                selected_tags,
                selected_note_tags
            )

            save_button.connect(
                "clicked", on_save_edit_clicked,
                title_entry, content_buffer,
                note, row, notes, notes_list,
                note_title_label, tags_label, content_label,
                edit_note_window, search_entry,
                close_state, selected_tags
            )

            shortcut_controller = Gtk.ShortcutController()

            save_shortcut = Gtk.Shortcut.new(
                Gtk.ShortcutTrigger.parse_string("<Control>s"),
                Gtk.CallbackAction.new(
                    lambda widget, args: (
                        on_save_edit_clicked(
                            None, title_entry,
                            content_buffer, note,
                            row, notes, notes_list,
                            note_title_label,
                            tags_label,
                            content_label,
                            edit_note_window,
                            search_entry, close_state,
                            selected_tags
                        ),
                        True
                    )[1]
                )
            )

            cancel_shortcut = Gtk.Shortcut.new(
                Gtk.ShortcutTrigger.parse_string("Escape"),
                Gtk.CallbackAction.new(
                    lambda widget, args: (
                        edit_note_window.close(),
                        True
                    )[1]
                )
            )

            shortcut_controller.add_shortcut(save_shortcut)
            shortcut_controller.add_shortcut(cancel_shortcut)

            buttons_box.append(cancel_button)
            buttons_box.append(save_button)
            edit_note_box.append(buttons_box)

            edit_note_window.add_controller(shortcut_controller)
            edit_note_window.present()


def on_new_note_clicked(button, notes, notes_list):
    new_note_window = Gtk.Window()

    new_note_window.set_title("Nova nota")
    new_note_window.set_default_size(700, 400)

    new_note_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)

    new_note_box.set_spacing(10)
    new_note_box.set_margin_start(12)
    new_note_box.set_margin_end(12)
    new_note_box.set_margin_top(12)
    new_note_box.set_margin_bottom(12)

    new_note_window.set_child(new_note_box)

    title_entry = Gtk.Entry()
    title_entry.set_placeholder_text("Título da nota...")

    tags_box = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL
    )

    tags_box.set_spacing(8)
    tags_box.set_halign(Gtk.Align.START)

    new_tag_entry = Gtk.Entry()
    new_tag_entry.set_placeholder_text("Nova tag...")

    add_tag_button = Gtk.Button(label="Adicionar tag")

    new_tag_box = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL
    )

    new_tag_box.set_spacing(8)
    new_tag_box.append(new_tag_entry)
    new_tag_box.append(add_tag_button)
    

    selected_tags = []

    for tag in get_tags():
        tag_check = Gtk.CheckButton(label=tag["name"])
        tags_box.append(tag_check)

        selected_tags.append({
            "id": tag["id"],
            "check": tag_check
        })
    
    add_tag_button.connect(
        "clicked",
        on_add_tag_clicked,
        new_tag_entry,
        tags_box,
        selected_tags
    )

    content_scrolled = Gtk.ScrolledWindow()

    save_button = Gtk.Button(label="Guardar")

    buttons_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)

    buttons_box.set_spacing(8)
    buttons_box.set_halign(Gtk.Align.END)

    cancel_button = Gtk.Button(label="Cancelar")
    cancel_button.connect("clicked", lambda button: new_note_window.close())

    content_textview = Gtk.TextView()
    content_textview.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)

    content_scrolled.set_child(content_textview)
    content_scrolled.set_vexpand(True)

    content_buffer = content_textview.get_buffer()

    save_button.connect(
        "clicked", on_save_note_clicked,
        title_entry, content_buffer,
        notes, notes_list, new_note_window,
        selected_tags
    )

    shortcut_controller = Gtk.ShortcutController()

    save_shortcut = Gtk.Shortcut.new(
        Gtk.ShortcutTrigger.parse_string("<Control>s"),
        Gtk.CallbackAction.new(
            lambda widget, args: (
                on_save_note_clicked(
                    None,
                    title_entry,
                    content_buffer,
                    notes,
                    notes_list,
                    new_note_window,
                    selected_tags
                ),
                True
            )[1]
        )
    )

    cancel_shortcut = Gtk.Shortcut.new(
        Gtk.ShortcutTrigger.parse_string("Escape"),
        Gtk.CallbackAction.new(
            lambda widget, args: (
                new_note_window.close(),
                True
            )[1]
        )
    )

    shortcut_controller.add_shortcut(save_shortcut)
    shortcut_controller.add_shortcut(cancel_shortcut)


    new_note_box.append(title_entry)
    new_note_box.append(tags_box)
    new_note_box.append(new_tag_box)
    new_note_box.append(content_scrolled)
    buttons_box.append(save_button)
    buttons_box.append(cancel_button)

    new_note_box.append(buttons_box)

    new_note_window.add_controller(shortcut_controller)
    new_note_window.present()


def on_note_selected(
    list_box, row, notes,
    content_label,
    note_title_label,
    tags_label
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
            
            update_note_content(content_label, note["content"])
    else:
        note_title_label.set_text("")
        tags_label.set_visible(False)
        update_note_content(content_label, "")


def on_search_changed(search_entry, notes, notes_list):
    search_term = search_entry.get_text()
    search_results, status = search_notes(search_term)

    if status == "empty":
        refresh_notes_list(notes, notes_list)

    elif status == "ok":
        populate_notes_list(notes, notes_list, search_results)

    else:
        populate_notes_list(notes, notes_list, [])


def on_activate(app):
    init_db()
    notes = get_notes()
    window = Gtk.ApplicationWindow(application=app)

    window.set_title("My Notes")
    window.set_default_size(800, 600)

    main_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL,
        spacing=10
    )

    header_box = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=10
    )

    header_box.set_margin_start(10)
    header_box.set_margin_end(10)
    header_box.set_margin_top(10)
    header_box.set_margin_bottom(10)

    title_label = Gtk.Label(label="My Notes")

    new_note_button = Gtk.Button(label="Nova nota")
    manage_tags_button = Gtk.Button(label="Gerir tags")
    edit_note_button = Gtk.Button(label="Editar")
    delete_note_button = Gtk.Button(label="Eliminar")

    search_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL
    )

    search_box.set_spacing(12)
    search_box.set_margin_top(6)
    search_box.set_margin_bottom(6)


    search_entry = Gtk.SearchEntry()
    search_entry.set_placeholder_text("Pesquisar notas...")
    search_entry.set_width_chars(30)
    search_entry.set_max_width_chars(100)
    search_entry.set_halign(Gtk.Align.CENTER)
    search_entry.set_hexpand(True)

    search_help_label = Gtk.Label(
        label="Pesquise pelo título ou por palavras- chave (ex.: #Linux #Flatpak)."
    )

    search_box.append(search_entry)
    search_box.append(search_help_label)

    header_box.append(title_label)
    header_box.append(search_box)
    header_box.append(manage_tags_button)
    header_box.append(new_note_button)
    header_box.append(edit_note_button)
    header_box.append(delete_note_button)

    body_box = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=10
    )

    body_box.set_vexpand(True)

    notes_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL
    )


    notes_box.set_margin_start(12)
    notes_box.set_margin_end(12)
    notes_box.set_margin_top(12)
    notes_box.set_margin_bottom(12)
    notes_box.set_spacing(10)
    notes_box.set_spacing(10)

    notes_frame = Gtk.Frame()
    notes_frame.set_child(notes_box)
    notes_frame.set_size_request(240, -1)

    content_box = Gtk.Box(
        orientation=Gtk.Orientation.VERTICAL
    )

    content_box.set_margin_start(10)
    content_box.set_margin_end(10)
    content_box.set_margin_top(10)
    content_box.set_margin_bottom(10)


    content_frame = Gtk.Frame()
    content_frame.set_child(content_box)
    content_frame.set_hexpand(True)

    notes_label = Gtk.Label(label="Lista de notas")
    notes_label.set_margin_bottom(12)
    notes_label.set_xalign(0)
    notes_box.append(notes_label)

    note_title_label = Gtk.Label()
    note_title_label.set_markup(
        "<span size='large' weight='bold'>Título da nota</span>"
    )
    note_title_label.set_xalign(0)
    note_title_label.set_margin_bottom(12)

    content_manager = WebKit.UserContentManager()

    content_manager.register_script_message_handler("copy_code")
    content_manager.connect(
        "script-message-received::copy_code",
        on_copy_code
    )

    content_view = WebKit.WebView(user_content_manager=content_manager)
    content_view.connect("decide-policy", on_decide_policy)
    content_view.set_hexpand(True)
    content_view.set_vexpand(True)
    content_view.load_html("<p>Conteúdo da nota</p>", None)

    note_header_box = Gtk.Box(
        orientation=Gtk.Orientation.HORIZONTAL,
        spacing=10
    )

    note_header_box.set_hexpand(True)

    export_pdf_button = Gtk.Button(label="Exportar PDF")
    export_pdf_button.set_margin_bottom(10)

    note_header_box.append(note_title_label)
    note_header_box.append(export_pdf_button)
    
    tags_label = Gtk.Label()
    tags_label.set_xalign(0)
    tags_label.set_halign(Gtk.Align.START)
    tags_label.set_visible(False)

    content_box.append(note_header_box)
    content_box.append(tags_label)
    content_box.append(content_view)


    notes_list = Gtk.ListBox()
    notes_list.connect(
        "row-selected", on_note_selected,
        notes, content_view, note_title_label,
        tags_label
    )


    search_entry.connect(
        "search-changed", on_search_changed,
        notes, notes_list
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
        content_view
    )
    
    
    manage_tags_button.connect(
        "clicked",
        on_manage_tags_clicked,
        tags_label,
        notes_list,
        notes
    )

    export_pdf_button.connect(
        "clicked", on_export_pdf_clicked,
        notes_list, notes, window, content_view
    )


    for note in notes:

        row = Gtk.ListBoxRow()
        note_label = Gtk.Label(label=note["title"])
        note_label.set_xalign(0)
        row.set_child(note_label)
        notes_list.append(row)

    first_row = notes_list.get_row_at_index(0)
    notes_list.select_row(first_row)

    notes_box.append(notes_list)
    notes_frame.set_child(notes_box)


    body_box.append(notes_frame)
    body_box.append(content_frame)

    main_box.append(header_box)
    main_box.append(body_box)
    window.set_child(main_box)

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

    edit_shortcut =  Gtk.Shortcut.new(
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
                    content_view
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

    window.present()
