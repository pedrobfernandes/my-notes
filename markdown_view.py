import gi
gi.require_version("Gtk", "4.0")
gi.require_version("WebKit", "6.0")

from gi.repository import Gtk, WebKit, Gio, GLib, Gdk

from pathlib import Path
from markdown_utils import render_markdown

BASE_DIR = Path(__file__).resolve().parent
CSS_PATH = BASE_DIR / "markdown.css"


def update_note_content(content_view, content):
    html_content = render_markdown(content)

    html = f"""
    <!DOCTYPE html>
    <html lang="pt">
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
