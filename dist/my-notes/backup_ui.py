from gi.repository import Gtk, GLib
import app_state as state
from backup import create_backup, restore_backup
from ui_components import show_confirmation_dialog, show_info_dialog
from tag_filter import populate_tag_filters
import window
from i18n import t


def show_backup_alert(window, message, detail):
    show_info_dialog(window, message, detail)


def on_backup_file_selected(file_dialog, response, window):
    file_dialog.destroy()
    if response == Gtk.ResponseType.ACCEPT:
        file = file_dialog.get_file()
        
        backup_path = file.get_path()

        try:
            create_backup(backup_path)

        except Exception as error:
            show_backup_alert(
                window,
                t("ERROR_CREATE_BACKUP"),
                t("BACKUP_CREATE_FAILED")
            )
            return

        show_backup_alert(
            window,
            t("BACKUP_CREATED"),
            t("BACKUP_CREATE_SUCCESS")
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
                t("BACKUP_RESTORED"),
                t("BACKUP_RESTORE_SUCCESS")
            )
        else:
            show_backup_alert(
                window,
                t("ERROR_RESTORE_BACKUP"),
                t("BACKUP_RESTORE_FAILED")
            )




def on_restore_file_selected(file_dialog, response, user_data):
    file_dialog.destroy()
    if response == Gtk.ResponseType.ACCEPT:
        file = file_dialog.get_file()
        backup_path = file.get_path()
        

        show_confirmation_dialog(
            user_data[1],
            t("CONFIRM_RESTORE_BACKUP"),
            t("CONFIRM_RESTORE_DETAIL"),
            t("BTN_CANCEL"),
            t("BTN_RESTORE"),
            on_restore_confirmation,
            (*user_data, backup_path)
        )


def on_backup_clicked(button, window):
    file_dialog = Gtk.FileChooserDialog(
        title=t("FILE_SAVE_BACKUP"),
        transient_for=window,
        action=Gtk.FileChooserAction.SAVE
    )
    
    file_dialog.add_button(
        t("BTN_CANCEL"),
        Gtk.ResponseType.CANCEL
    ).add_css_class("file-dialog-button")
    
    file_dialog.add_button(
        t("BTN_SAVE"),
        Gtk.ResponseType.ACCEPT
    ).add_css_class("file-dialog-button")
    
    file_dialog.set_current_name("my-notes-backup.zip")
    
    file_dialog.connect(
        "response",
        on_backup_file_selected,
        window
    )
    
    file_dialog.present()


def on_restore_clicked(button, app_state, window):
    file_dialog = Gtk.FileChooserDialog(
        title=t("FILE_SELECT_BACKUP"),
        transient_for=window,
        action=Gtk.FileChooserAction.OPEN
    )

    file_dialog.add_button(
        t("BTN_CANCEL"),
        Gtk.ResponseType.CANCEL
    ).add_css_class("file-dialog-button")

    file_dialog.add_button(
        t("BTN_OPEN"),
        Gtk.ResponseType.ACCEPT
    ).add_css_class("file-dialog-button")

    file_dialog.connect(
        "response",
        on_restore_file_selected,
        (app_state, window)
    )
    
    file_dialog.present()
