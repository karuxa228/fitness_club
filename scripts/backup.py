import os
import subprocess
import paramiko
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

PG_BIN = r"C:\Program Files\PostgreSQL\16\bin"
DB_NAME = os.getenv("DB_NAME", "fitness_club")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres123")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")

BACKUP_DIR = Path("backups")
BACKUP_DIR.mkdir(exist_ok=True)
LOG_FILE = BACKUP_DIR / "backup.log"

SFTP_HOST = os.getenv("SFTP_HOST")
SFTP_PORT = int(os.getenv("SFTP_PORT", "22"))
SFTP_USER = os.getenv("SFTP_USER")
SFTP_PASSWORD = os.getenv("SFTP_PASSWORD")
SFTP_DIR = os.getenv("SFTP_DIR", "/backups")

RETENTION_DAYS = 7


def log(message: str):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {message}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def make_backup() -> Path | None:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"fitness_club_{timestamp}.dump"
    filepath = BACKUP_DIR / filename

    env = os.environ.copy()
    env["PGPASSWORD"] = DB_PASSWORD

    cmd = [
        os.path.join(PG_BIN, "pg_dump.exe"),
        "-Fc",  
        "-v",
        "-h", DB_HOST,
        "-p", DB_PORT,
        "-U", DB_USER,
        "-d", DB_NAME,
        "-f", str(filepath),
    ]

    try:
        result = subprocess.run(cmd, env=env, capture_output=True, text=True, check=True)
        log(f"Бэкап создан: {filepath} ({filepath.stat().st_size} байт)")
        return filepath
    except subprocess.CalledProcessError as e:
        log(f"ОШИБКА pg_dump: {e.stderr}")
        return None


def rotate_backups():
    cutoff = datetime.now() - timedelta(days=RETENTION_DAYS)
    for f in BACKUP_DIR.glob("fitness_club_*.dump"):
        if datetime.fromtimestamp(f.stat().st_mtime) < cutoff:
            f.unlink()
            log(f"Ротация: удалён старый файл {f.name}")


def upload_sftp(filepath: Path) -> bool:
    if not SFTP_HOST:
        log("SFTP не настроен (SFTP_HOST пуст) — пропускаем отправку")
        return False

    try:
        transport = paramiko.Transport((SFTP_HOST, SFTP_PORT))
        transport.connect(username=SFTP_USER, password=SFTP_PASSWORD)
        sftp = paramiko.SFTPClient.from_transport(transport)

        remote_path = f"{SFTP_DIR.rstrip('/')}/{filepath.name}"
        sftp.put(str(filepath), remote_path)
        sftp.close()
        transport.close()

        log(f"Файл отправлен на SFTP: {remote_path}")
        return True
    except Exception as e:
        log(f"ОШИБКА SFTP: {e}")
        return False


def run_backup():
    log(" Начало резервного копирования ")
    filepath = make_backup()
    if filepath:
        rotate_backups()
        upload_sftp(filepath)
    else:
        log("Резервное копирование не выполнено")
    log("Конец резервного копирования ")


if __name__ == "__main__":
    run_backup()