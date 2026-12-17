
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from passlib.context import CryptContext

load_dotenv()

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

DEFAULT_USERS = [
    {'username': 'admin', 'password': 'Admin@2026!', 'role': 'Администратор',
     'full_name': 'Свиридова Карина Олеговна', 'email': 'sviridova@fitness.ru'},
    {'username': 'manager', 'password': 'Manager@2026!', 'role': 'Менеджер',
     'full_name': 'Петрова Мария Сергеевна', 'email': 'manager@fitness.ru'},
    {'username': 'trainer', 'password': 'Trainer@2026!', 'role': 'Тренер',
     'full_name': 'Сидоров Алексей Петрович', 'email': 'trainer@fitness.ru'},
    {'username': 'client', 'password': 'Client@2026!', 'role': 'Клиент',
     'full_name': 'Козлова Анна Владимировна', 'email': 'client@fitness.ru'},
]


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def create_users():
    db_url = (
        f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
        f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    )
    engine = create_engine(db_url)

    with engine.connect() as conn:
        for user in DEFAULT_USERS:
            result = conn.execute(
                text("SELECT id FROM app_user WHERE username = :username"),
                {'username': user['username']}
            )

            if result.fetchone():
                print(f"Пользователь {user['username']} уже существует")
                continue

            password_hash = hash_password(user['password'])

            conn.execute(
                text("""INSERT INTO app_user (username, password_hash, role, full_name, email)
                        VALUES (:username, :password_hash, :role, :full_name, :email)"""),
                {
                    'username': user['username'],
                    'password_hash': password_hash,
                    'role': user['role'],
                    'full_name': user['full_name'],
                    'email': user['email']
                }
            )
            conn.commit()
            print(f"Создан пользователь: {user['username']} ({user['role']})")

    print("\nПользователи созданы успешно")
    print("Учетные данные для входа:")
    for user in DEFAULT_USERS:
        print(f"  Логин: {user['username']}  Пароль: {user['password']}")


if __name__ == '__main__':
    create_users()