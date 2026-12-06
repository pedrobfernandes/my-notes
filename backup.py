import sqlite3
import tempfile
import zipfile
from datetime import datetime

from pathlib import Path

from database import connect_db, DB_PATH


def create_backup(backup_path):
    backup_path = Path(backup_path)
    backup_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with tempfile.NamedTemporaryFile(
        dir=backup_path.parent,
        suffix=".tmp",
        delete=False

    ) as temp_zip_file:
        temp_zip_path = Path(temp_zip_file.name)


    with tempfile.TemporaryDirectory() as temp_dir:
        temp_db_path = Path(temp_dir) / "notes.db"

        source_connection = connect_db()
        backup_connection = sqlite3.connect(temp_db_path)

        try:
            source_connection.backup(backup_connection)

        finally:
            source_connection.close()
            backup_connection.close()

        try:
            with zipfile.ZipFile(
                temp_zip_path,
                "w",
                compression=zipfile.ZIP_DEFLATED

            ) as backup_zip:
                backup_zip.write(
                    temp_db_path,
                    arcname="notes.db"
                )

            temp_zip_path.replace(backup_path)

        finally:
            if temp_zip_path.exists():
                temp_zip_path.unlink()


def validate_backup(backup_path):
    try:
        backup_path = Path(backup_path)

        if not zipfile.is_zipfile(backup_path):
            return False

        with zipfile.ZipFile(backup_path, "r") as backup_zip:
            if backup_zip.namelist() != ["notes.db"]:
                return False

            with tempfile.TemporaryDirectory() as temp_dir:
                backup_zip.extract("notes.db", temp_dir)

                temp_db_path = Path(temp_dir) / "notes.db"

                connection = sqlite3.connect(temp_db_path)

                try:
                    result = connection.execute(
                        "PRAGMA integrity_check"
                    ).fetchone()

                    if result[0] != "ok":
                        return False

                    tables = {
                        row[0]
                        for row in connection.execute(
                            "SELECT name FROM sqlite_master WHERE type='table'"
                        ).fetchall()
                    }

                    required_tables = {"notes", "tags", "note_tags"}

                    if not required_tables.issubset(tables):
                        return False


                finally:
                    connection.close()

        return True

    except (zipfile.BadZipFile, sqlite3.Error, OSError, ValueError):
        return False


def restore_backup(backup_path):
    backup_path = Path(backup_path)

    if not validate_backup(backup_path):
        return False

    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        safety_backup_path = (
            DB_PATH.parent / "backups" /
            f"backup-before-restore-{timestamp}.zip"
        )

        create_backup(safety_backup_path)

        with tempfile.TemporaryDirectory() as temp_dir:
            with zipfile.ZipFile(backup_path, "r") as backup_zip:
                backup_zip.extract("notes.db", temp_dir)

            temp_db_path = Path(temp_dir) / "notes.db"

            source_connection = sqlite3.connect(temp_db_path)
            destination_connection = None

            try:
                destination_connection = connect_db()
                source_connection.backup(destination_connection)

            finally:
                source_connection.close()
                destination_connection.close()

        return True

    except Exception as error:
        print(f"Erro ao restaurar backup: {error}")
        return False
