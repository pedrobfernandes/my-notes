from gi.repository import Gtk, GLib
from backup import create_backup


def show_backup_alert(window, message, detail):
    alert =  Gtk.AlertDialog(message=message, detail=detail)
    alert.show(window)


def on_backup_file_selected(file_dialog, result, window):
    try:
        file = file_dialog.save_finish(result)
    
    except GLib.Error:
        return
    
    backup_path = file.get_path()
    
    try:
        create_backup(backup_path)
    
    except Exception as error:
        show_backup_alert(
            window,
            "Erro ao criar backup",
            "Não foi possível guardar o backup."
            " Verifique as permissões da pasta de destino"
        )
        return
    
    show_backup_alert(
        window,
        "Backup criado",
        "O backup foi criado com sucesso."
    )


def on_backup_clicked(buton, window):
    file_dialog = Gtk.FileDialog(
        title="Guardar backup",
        initial_name="my-notes-backup.zip"
    )

    file_dialog.save(
        window,
        None,
        on_backup_file_selected,
        window
    )
