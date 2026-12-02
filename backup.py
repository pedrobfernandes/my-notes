import sqlite3
import tempfile
import zipfile

from pathlib import Path

from database import connect_db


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
