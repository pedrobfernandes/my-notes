from gi.repository import Gtk, GLib
from backup import create_backup, restore_backup
from note_list import refresh_notes_list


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


def on_restore_confirmation(alert, result, user_data):
    try:
        response = alert.choose_finish(result)
    except GLib.Error:
        return
    
    if response == 1:
        window, notes, notes_list, backup_path = user_data
        
        try:
            success = restore_backup(backup_path)
        except Exception as error:
            print(f"Erro ao restaurar backup: {error}")
            success = False
        
        if success:
            refresh_notes_list(notes, notes_list)
            
            show_backup_alert(
                window,
                "Backup restaurado",
                "Os dados foram restaurados com sucesso."
            )
        else:
            show_backup_alert(
                window,
                "Erro ao restaurar backup",
                "Não foi possível restaurar o backup. Verifique se"
                " o ficheiro é válido e se tem permissões de acesso."
            )
            
        


def on_restore_file_selected(file_dialog, result, user_data):
    try:
        file = file_dialog.open_finish(result)
    except GLib.Error:
        return
    
    backup_path = file.get_path()
    
    alert = Gtk.AlertDialog(
        message="Restaurar backup?",
        detail="Os dados atuais serão substituídos pelos dados do backup."
        " Será criada automaticamente uma cópia de segurança dos dados atuais.",
        buttons=["Cancelar", "Restaurar"],
        cancel_button=0, default_button=1
    )
    
    alert.choose(
        user_data[0],
        None,
        on_restore_confirmation,
        (*user_data, backup_path)
    )
    


def on_backup_clicked(button, window):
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


def on_restore_clicked(button, window, notes, notes_list):
    file_dialog = Gtk.FileDialog(title="Selecionar backup")
    
    file_dialog.open(
        window,
        None,
        on_restore_file_selected,
        (window, notes, notes_list)
    )
