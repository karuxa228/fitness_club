"""
Импорт клиентов из CSV или JSON.
Задание 4: проверка структуры, транзакция с откатом, протокол загрузки.
"""
import csv
import json
import os
import sys
from datetime import datetime, date
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = (
    f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

REQUIRED_FIELDS = ['last_name', 'first_name', 'birth_date', 'phone']


def validate_record(record: dict) -> tuple[bool, str]:
    """Проверяет запись. Возвращает (валидна ли, причина отклонения)."""
    for field in REQUIRED_FIELDS:
        if not record.get(field):
            return False, f"Отсутствует обязательное поле: {field}"

    # Проверка даты
    try:
        datetime.strptime(str(record['birth_date']), '%Y-%m-%d')
    except (ValueError, TypeError):
        return False, f"Некорректная дата рождения: {record.get('birth_date')}"

    # Проверка телефона 
    phone = str(record['phone']).strip()
    if len(phone) < 10:
        return False, f"Некорректный телефон: {phone}"

    return True, ""


def load_csv(filepath: Path) -> list[dict]:
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        return list(reader)


def load_json(filepath: Path) -> list[dict]:
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
        if isinstance(data, dict):
            return [data]
        return data


def import_clients(filepath: Path):
    """Импортирует клиентов из CSV или JSON."""
    if not filepath.exists():
        print(f"Файл не найден: {filepath}")
        return

    if filepath.suffix.lower() == '.csv':
        records = load_csv(filepath)
    elif filepath.suffix.lower() == '.json':
        records = load_json(filepath)
    else:
        print("Поддерживаются только CSV и JSON")
        return

    db = SessionLocal()
    accepted = 0
    rejected = []
    log_lines = []

    try:
        for i, rec in enumerate(records, start=1):
            valid, reason = validate_record(rec)
            if not valid:
                rejected.append({'row': i, 'data': rec, 'reason': reason})
                log_lines.append(f"Строка {i}: ОТКЛОНЕНО — {reason} | {rec}")
                continue

            try:
                db.execute(
                    text("""INSERT INTO client (last_name, first_name, middle_name,
                                               birth_date, phone, email, reg_date)
                            VALUES (:last_name, :first_name, :middle_name,
                                    :birth_date, :phone, :email, :reg_date)"""),
                    {
                        'last_name': rec['last_name'].strip(),
                        'first_name': rec['first_name'].strip(),
                        'middle_name': (rec.get('middle_name') or '').strip() or None,
                        'birth_date': rec['birth_date'],
                        'phone': str(rec['phone']).strip(),
                        'email': (rec.get('email') or '').strip() or None,
                        'reg_date': date.today()
                    }
                )
                accepted += 1
                log_lines.append(f"Строка {i}: ПРИНЯТО — {rec.get('last_name')} {rec.get('first_name')}")
            except Exception as e:
                db.rollback()
                rejected.append({'row': i, 'data': rec, 'reason': str(e)})
                log_lines.append(f"Строка {i}: ОТКЛОНЕНО (ошибка БД) — {e}")

        db.commit()
        print(f"Импорт завершён. Принято: {accepted}, отклонено: {len(rejected)}")
    except Exception as e:
        db.rollback()
        print(f"Ошибка импорта: {e}")
    finally:
        db.close()

    # Протокол загрузки
    log_path = Path("backups") / f"import_log_{datetime.now():%Y%m%d_%H%M%S}.txt"
    log_path.parent.mkdir(exist_ok=True)
    with open(log_path, 'w', encoding='utf-8') as f:
        f.write(f"Протокол импорта от {datetime.now():%Y-%m-%d %H:%M:%S}\n")
        f.write(f"Файл: {filepath}\n")
        f.write(f"Принято: {accepted}, отклонено: {len(rejected)}\n\n")
        f.write("\n".join(log_lines))
    print(f"Протокол: {log_path}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python import_data.py <файл.csv|файл.json>")
        sys.exit(1)
    import_clients(Path(sys.argv[1]))