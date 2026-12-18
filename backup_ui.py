from gi.repository import Gtk, GLib
import app_state as state
from backup import create_backup, restore_backup
from ui_components import show_confirmation_dialog, show_info_dialog
from tag_filter import populate_tag_filters
import window


def show_backup_alert(window, message, detail):
    show_info_dialog(window, message, detail)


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


def on_restore_confirmation(response, user_data):
    if response == 1:
        app_state, window, backup_path = user_data

        try:
            success = restore_backup(backup_path)
        except Exception as error:
            print(f"Erro ao restaurar backup: {error}")
            success = False

        if success:
            state.refresh_app_state(app_state)
            populate_tag_filters(
                app_state["tags_filter_box"],
                app_state
            )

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

    show_confirmation_dialog(
        user_data[1],
        "Restaurar backup?",
        "Os dados atuais serão substituídos pelos dados do backup."
        " Será criada automaticamente uma cópia de segurança dos dados atuais.",
        "Cancelar",
        "Restaurar",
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


def on_restore_clicked(button, app_state, window):
    file_dialog = Gtk.FileDialog(title="Selecionar backup")

    file_dialog.open(
        window,
        None,
        on_restore_file_selected,
        (app_state, window)
    )
