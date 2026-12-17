import os
import random
from datetime import date, datetime, timedelta
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from faker import Faker

load_dotenv()

fake = Faker('ru_RU')

DATABASE_URL = (
    f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

OPEN_DATE = date(2026, 1, 1)
CURRENT_DATE = date(2026, 12, 15)
CURRENT_DT = datetime(2026, 12, 17, 12, 0, 0)
VISIT_START = datetime(2026, 6, 1)
CLASS_START = datetime(2026, 11, 1)
PT_START = datetime(2026, 9, 1)

russian_last_names = ['Иванов', 'Петров', 'Сидоров', 'Смирнов', 'Кузнецов', 'Попов',
                      'Васильев', 'Соколов', 'Михайлов', 'Новиков', 'Фёдоров', 'Морозов',
                      'Волков', 'Алексеев', 'Лебедев', 'Семёнов', 'Егоров', 'Павлов',
                      'Козлов', 'Степанов', 'Николаев', 'Орлов', 'Андреев', 'Макаров',
                      'Никитин', 'Захаров', 'Зайцев', 'Соловьёв', 'Борисов', 'Яковлев']

russian_first_names_m = ['Александр', 'Дмитрий', 'Максим', 'Сергей', 'Андрей', 'Алексей',
                         'Артём', 'Илья', 'Кирилл', 'Михаил', 'Никита', 'Матвей', 'Роман',
                         'Егор', 'Арсений', 'Иван', 'Денис', 'Евгений', 'Даниил', 'Тимофей']

russian_first_names_f = ['Анастасия', 'Мария', 'Анна', 'Виктория', 'Елизавета', 'Полина',
                         'Александра', 'Екатерина', 'Дарья', 'Софья', 'Алина', 'Валерия',
                         'Ксения', 'Маргарита', 'Варвара', 'Ульяна', 'Алиса', 'Ева',
                         'Вероника', 'Милана']

russian_middle_names_m = ['Александрович', 'Дмитриевич', 'Сергеевич', 'Андреевич',
                          'Алексеевич', 'Иванович', 'Михайлович', 'Николаевич',
                          'Владимирович', 'Петрович', 'Артёмович', 'Евгеньевич']

russian_middle_names_f = ['Александровна', 'Дмитриевна', 'Сергеевна', 'Андреевна',
                          'Алексеевна', 'Ивановна', 'Михайловна', 'Николаевна',
                          'Владимировна', 'Петровна', 'Евгеньевна', 'Олеговна']

phone_codes = ['900', '901', '902', '903', '904', '905', '906', '908', '909', '910',
               '911', '912', '913', '914', '915', '916', '917', '918', '919', '920',
               '921', '922', '923', '924', '925', '926', '927', '928', '929', '930',
               '931', '932', '933', '934', '936', '937', '938', '939', '950', '951',
               '952', '953', '958', '960', '961', '962', '963', '964', '965', '966',
               '967', '968', '969', '977', '978', '980', '981', '982', '983', '984',
               '985', '986', '987', '988', '989', '991', '992', '993', '994', '995',
               '996', '997', '999']


def seed_data():
    db = SessionLocal()

    try:
        print("Генерация тестовых данных")

        clubs = []
        club_addresses = [
            'г. Белгород, ул. Свято-Троицкая, 17',
            'г. Белгород, пр-т Богдана Хмельницкого, 83',
            'г. Белгород, ул. Ватутина, 42'
        ]
        club_phones = ['+7 (4722) 10-00-01', '+7 (4722) 10-00-02', '+7 (4722) 10-00-03']
        for i in range(3):
            result = db.execute(
                text("INSERT INTO club (name, address, phone) VALUES (:name, :address, :phone) RETURNING id"),
                {'name': f"Фитнес-клуб Атлант номер {i+1}", 'address': club_addresses[i], 'phone': club_phones[i]}
            )
            clubs.append(result.fetchone()[0])
        db.commit()

        halls = []
        hall_names = ['Кардио-зона', 'Силовой зал', 'Зал групповых занятий',
                      'Зал единоборств', 'Зал йоги']
        for club_id in clubs:
            for j in range(random.randint(3, 5)):
                result = db.execute(
                    text("INSERT INTO hall (club_id, name, capacity) VALUES (:club_id, :name, :capacity) RETURNING id"),
                    {'club_id': club_id, 'name': hall_names[j % len(hall_names)],
                     'capacity': random.randint(15, 50)}
                )
                halls.append(result.fetchone()[0])
        db.commit()

        equipment_count = 0
        equipment_names = ['Беговая дорожка', 'Велотренажёр', 'Эллипсоид', 'Гантели 5кг',
                           'Гантели 10кг', 'Штанга', 'Скамья для жима', 'Турник',
                           'Брусья', 'Гребной тренажёр']
        for hall_id in halls:
            for _ in range(random.randint(10, 20)):
                db.execute(
                    text("""INSERT INTO equipment (hall_id, name, install_date, status)
                            VALUES (:hall_id, :name, :install_date, :status)"""),
                    {
                        'hall_id': hall_id,
                        'name': random.choice(equipment_names),
                        'install_date': fake.date_between(start_date=OPEN_DATE, end_date=CURRENT_DATE),
                        'status': random.choices(
                            ['Исправен', 'В ремонте', 'Списан'], weights=[85, 10, 5])[0]
                    }
                )
                equipment_count += 1
        db.commit()

        sub_types = [
            {'name': 'Дневной 1 месяц', 'duration_days': 30, 'price': 1500},
            {'name': 'Полный 1 месяц', 'duration_days': 30, 'price': 2500},
            {'name': 'Полный 3 месяца', 'duration_days': 90, 'price': 6000},
            {'name': 'Полный 6 месяцев', 'duration_days': 180, 'price': 10000},
            {'name': 'Полный 12 месяцев', 'duration_days': 365, 'price': 20000},
        ]
        for st in sub_types:
            db.execute(
                text("INSERT INTO subscription_type (name, duration_days, price) VALUES (:name, :duration_days, :price)"),
                st
            )
        db.commit()

        directions = [
            {'name': 'Йога', 'duration_min': 90},
            {'name': 'Пилатес', 'duration_min': 60},
            {'name': 'Кроссфит', 'duration_min': 60},
            {'name': 'Аэробика', 'duration_min': 60},
            {'name': 'Танцы', 'duration_min': 60},
            {'name': 'Бокс', 'duration_min': 90},
            {'name': 'Плавание', 'duration_min': 60},
        ]
        for d in directions:
            db.execute(
                text("INSERT INTO direction (name, duration_min) VALUES (:name, :duration_min)"),
                d
            )
        db.commit()

        clients = []
        for i in range(200):
            is_male = random.choice([True, False])
            last_name = random.choice(russian_last_names)
            if not is_male:
                last_name += 'а'
            first_name = random.choice(russian_first_names_m if is_male else russian_first_names_f)
            middle_name = random.choice(russian_middle_names_m if is_male else russian_middle_names_f)

            phone_code = random.choice(phone_codes)
            phone_num = f"+7 ({phone_code}) {random.randint(100, 999)}-{random.randint(10, 99)}-{random.randint(10, 99)}"

            email = f"{first_name.lower()}.{last_name.lower()}{i}@mail.ru"

            result = db.execute(
                text("""INSERT INTO client (last_name, first_name, middle_name, birth_date, phone, email, reg_date)
                        VALUES (:last_name, :first_name, :middle_name, :birth_date, :phone, :email, :reg_date)
                        RETURNING id"""),
                {
                    'last_name': last_name,
                    'first_name': first_name,
                    'middle_name': middle_name,
                    'birth_date': fake.date_of_birth(minimum_age=16, maximum_age=70),
                    'phone': phone_num,
                    'email': email,
                    'reg_date': fake.date_between(start_date=OPEN_DATE, end_date=CURRENT_DATE)
                }
            )
            clients.append(result.fetchone()[0])
        db.commit()

        for i, client_id in enumerate(clients):
            db.execute(
                text("INSERT INTO client_card (client_id, card_number, issue_date) VALUES (:client_id, :card_number, :issue_date)"),
                {
                    'client_id': client_id,
                    'card_number': f"FC{2026000 + i:07d}",
                    'issue_date': fake.date_between(start_date=OPEN_DATE, end_date=CURRENT_DATE)
                }
            )
        db.commit()

        trainers = []
        for _ in range(15):
            is_male = random.choice([True, False])
            last_name = random.choice(russian_last_names)
            if not is_male:
                last_name += 'а'
            first_name = random.choice(russian_first_names_m if is_male else russian_first_names_f)
            middle_name = random.choice(russian_middle_names_m if is_male else russian_middle_names_f)

            phone_code = random.choice(phone_codes)
            phone_num = f"+7 ({phone_code}) {random.randint(100, 999)}-{random.randint(10, 99)}-{random.randint(10, 99)}"

            result = db.execute(
                text("""INSERT INTO trainer (club_id, last_name, first_name, middle_name, phone, hire_date)
                        VALUES (:club_id, :last_name, :first_name, :middle_name, :phone, :hire_date)
                        RETURNING id"""),
                {
                    'club_id': random.choice(clubs),
                    'last_name': last_name,
                    'first_name': first_name,
                    'middle_name': middle_name,
                    'phone': phone_num,
                    'hire_date': fake.date_between(start_date=OPEN_DATE, end_date=date(2026, 11, 1))
                }
            )
            trainers.append(result.fetchone()[0])
        db.commit()

        spec_count = 0
        direction_ids = [i for i in range(1, len(directions) + 1)]
        for trainer_id in trainers:
            num_specs = random.randint(1, 3)
            selected_directions = random.sample(direction_ids, num_specs)
            for direction_id in selected_directions:
                db.execute(
                    text("INSERT INTO trainer_specialization (trainer_id, direction_id, level) VALUES (:trainer_id, :direction_id, :level)"),
                    {
                        'trainer_id': trainer_id,
                        'direction_id': direction_id,
                        'level': random.choice(['Начинающий', 'Средний', 'Эксперт'])
                    }
                )
                spec_count += 1
        db.commit()

        payments = []
        payment_amounts = [1500, 2500, 6000, 10000, 20000]
        for _ in range(1000):
            result = db.execute(
                text("""INSERT INTO payment (client_id, amount, payment_date, payment_method)
                        VALUES (:client_id, :amount, :payment_date, :payment_method) RETURNING id"""),
                {
                    'client_id': random.choice(clients),
                    'amount': random.choice(payment_amounts),
                    'payment_date': fake.date_time_between(start_date=OPEN_DATE, end_date=CURRENT_DT),
                    'payment_method': random.choice(['Наличные', 'Карта', 'Перевод'])
                }
            )
            payments.append(result.fetchone()[0])
        db.commit()

        subscriptions = []
        sub_type_ids = [i for i in range(1, len(sub_types) + 1)]
        for payment_id in payments:
            result = db.execute(text("SELECT client_id FROM payment WHERE id = :id"), {'id': payment_id})
            client_id = result.fetchone()[0]

            type_id = random.choice(sub_type_ids)
            result = db.execute(
                text("SELECT duration_days FROM subscription_type WHERE id = :id"), {'id': type_id})
            duration_days = result.fetchone()[0]

            start_date = fake.date_between(start_date=OPEN_DATE, end_date=date(2026, 12, 1))
            end_date = start_date + timedelta(days=duration_days)

            result = db.execute(
                text("""INSERT INTO subscription (client_id, type_id, payment_id, start_date, end_date, status)
                        VALUES (:client_id, :type_id, :payment_id, :start_date, :end_date, :status) RETURNING id"""),
                {
                    'client_id': client_id,
                    'type_id': type_id,
                    'payment_id': payment_id,
                    'start_date': start_date,
                    'end_date': end_date,
                    'status': random.choices(['Активен', 'Истек', 'Заморожен'], weights=[60, 30, 10])[0]
                }
            )
            subscriptions.append(result.fetchone()[0])
        db.commit()

        freeze_count = 0
        result = db.execute(text("SELECT id, start_date, end_date FROM subscription"))
        all_subs = result.fetchall()
        for _ in range(1000):
            sub_id, start_date, end_date = random.choice(all_subs)
            freeze_start = fake.date_between(start_date=start_date, end_date=end_date)
            freeze_end = freeze_start + timedelta(days=random.randint(7, 30))
            if freeze_end > end_date:
                freeze_end = end_date
            if freeze_end <= freeze_start:
                freeze_end = freeze_start + timedelta(days=1)

            db.execute(
                text("""INSERT INTO subscription_freeze (subscription_id, start_date, end_date, reason)
                        VALUES (:subscription_id, :start_date, :end_date, :reason)"""),
                {
                    'subscription_id': sub_id,
                    'start_date': freeze_start,
                    'end_date': freeze_end,
                    'reason': random.choice(['Отпуск', 'Болезнь', 'Командировка', 'Семейные обстоятельства'])
                }
            )
            freeze_count += 1
        db.commit()

        for _ in range(1500):
            enter_time = fake.date_time_between(start_date=VISIT_START, end_date=CURRENT_DT)
            exit_time = enter_time + timedelta(hours=random.randint(1, 3))
            db.execute(
                text("""INSERT INTO visit (client_id, club_id, enter_time, exit_time)
                        VALUES (:client_id, :club_id, :enter_time, :exit_time)"""),
                {
                    'client_id': random.choice(clients),
                    'club_id': random.choice(clubs),
                    'enter_time': enter_time,
                    'exit_time': exit_time
                }
            )
        db.commit()

        classes = []
        for _ in range(1000):
            direction_id = random.choice(direction_ids)
            result = db.execute(
                text("SELECT duration_min FROM direction WHERE id = :id"), {'id': direction_id})
            duration_min = result.fetchone()[0]

            start_time = fake.date_time_between(start_date=CLASS_START, end_date=CURRENT_DT + timedelta(days=30))
            end_time = start_time + timedelta(minutes=duration_min)

            result = db.execute(
                text("""INSERT INTO scheduled_class (direction_id, trainer_id, hall_id, start_time, end_time, max_seats)
                        VALUES (:direction_id, :trainer_id, :hall_id, :start_time, :end_time, :max_seats) RETURNING id"""),
                {
                    'direction_id': direction_id,
                    'trainer_id': random.choice(trainers),
                    'hall_id': random.choice(halls),
                    'start_time': start_time,
                    'end_time': end_time,
                    'max_seats': random.randint(10, 30)
                }
            )
            classes.append(result.fetchone()[0])
        db.commit()

        for _ in range(1000):
            db.execute(
                text("""INSERT INTO class_enrollment (class_id, client_id, enrollment_date, status)
                        VALUES (:class_id, :client_id, :enrollment_date, :status)"""),
                {
                    'class_id': random.choice(classes),
                    'client_id': random.choice(clients),
                    'enrollment_date': fake.date_time_between(start_date=CLASS_START, end_date=CURRENT_DT),
                    'status': random.choices(
                        ['Записан', 'Посетил', 'Отменен', 'Не пришел'],
                        weights=[40, 40, 10, 10])[0]
                }
            )
        db.commit()

        for _ in range(1000):
            db.execute(
                text("""INSERT INTO personal_training (client_id, trainer_id, hall_id, start_time, duration_min, cost)
                        VALUES (:client_id, :trainer_id, :hall_id, :start_time, :duration_min, :cost)"""),
                {
                    'client_id': random.choice(clients),
                    'trainer_id': random.choice(trainers),
                    'hall_id': random.choice(halls),
                    'start_time': fake.date_time_between(start_date=PT_START, end_date=CURRENT_DT),
                    'duration_min': random.choice([30, 45, 60, 90]),
                    'cost': random.choice([1500, 2000, 2500, 3000])
                }
            )
        db.commit()

        print(f"Клубы: {len(clubs)}")
        print(f"Залы: {len(halls)}")
        print(f"Оборудование: {equipment_count}")
        print(f"Типы абонементов: {len(sub_types)}")
        print(f"Направления: {len(directions)}")
        print(f"Клиенты: {len(clients)}")
        print(f"Карты клиентов: {len(clients)}")
        print(f"Тренеры: {len(trainers)}")
        print(f"Специализации тренеров: {spec_count}")
        print(f"Оплаты: {len(payments)}")
        print(f"Абонементы: {len(subscriptions)}")
        print(f"Заморозки: {freeze_count}")
        print("Посещения: 1500")
        print(f"Занятия расписания: {len(classes)}")
        print("Записи на занятия: 1000")
        print("Персональные тренировки: 1000")
        print("Генерация данных завершена")

    except Exception as e:
        db.rollback()
        print(f"Ошибка: {e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        db.close()


if __name__ == '__main__':
    seed_data()