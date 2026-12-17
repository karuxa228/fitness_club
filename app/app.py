import streamlit as st
import pandas as pd
from sqlalchemy import text
from datetime import datetime
from reports import (
    report_visits_by_weekday,
    report_class_fill,
    report_trainer_load,
    report_renewal_share,
    report_revenue_by_type,
    export_csv,
    export_pdf,
)
from auth import (
    authenticate_user, change_password, get_all_users,
    block_user, unblock_user, get_session, check_permission
)

st.set_page_config(page_title="Фитнес-клуб Атлант", page_icon="💪", layout="wide")

if 'user' not in st.session_state:
    st.session_state.user = None


def login_page():
    st.title("Фитнес-клуб Атлант")
    st.markdown("### Вход в систему")

    with st.form("login_form"):
        username = st.text_input("Логин")
        password = st.text_input("Пароль", type="password")
        submit = st.form_submit_button("Войти", use_container_width=True)

        if submit:
            if not username or not password:
                st.error("Заполните все поля")
            else:
                user = authenticate_user(username, password)
                if user is None:
                    st.error("Неверный логин или пароль")
                elif 'error' in user:
                    st.error(user['error'])
                else:
                    st.session_state.user = user
                    st.rerun()

    st.markdown("---")
    st.caption("Демо-доступ: admin / Admin@2024!, manager / Manager@2024!, "
               "trainer / Trainer@2024!, client / Client@2024!")


def clients_page():
    st.title("Клиенты клуба")

    db = get_session()
    try:
        query = text("""
            SELECT c.id, c.last_name, c.first_name, c.middle_name,
                   c.birth_date, c.phone, c.email, c.reg_date,
                   COUNT(v.id) as visits_count
            FROM client c
            LEFT JOIN visit v ON c.id = v.client_id
            GROUP BY c.id
            ORDER BY c.last_name
        """)
        result = db.execute(query)
        rows = result.fetchall()
        df = pd.DataFrame(rows, columns=['ID', 'Фамилия', 'Имя', 'Отчество',
                                          'Дата рождения', 'Телефон', 'Email',
                                          'Дата регистрации', 'Посещений'])

        # Поиск и фильтрация 
        search = st.text_input("Поиск по ФИО или телефону", "")
        if search:
            mask = df['Фамилия'].str.contains(search, case=False, na=False) | \
                   df['Имя'].str.contains(search, case=False, na=False) | \
                   df['Телефон'].str.contains(search, case=False, na=False)
            df = df[mask]

        per_page = st.selectbox("Записей на странице", [10, 25, 50], index=1)
        total_pages = max(1, (len(df) + per_page - 1) // per_page)
        page = st.number_input("Страница", 1, total_pages, 1)
        start = (page - 1) * per_page
        st.dataframe(df.iloc[start:start + per_page], use_container_width=True)
        st.caption(f"Всего: {len(df)} записей | Страница {page} из {total_pages}")
    finally:
        db.close()


def subscriptions_page():
    st.title("Абонементы")

    db = get_session()
    try:
        query = text("""
            SELECT s.id, c.last_name, c.first_name, st.name as type_name,
                   s.start_date, s.end_date, s.status, p.amount
            FROM subscription s
            JOIN client c ON s.client_id = c.id
            JOIN subscription_type st ON s.type_id = st.id
            JOIN payment p ON s.payment_id = p.id
            ORDER BY s.end_date DESC
        """)
        result = db.execute(query)
        rows = result.fetchall()
        df = pd.DataFrame(rows, columns=['ID', 'Клиент', 'Имя', 'Тип',
                                          'Начало', 'Окончание', 'Статус', 'Сумма'])

        status_filter = st.selectbox("Фильтр по статусу",
                                      ['Все', 'Активен', 'Истек', 'Заморожен'])
        if status_filter != 'Все':
            df = df[df['Статус'] == status_filter]

        st.dataframe(df, use_container_width=True)
        st.caption(f"Всего: {len(df)} записей")
    finally:
        db.close()


def classes_page():
    st.title("Расписание занятий")

    db = get_session()
    try:
        query = text("""
            SELECT sc.id, d.name as direction, t.last_name as trainer,
                   h.name as hall, sc.start_time, sc.end_time, sc.max_seats,
                   COUNT(ce.id) as enrolled
            FROM scheduled_class sc
            JOIN direction d ON sc.direction_id = d.id
            JOIN trainer t ON sc.trainer_id = t.id
            JOIN hall h ON sc.hall_id = h.id
            LEFT JOIN class_enrollment ce ON sc.id = ce.class_id
            GROUP BY sc.id, d.name, t.last_name, h.name
            ORDER BY sc.start_time DESC
        """)
        result = db.execute(query)
        rows = result.fetchall()
        df = pd.DataFrame(rows, columns=['ID', 'Направление', 'Тренер', 'Зал',
                                          'Начало', 'Окончание', 'Мест', 'Записано'])
        st.dataframe(df, use_container_width=True)
        st.caption(f"Всего занятий: {len(df)}")
    finally:
        db.close()


from reports import (
    report_visits_by_weekday,
    report_class_fill,
    report_trainer_load,
    report_renewal_share,
    report_revenue_by_type,
    export_csv,
    export_pdf,
)


def reports_page():
    st.title("Отчёты")

    user = st.session_state.user
    db = get_session()
    try:
        # --- Параметры ---
        st.markdown("### Параметры отчётов")
        col1, col2 = st.columns(2)
        with col1:
            date_from = st.date_input("Дата начала периода", value=pd.to_datetime("2026-01-01").date())
        with col2:
            date_to = st.date_input("Дата окончания периода", value=pd.to_datetime("2026-12-31").date())

        # Справочник направлений для отчёта 2
        directions = db.execute(text("SELECT id, name FROM direction ORDER BY name")).fetchall()
        direction_options = [("Все", None)] + [(d[1], d[0]) for d in directions]
        direction_label = st.selectbox("Направление (для отчёта 2)", [d[0] for d in direction_options])
        direction_id = dict(direction_options)[direction_label]

        params_base = {
            "Период": f"{date_from.strftime('%d.%m.%Y')} — {date_to.strftime('%d.%m.%Y')}",
            "Направление": direction_label,
        }

        st.markdown("---")

        # --- Отчёт 1 ---
        st.subheader("Отчёт 1. Посещаемость по дням недели")
        df1 = report_visits_by_weekday(db, date_from, date_to)
        st.dataframe(df1, use_container_width=True)
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Выгрузить отчёт 1 в CSV", key="csv1"):
                path = export_csv(df1, "report1_visits.csv")
                st.success(f"Сохранено: {path}")
        with col2:
            if st.button("Выгрузить отчёт 1 в PDF", key="pdf1"):
                path = export_pdf(df1, "report1_visits.pdf",
                                  "Отчёт 1. Посещаемость по дням недели",
                                  params_base, user['full_name'])
                st.success(f"Сохранено: {path}")

        # --- Отчёт 2 ---
        st.subheader("Отчёт 2. Заполняемость групповых занятий")
        df2 = report_class_fill(db, date_from, date_to, direction_id)
        st.dataframe(df2, use_container_width=True)
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Выгрузить отчёт 2 в CSV", key="csv2"):
                path = export_csv(df2, "report2_fill.csv")
                st.success(f"Сохранено: {path}")
        with col2:
            if st.button("Выгрузить отчёт 2 в PDF", key="pdf2"):
                path = export_pdf(df2, "report2_fill.pdf",
                                  "Отчёт 2. Заполняемость групповых занятий",
                                  params_base, user['full_name'])
                st.success(f"Сохранено: {path}")

        # --- Отчёт 3 ---
        st.subheader("Отчёт 3. Нагрузка тренеров")
        df3 = report_trainer_load(db, date_from, date_to)
        st.dataframe(df3, use_container_width=True)
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Выгрузить отчёт 3 в CSV", key="csv3"):
                path = export_csv(df3, "report3_trainers.csv")
                st.success(f"Сохранено: {path}")
        with col2:
            if st.button("Выгрузить отчёт 3 в PDF", key="pdf3"):
                path = export_pdf(df3, "report3_trainers.pdf",
                                  "Отчёт 3. Нагрузка тренеров",
                                  params_base, user['full_name'])
                st.success(f"Сохранено: {path}")

        # --- Отчёт 4 ---
        st.subheader("Отчёт 4. Доля продлённых абонементов")
        df4 = report_renewal_share(db, date_from, date_to)
        st.dataframe(df4, use_container_width=True)
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Выгрузить отчёт 4 в CSV", key="csv4"):
                path = export_csv(df4, "report4_renewal.csv")
                st.success(f"Сохранено: {path}")
        with col2:
            if st.button("Выгрузить отчёт 4 в PDF", key="pdf4"):
                path = export_pdf(df4, "report4_renewal.pdf",
                                  "Отчёт 4. Доля продлённых абонементов",
                                  params_base, user['full_name'])
                st.success(f"Сохранено: {path}")

        # --- Отчёт 5 ---
        st.subheader("Отчёт 5. Выручка по типам абонементов за период")
        df5 = report_revenue_by_type(db, date_from, date_to)
        st.dataframe(df5, use_container_width=True)
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Выгрузить отчёт 5 в CSV", key="csv5"):
                path = export_csv(df5, "report5_revenue.csv")
                st.success(f"Сохранено: {path}")
        with col2:
            if st.button("Выгрузить отчёт 5 в PDF", key="pdf5"):
                path = export_pdf(df5, "report5_revenue.pdf",
                                  "Отчёт 5. Выручка по типам абонементов",
                                  params_base, user['full_name'])
                st.success(f"Сохранено: {path}")

    finally:
        db.close()

def admin_page():
    st.title("Администрирование")

    st.subheader("Пользователи системы")
    users = get_all_users()
    df = pd.DataFrame(users, columns=['ID', 'Логин', 'Роль', 'ФИО', 'Email',
                                       'Активен', 'Создан', 'Последний вход'])
    st.dataframe(df, use_container_width=True)

    st.subheader("Блокировка / разблокировка")
    user_id = st.number_input("ID пользователя", min_value=1, step=1)
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Заблокировать"):
            if block_user(int(user_id)):
                st.success(f"Пользователь {int(user_id)} заблокирован")
                st.rerun()
    with col2:
        if st.button("Разблокировать"):
            if unblock_user(int(user_id)):
                st.success(f"Пользователь {int(user_id)} разблокирован")
                st.rerun()

    st.subheader("Резервное копирование")
    if st.button("Создать резервную копию сейчас"):
        try:
            result = subprocess.run(
                ["python", "scripts/backup.py"],
                capture_output=True, text=True, timeout=120
            )
            if result.returncode == 0:
                st.success("Резервная копия создана. См. backups/backup.log")
            else:
                st.error(f"Ошибка: {result.stderr}")
        except Exception as e:
            st.error(f"Ошибка запуска: {e}")

def change_password_page():
    st.title("Смена пароля")

    with st.form("change_password_form"):
        old_password = st.text_input("Текущий пароль", type="password")
        new_password = st.text_input("Новый пароль (минимум 8 символов)", type="password")
        confirm_password = st.text_input("Подтвердите новый пароль", type="password")
        submit = st.form_submit_button("Сменить пароль", use_container_width=True)

        if submit:
            if new_password != confirm_password:
                st.error("Пароли не совпадают")
            elif len(new_password) < 8:
                st.error("Пароль должен содержать минимум 8 символов")
            else:
                if change_password(st.session_state.user['id'], old_password, new_password):
                    st.success("Пароль успешно изменён")
                else:
                    st.error("Неверный текущий пароль")


def main_page():
    user = st.session_state.user

    with st.sidebar:
        st.title("Фитнес-клуб Атлант")
        st.markdown(f"**{user['full_name']}**")
        st.markdown(f"*Роль: {user['role']}*")
        st.markdown("---")

        if check_permission(user['role'], 'clients', 'read'):
            if st.button("Клиенты", use_container_width=True):
                st.session_state.page = 'clients'
        if check_permission(user['role'], 'subscriptions', 'read'):
            if st.button("Абонементы", use_container_width=True):
                st.session_state.page = 'subscriptions'
        if check_permission(user['role'], 'classes', 'read'):
            if st.button("Расписание", use_container_width=True):
                st.session_state.page = 'classes'
        if check_permission(user['role'], 'reports', 'read'):
            if st.button("Отчёты", use_container_width=True):
                st.session_state.page = 'reports'
        if user['role'] == 'Администратор':
            if st.button("Администрирование", use_container_width=True):
                st.session_state.page = 'admin'

        st.markdown("---")
        if st.button("Сменить пароль", use_container_width=True):
            st.session_state.page = 'password'
        if st.button("Выйти", use_container_width=True):
            st.session_state.user = None
            st.rerun()

    if 'page' not in st.session_state:
        st.session_state.page = 'home'

    page = st.session_state.page
    if page == 'clients' and check_permission(user['role'], 'clients', 'read'):
        clients_page()
    elif page == 'subscriptions' and check_permission(user['role'], 'subscriptions', 'read'):
        subscriptions_page()
    elif page == 'classes' and check_permission(user['role'], 'classes', 'read'):
        classes_page()
    elif page == 'reports' and check_permission(user['role'], 'reports', 'read'):
        reports_page()
    elif page == 'admin' and user['role'] == 'Администратор':
        admin_page()
    elif page == 'password':
        change_password_page()
    else:
        st.title(f"Добро пожаловать, {user['full_name']}!")
        st.markdown("Выберите раздел в боковом меню слева.")

        # Краткая статистика
        db = get_session()
        try:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                result = db.execute(text("SELECT COUNT(*) FROM client"))
                st.metric("Клиентов", result.fetchone()[0])
            with col2:
                result = db.execute(text("SELECT COUNT(*) FROM subscription WHERE status = 'Активен'"))
                st.metric("Активных абонементов", result.fetchone()[0])
            with col3:
                result = db.execute(text("SELECT COUNT(*) FROM visit WHERE enter_time > NOW() - INTERVAL '30 days'"))
                st.metric("Посещений за 30 дней", result.fetchone()[0])
            with col4:
                result = db.execute(text("SELECT COUNT(*) FROM trainer"))
                st.metric("Тренеров", result.fetchone()[0])
        finally:
            db.close()


if st.session_state.user is None:
    login_page()
else:
    main_page()