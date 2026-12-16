import gi
gi.require_version("WebKit", "6.0")
from gi.repository import WebKit

from html import escape
from pathlib import Path

from notes import get_note

from markdown_utils import render_markdown
from markdown_view import update_note_content

BASE_DIR = Path(__file__).resolve().parent
PDF_CSS_PATH = BASE_DIR / "pdf.css"

pdf_print_operation = None
pdf_load_handler_id = None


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


def on_pdf_print_finished(operation, web_view, content):
    global pdf_print_operation

    update_note_content(web_view, content)

    pdf_print_operation = None


def on_pdf_print_failed(operation, error):
    print(f"Erro ao gerar PDF: {error.message}")



def on_export_pdf_clicked(button, app_state, window):
    notes_list = app_state["notes_list"]
    visible_notes = app_state["visible_notes"]
    content_view = app_state["content_view"]

    row = notes_list.get_selected_row()

    if row is not None:
        index = row.get_index()
        note_id = visible_notes[index]["id"]

        note = get_note(note_id)

        if note is not None:
            title = note["title"]
            content = note["content"]
        else:
            return
    else:
        return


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
