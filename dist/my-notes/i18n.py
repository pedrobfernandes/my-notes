import os


I18N_PT = {
    "APP_TITLE": "My Notes",

    # Diálogos
    "DIALOG_CONFIRMATION": "Confirmação",
    "DIALOG_INFORMATION": "Informação",
    "BTN_OK": "OK",

    # Cabeçalho
    "BTN_NEW": "Nova",
    "BTN_MANAGE_TAGS": "Gerir tags",
    "BTN_EDIT": "Editar",
    "BTN_DELETE": "Eliminar",
    "BTN_BACKUP": "Backup",
    "BTN_RESTORE": "Restaurar",
    "BTN_DELETE_ALL": "Eliminar tudo",
    "BTN_MORE_ACTIONS": "Mais ações",
    "BTN_FILTER": "Filtrar",
    "FILTER_BY_TAGS": "Filtrar por tags",

    # Pesquisa
    "SEARCH_PLACEHOLDER": "Pesquisar notas...",
    "SEARCH_HELP": "Pesquise pelo título",

    # Painéis
    "NOTES_LIST_TITLE": "Lista de notas",
    "NOTE_TITLE_PLACEHOLDER": "Título da nota...",

    # Ações da nota
    "TOOLTIP_FAVORITE": "Marcar como favorita",
    "BTN_EXPORT_PDF": "Exportar PDF",
    "TOOLTIP_DARK_THEME": "Mudar para tema escuro",

    # Janelas de notas
    "BTN_SAVE": "Guardar",
    "BTN_CANCEL": "Cancelar",
    "NEW_TAG_PLACEHOLDER": "Nova tag...",
    "BTN_ADD_TAG": "Adicionar tag",
    "BTN_PREVIEW": "Pré-visualizar",
    "BTN_MARKDOWN_HELP": "Ajuda Markdown",
    "WINDOW_NEW_NOTE": "Nova nota",
    "WINDOW_EDIT_NOTE": "Editar nota",
    "BTN_SAVE_CHANGES": "Guardar alterações",
    
     # Validação
    "ERROR_REQUIRED_TITLE": "Título obrigatório",
    "ERROR_TITLE_MESSAGE": "Tem que indicar um título para a nota.",
    
    
    # Confirmação de edição
    "CONFIRM_DISCARD_CHANGES": "Descartar alterações?",
    "CONFIRM_DISCARD_DETAIL": (
        "Existem alterações que ainda não foram guardadas. "
        "Pretende descartá-las?"
    ),
    "BTN_CONTINUE_EDITING": "Continuar a editar",
    "BTN_DISCARD_CHANGES": "Descartar alterações",
    
    # Gestão de tags
    "WINDOW_MANAGE_TAGS": "Gerir tags",
    "CONFIRM_DELETE_TAG": "Eliminar tag?",
    "CONFIRM_DELETE_TAG_DETAIL": (
        "A tag #{name} será removida de todas as notas associadas."
    ),
    
    # Backup e restauro
    "ERROR_CREATE_BACKUP": "Erro ao criar backup",
    "BACKUP_CREATE_FAILED": (
        "Não foi possível guardar o backup."
        " Verifique as permissões da pasta de destino."
    ),
    "BACKUP_CREATED": "Backup criado",
    "BACKUP_CREATE_SUCCESS": "O backup foi criado com sucesso.",
    "BACKUP_RESTORED": "Backup restaurado",
    "BACKUP_RESTORE_SUCCESS": "Os dados foram restaurados com sucesso.",
    "ERROR_RESTORE_BACKUP": "Erro ao restaurar backup",
    "BACKUP_RESTORE_FAILED": (
        "Não foi possível restaurar o backup. Verifique se"
        " o ficheiro é válido e se tem permissões de acesso."
    ),
    "CONFIRM_RESTORE_BACKUP": "Restaurar backup?",
    "CONFIRM_RESTORE_DETAIL": (
        "Os dados atuais serão substituídos pelos dados do backup."
        " Será criada automaticamente uma cópia de segurança dos dados atuais."
    ),
    "FILE_SAVE_BACKUP": "Guardar backup",
    "FILE_SELECT_BACKUP": "Selecionar backup",
    "BTN_OPEN": "Abrir",
    
    # Lista de notas
    "TOOLTIP_LIGHT_THEME": "Mudar para tema claro",
    "CONFIRM_DELETE_NOTE": "Eliminar nota?",
    "CONFIRM_DELETE_NOTE_DETAIL": (
        "Tem a certeza que pretende eliminar esta nota?"
    ),
    "CONFIRM_DELETE_ALL": "Eliminar tudo?",
    "CONFIRM_DELETE_ALL_DETAIL": (
        "Tem a certeza de que pretende eliminar todas as notas e tags?"
        " Esta ação não pode ser desfeita."
    ),
}


I18N_EN = {
    "APP_TITLE": "My Notes",

    # Dialogs
    "DIALOG_CONFIRMATION": "Confirmation",
    "DIALOG_INFORMATION": "Information",
    "BTN_OK": "OK",

    # Header
    "BTN_NEW": "New",
    "BTN_MANAGE_TAGS": "Manage tags",
    "BTN_EDIT": "Edit",
    "BTN_DELETE": "Delete",
    "BTN_BACKUP": "Backup",
    "BTN_RESTORE": "Restore",
    "BTN_DELETE_ALL": "Delete all",
    "BTN_MORE_ACTIONS": "More actions",
    "BTN_FILTER": "Filter",
    "FILTER_BY_TAGS": "Filter by tags",

    # Search
    "SEARCH_PLACEHOLDER": "Search notes...",
    "SEARCH_HELP": "Search by title",

    # Panels
    "NOTES_LIST_TITLE": "Notes list",
    "NOTE_TITLE_PLACEHOLDER": "Note title...",

    # Note actions
    "TOOLTIP_FAVORITE": "Mark as favorite",
    "BTN_EXPORT_PDF": "Export PDF",
    "TOOLTIP_DARK_THEME": "Switch to dark theme",

    # Note windows
    "BTN_SAVE": "Save",
    "BTN_CANCEL": "Cancel",
    "NEW_TAG_PLACEHOLDER": "New tag...",
    "BTN_ADD_TAG": "Add tag",
    "BTN_PREVIEW": "Preview",
    "BTN_MARKDOWN_HELP": "Markdown help",
    "WINDOW_NEW_NOTE": "New note",
    "WINDOW_EDIT_NOTE": "Edit note",
    "BTN_SAVE_CHANGES": "Save changes",
    
     # Validation
    "ERROR_REQUIRED_TITLE": "Title required",
    "ERROR_TITLE_MESSAGE": "You must enter a title for the note.",

    # Edit confirmation
    "CONFIRM_DISCARD_CHANGES": "Discard changes?",
    "CONFIRM_DISCARD_DETAIL": (
        "There are unsaved changes. "
        "Do you want to discard them?"
    ),
    "BTN_CONTINUE_EDITING": "Continue editing",
    "BTN_DISCARD_CHANGES": "Discard changes",
    
     # Tag management
    "WINDOW_MANAGE_TAGS": "Manage tags",
    "CONFIRM_DELETE_TAG": "Delete tag?",
    "CONFIRM_DELETE_TAG_DETAIL": (
        "The tag #{name} will be removed from all associated notes."
    ),
    
    # Backup and restore
    "ERROR_CREATE_BACKUP": "Error creating backup",
    "BACKUP_CREATE_FAILED": (
        "Could not save the backup."
        " Check the permissions of the destination folder."
    ),
    "BACKUP_CREATED": "Backup created",
    "BACKUP_CREATE_SUCCESS": "The backup was created successfully.",
    "BACKUP_RESTORED": "Backup restored",
    "BACKUP_RESTORE_SUCCESS": "The data was restored successfully.",
    "ERROR_RESTORE_BACKUP": "Error restoring backup",
    "BACKUP_RESTORE_FAILED": (
        "Could not restore the backup. Check whether"
        " the file is valid and you have permission to access it."
    ),
    "CONFIRM_RESTORE_BACKUP": "Restore backup?",
    "CONFIRM_RESTORE_DETAIL": (
        "The current data will be replaced with the backup data."
        " A backup of the current data will be created automatically."
    ),
    "FILE_SAVE_BACKUP": "Save backup",
    "FILE_SELECT_BACKUP": "Select backup",
    "BTN_OPEN": "Open",
    
    # Notes list
    "TOOLTIP_LIGHT_THEME": "Switch to light theme",
    "CONFIRM_DELETE_NOTE": "Delete note?",
    "CONFIRM_DELETE_NOTE_DETAIL": (
        "Are you sure you want to delete this note?"
    ),
    "CONFIRM_DELETE_ALL": "Delete all?",
    "CONFIRM_DELETE_ALL_DETAIL": (
        "Are you sure you want to delete all notes and tags?"
        " This action cannot be undone."
    ),
    
    
}


LANGUAGE = os.environ.get("LANG", "en").split("_")[0]

if LANGUAGE == "pt":
    TRANSLATIONS = I18N_PT
else:
    TRANSLATIONS = I18N_EN


def t(key):
    return TRANSLATIONS[key]
