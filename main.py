import gi

gi.require_version("Gtk", "4.0")

from gi.repository import Gtk

from window import on_activate


app = Gtk.Application(application_id="com.example.MyNotes")
app.connect("activate", on_activate)
app.run()
