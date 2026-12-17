import os
from datetime import datetime
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from passlib.context import CryptContext

load_dotenv()

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

DATABASE_URL = (
    f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        return False


def authenticate_user(username: str, password: str):
    db = SessionLocal()
    try:
        result = db.execute(
            text("""SELECT id, username, password_hash, role, full_name, email, is_active
                    FROM app_user WHERE username = :username"""),
            {'username': username}
        )
        user = result.fetchone()

        if not user:
            return None

        if not user.is_active:
            return {'error': 'Учетная запись заблокирована администратором'}

        if not verify_password(password, user.password_hash):
            return None

        db.execute(
            text("UPDATE app_user SET last_login_at = :now WHERE id = :id"),
            {'now': datetime.now(), 'id': user.id}
        )
        db.commit()

        return {
            'id': user.id,
            'username': user.username,
            'role': user.role,
            'full_name': user.full_name,
            'email': user.email
        }
    except Exception as e:
        print(f"Ошибка аутентификации: {e}")
        return None
    finally:
        db.close()


def change_password(user_id: int, old_password: str, new_password: str) -> bool:
    if len(new_password) < 8:
        return False

    db = SessionLocal()
    try:
        result = db.execute(
            text("SELECT password_hash FROM app_user WHERE id = :id"),
            {'id': user_id}
        )
        user = result.fetchone()

        if not user:
            return False

        if not verify_password(old_password, user.password_hash):
            return False

        new_hash = hash_password(new_password)
        db.execute(
            text("UPDATE app_user SET password_hash = :hash WHERE id = :id"),
            {'hash': new_hash, 'id': user_id}
        )
        db.commit()
        return True
    except Exception as e:
        print(f"Ошибка смены пароля: {e}")
        return False
    finally:
        db.close()


def block_user(user_id: int) -> bool:
    db = SessionLocal()
    try:
        db.execute(
            text("UPDATE app_user SET is_active = FALSE WHERE id = :id"),
            {'id': user_id}
        )
        db.commit()
        return True
    except Exception:
        return False
    finally:
        db.close()


def unblock_user(user_id: int) -> bool:
    db = SessionLocal()
    try:
        db.execute(
            text("UPDATE app_user SET is_active = TRUE WHERE id = :id"),
            {'id': user_id}
        )
        db.commit()
        return True
    except Exception:
        return False
    finally:
        db.close()


def get_all_users():
    db = SessionLocal()
    try:
        result = db.execute(
            text("""SELECT id, username, role, full_name, email, is_active,
                           created_at, last_login_at
                    FROM app_user ORDER BY id""")
        )
        return [
            {
                'id': row[0], 'username': row[1], 'role': row[2],
                'full_name': row[3], 'email': row[4], 'is_active': row[5],
                'created_at': row[6], 'last_login_at': row[7]
            }
            for row in result.fetchall()
        ]
    finally:
        db.close()


def get_session():
    return SessionLocal()


# Ролевая модель доступа 
ROLE_PERMISSIONS = {
    'Администратор': {
        'clients': ['create', 'read', 'update', 'delete'],
        'subscriptions': ['create', 'read', 'update', 'delete'],
        'trainers': ['create', 'read', 'update', 'delete'],
        'classes': ['create', 'read', 'update', 'delete'],
        'payments': ['create', 'read'],
        'visits': ['read'],
        'reports': ['read'],
        'users': ['create', 'read', 'update', 'delete'],
        'backup': ['create', 'restore'],
    },
    'Менеджер': {
        'clients': ['create', 'read', 'update'],
        'subscriptions': ['create', 'read', 'update'],
        'trainers': ['read'],
        'classes': ['read', 'update'],
        'payments': ['create', 'read'],
        'visits': ['read'],
        'reports': ['read'],
        'users': [],
        'backup': [],
    },
    'Тренер': {
        'clients': ['read'],
        'subscriptions': ['read'],
        'trainers': ['read'],
        'classes': ['read'],
        'payments': [],
        'visits': ['create', 'read'],
        'reports': ['read'],
        'users': [],
        'backup': [],
    },
    'Клиент': {
        'clients': ['read'],
        'subscriptions': ['read'],
        'trainers': ['read'],
        'classes': ['read', 'create'],
        'payments': ['read'],
        'visits': ['read'],
        'reports': [],
        'users': [],
        'backup': [],
    },
}


def check_permission(role: str, resource: str, action: str) -> bool:
    if role not in ROLE_PERMISSIONS:
        return False
    return action in ROLE_PERMISSIONS[role].get(resource, [])