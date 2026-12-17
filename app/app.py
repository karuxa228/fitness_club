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


from models import Client, Visit
from sqlalchemy import func


from models import Client, Visit, ClientCard
from sqlalchemy import func
from datetime import date


def clients_page():
    st.title("Клиенты клуба")
    db = get_session()
    try:
        # --- Просмотр ---
        rows = db.query(
            Client,
            func.count(Visit.id).label('visits_count')
        ).outerjoin(Visit, Client.id == Visit.client_id).group_by(Client.id).order_by(Client.last_name).all()

        data = [{
            'ID': c.id,
            'Фамилия': c.last_name,
            'Имя': c.first_name,
            'Отчество': c.middle_name,
            'Дата рождения': c.birth_date,
            'Телефон': c.phone,
            'Email': c.email,
            'Дата регистрации': c.reg_date,
            'Посещений': visits_count
        } for c, visits_count in rows]
        df = pd.DataFrame(data)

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

        st.markdown("---")

        # --- Создание ---
        st.subheader("Добавить клиента")
        with st.form("add_client_form"):
            col1, col2, col3 = st.columns(3)
            with col1:
                last_name = st.text_input("Фамилия *")
            with col2:
                first_name = st.text_input("Имя *")
            with col3:
                middle_name = st.text_input("Отчество")
            col1, col2 = st.columns(2)
            with col1:
                birth_date = st.date_input("Дата рождения *", value=date(1990, 1, 1))
            with col2:
                phone = st.text_input("Телефон * (например +7 900 123-45-67)")
            email = st.text_input("Email")
            submit_add = st.form_submit_button("Добавить")

            if submit_add:
                if not last_name or not first_name or not phone:
                    st.error("Заполните обязательные поля: фамилия, имя, телефон")
                else:
                    try:
                        new_client = Client(
                            last_name=last_name,
                            first_name=first_name,
                            middle_name=middle_name or None,
                            birth_date=birth_date,
                            phone=phone,
                            email=email or None,
                            reg_date=date.today()
                        )
                        db.add(new_client)
                        db.commit()
                        st.success(f"Клиент {last_name} {first_name} добавлен")
                        st.rerun()
                    except Exception as e:
                        db.rollback()
                        st.error(f"Ошибка добавления: {e}")

        st.markdown("---")

        # --- Редактирование ---
        st.subheader("Редактировать клиента")
        client_ids = [c.id for c in db.query(Client).order_by(Client.id).all()]
        if client_ids:
            edit_id = st.selectbox("Выберите ID клиента", client_ids, key="edit_client")
            client = db.query(Client).filter(Client.id == edit_id).first()
            if client:
                with st.form("edit_client_form"):
                    e_last_name = st.text_input("Фамилия", value=client.last_name)
                    e_first_name = st.text_input("Имя", value=client.first_name)
                    e_middle_name = st.text_input("Отчество", value=client.middle_name or "")
                    e_phone = st.text_input("Телефон", value=client.phone)
                    e_email = st.text_input("Email", value=client.email or "")
                    submit_edit = st.form_submit_button("Сохранить изменения")
                    if submit_edit:
                        try:
                            client.last_name = e_last_name
                            client.first_name = e_first_name
                            client.middle_name = e_middle_name or None
                            client.phone = e_phone
                            client.email = e_email or None
                            db.commit()
                            st.success("Данные клиента обновлены")
                            st.rerun()
                        except Exception as e:
                            db.rollback()
                            st.error(f"Ошибка обновления: {e}")

        st.markdown("---")

        # --- Удаление ---
        st.subheader("Удалить клиента")
        if client_ids:
            delete_id = st.selectbox("Выберите ID клиента для удаления", client_ids, key="delete_client")
            if st.button("Удалить клиента"):
                try:
                    client = db.query(Client).filter(Client.id == delete_id).first()
                    if client:
                        db.delete(client)
                        db.commit()
                        st.success(f"Клиент ID={delete_id} удалён")
                        st.rerun()
                except Exception as e:
                    db.rollback()
                    st.error(f"Ошибка удаления: {e}")
    finally:
        db.close()

from models import Subscription, Client, SubscriptionType, Payment
from datetime import date, timedelta, datetime


def subscriptions_page():
    st.title("Абонементы")
    db = get_session()
    try:
        # --- Просмотр ---
        rows = db.query(
            Subscription, Client, SubscriptionType, Payment
        ).join(Client, Subscription.client_id == Client.id) \
         .join(SubscriptionType, Subscription.type_id == SubscriptionType.id) \
         .join(Payment, Subscription.payment_id == Payment.id) \
         .order_by(Subscription.end_date.desc()).all()

        data = [{
            'ID': s.id,
            'Клиент': f"{c.last_name} {c.first_name}",
            'Тип': stype.name,
            'Начало': s.start_date,
            'Окончание': s.end_date,
            'Статус': s.status,
            'Сумма': p.amount
        } for s, c, stype, p in rows]
        df = pd.DataFrame(data)

        status_filter = st.selectbox("Фильтр по статусу",
                                      ['Все', 'Активен', 'Истек', 'Заморожен'])
        if status_filter != 'Все':
            df = df[df['Статус'] == status_filter]

        st.dataframe(df, use_container_width=True)
        st.caption(f"Всего: {len(df)} записей")

        st.markdown("---")

        # --- Продажа абонемента (транзакция: payment + subscription) ---
        st.subheader("Продать абонемент (транзакция: оплата + абонемент)")
        clients = db.query(Client).order_by(Client.last_name).all()
        types = db.query(SubscriptionType).order_by(SubscriptionType.id).all()

        client_options = {f"{c.last_name} {c.first_name} (ID={c.id})": c.id for c in clients}
        type_options = {f"{t.name} — {t.price} руб. ({t.duration_days} дн.)": t.id for t in types}

        with st.form("sell_subscription_form"):
            client_label = st.selectbox("Клиент", list(client_options.keys()))
            type_label = st.selectbox("Тип абонемента", list(type_options.keys()))
            payment_method = st.selectbox("Способ оплаты", ['Наличные', 'Карта', 'Перевод'])
            submit_sell = st.form_submit_button("Продать")

            if submit_sell:
                client_id = client_options[client_label]
                type_id = type_options[type_label]
                stype = db.query(SubscriptionType).filter(SubscriptionType.id == type_id).first()

                try:
                    # Транзакция: сначала платёж, потом абонемент
                    new_payment = Payment(
                        client_id=client_id,
                        amount=stype.price,
                        payment_date=datetime.now(),
                        payment_method=payment_method
                    )
                    db.add(new_payment)
                    db.flush()  # получить id платежа без коммита

                    start = date.today()
                    end = start + timedelta(days=stype.duration_days)

                    new_sub = Subscription(
                        client_id=client_id,
                        type_id=type_id,
                        payment_id=new_payment.id,
                        start_date=start,
                        end_date=end,
                        status='Активен'
                    )
                    db.add(new_sub)
                    db.commit()  # коммит всей транзакции
                    st.success(f"Абонемент продан. Оплата {stype.price} руб., срок до {end}")
                    st.rerun()
                except Exception as e:
                    db.rollback()
                    st.error(f"Ошибка транзакции: {e}")
    finally:
        db.close()


from models import ScheduledClass, Direction, Trainer, Hall, ClassEnrollment


def classes_page():
    st.title("Расписание занятий")
    db = get_session()
    try:
        # --- Просмотр ---
        rows = db.query(
            ScheduledClass, Direction, Trainer, Hall,
            func.count(ClassEnrollment.id).label('enrolled')
        ).join(Direction, ScheduledClass.direction_id == Direction.id) \
         .join(Trainer, ScheduledClass.trainer_id == Trainer.id) \
         .join(Hall, ScheduledClass.hall_id == Hall.id) \
         .outerjoin(ClassEnrollment, ScheduledClass.id == ClassEnrollment.class_id) \
         .group_by(ScheduledClass.id, Direction.id, Trainer.id, Hall.id) \
         .order_by(ScheduledClass.start_time.desc()).all()

        data = [{
            'ID': sc.id,
            'Направление': d.name,
            'Тренер': t.last_name,
            'Зал': h.name,
            'Начало': sc.start_time,
            'Окончание': sc.end_time,
            'Мест': sc.max_seats,
            'Записано': enrolled
        } for sc, d, t, h, enrolled in rows]
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True)
        st.caption(f"Всего занятий: {len(df)}")

        st.markdown("---")

        # --- Запись на занятие (транзакция с проверкой мест) ---
        st.subheader("Записать клиента на занятие")
        classes = db.query(ScheduledClass).order_by(ScheduledClass.start_time.desc()).limit(50).all()
        clients = db.query(Client).order_by(Client.last_name).all()

        class_options = {f"ID={sc.id} | {sc.start_time:%d.%m.%Y %H:%M} | мест: {sc.max_seats}": sc.id for sc in classes}
        client_options = {f"{c.last_name} {c.first_name} (ID={c.id})": c.id for c in clients}

        with st.form("enroll_form"):
            class_label = st.selectbox("Занятие", list(class_options.keys()))
            client_label = st.selectbox("Клиент", list(client_options.keys()))
            submit_enroll = st.form_submit_button("Записать")

            if submit_enroll:
                class_id = class_options[class_label]
                client_id = client_options[client_label]
                try:
                    sc = db.query(ScheduledClass).filter(ScheduledClass.id == class_id).with_for_update().first()
                    enrolled_count = db.query(func.count(ClassEnrollment.id)).filter(
                        ClassEnrollment.class_id == class_id,
                        ClassEnrollment.status.in_(['Записан', 'Посетил'])
                    ).scalar()

                    if enrolled_count >= sc.max_seats:
                        st.error(f"Нет свободных мест: {enrolled_count}/{sc.max_seats}")
                    else:
                        new_enrollment = ClassEnrollment(
                            class_id=class_id,
                            client_id=client_id,
                            enrollment_date=datetime.now(),
                            status='Записан'
                        )
                        db.add(new_enrollment)
                        db.commit()
                        st.success("Клиент записан на занятие")
                        st.rerun()
                except Exception as e:
                    db.rollback()
                    st.error(f"Ошибка записи: {e}")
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