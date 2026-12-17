"""
Скрипт восстановления БД фитнес-клуба из резервной копии.
Задание 3: pg_restore на чистом экземпляре СУБД.
"""
import os
import subprocess
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

PG_BIN = r"C:\Program Files\PostgreSQL\16\bin"
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")

# Для восстановления используем суперпользователя postgres, а не fitness_app
RESTORE_USER = os.getenv("RESTORE_USER", "postgres")
RESTORE_PASSWORD = os.getenv("RESTORE_PASSWORD", "postgres123")

BACKUP_DIR = Path("backups")


def restore_backup(dump_file: Path, target_db: str):
    env = os.environ.copy()
    env["PGPASSWORD"] = RESTORE_PASSWORD

    cmd = [
        os.path.join(PG_BIN, "pg_restore.exe"),
        "-v",
        "-h", DB_HOST,
        "-p", DB_PORT,
        "-U", RESTORE_USER,
        "-d", target_db,
        "--clean",
        "--if-exists",
        "--no-owner",      # не пытаться менять владельца объектов
        "--no-privileges", # не выдавать права заново
        str(dump_file),
    ]

    try:
        subprocess.run(cmd, env=env, check=True)
        print(f"Восстановление выполнено: {dump_file} → {target_db}")
    except subprocess.CalledProcessError as e:
        print(f"ОШИБКА pg_restore: {e}")
        sys.exit(1)


if __name__ == "__main__":
    dump = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    target = sys.argv[2] if len(sys.argv) > 2 else None

    if not target:
        print("Укажите целевую БД: python restore.py <dump> <target_db>")
        sys.exit(1)

    if not dump:
        files = sorted(BACKUP_DIR.glob("fitness_club_*.dump"), key=lambda f: f.stat().st_mtime)
        if not files:
            print("Нет файлов для восстановления")
            sys.exit(1)
        dump = files[-1]

    restore_backup(dump, target)