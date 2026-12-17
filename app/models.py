"""
ORM-модели SQLAlchemy для БД фитнес-клуба.
"""
from sqlalchemy import (
    Column, Integer, String, Date, DateTime, Numeric, Boolean, ForeignKey, Text, MetaData
)
from sqlalchemy.orm import declarative_base, relationship

convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

Base = declarative_base(metadata=MetaData(naming_convention=convention))

class Club(Base):
    __tablename__ = 'club'
    id = Column(Integer, primary_key=True)
    name = Column(String(150), nullable=False)
    address = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=False)

    halls = relationship('Hall', back_populates='club')
    trainers = relationship('Trainer', back_populates='club')
    visits = relationship('Visit', back_populates='club')


class Hall(Base):
    __tablename__ = 'hall'
    id = Column(Integer, primary_key=True)
    club_id = Column(Integer, ForeignKey('club.id'), nullable=False)
    name = Column(String(100), nullable=False)
    capacity = Column(Integer, nullable=False)

    club = relationship('Club', back_populates='halls')
    equipment = relationship('Equipment', back_populates='hall')
    classes = relationship('ScheduledClass', back_populates='hall')
    personal_trainings = relationship('PersonalTraining', back_populates='hall')


class Equipment(Base):
    __tablename__ = 'equipment'
    id = Column(Integer, primary_key=True)
    hall_id = Column(Integer, ForeignKey('hall.id'), nullable=False)
    name = Column(String(150), nullable=False)
    install_date = Column(Date, nullable=False)
    status = Column(String(30), nullable=False, default='Исправен')

    hall = relationship('Hall', back_populates='equipment')


class SubscriptionType(Base):
    __tablename__ = 'subscription_type'
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    duration_days = Column(Integer, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)

    subscriptions = relationship('Subscription', back_populates='type')


class Direction(Base):
    __tablename__ = 'direction'
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    duration_min = Column(Integer, nullable=False)

    classes = relationship('ScheduledClass', back_populates='direction')
    specializations = relationship('TrainerSpecialization', back_populates='direction')


class Client(Base):
    __tablename__ = 'client'
    id = Column(Integer, primary_key=True)
    last_name = Column(String(100), nullable=False)
    first_name = Column(String(100), nullable=False)
    middle_name = Column(String(100))
    birth_date = Column(Date, nullable=False)
    phone = Column(String(20), nullable=False, unique=True)
    email = Column(String(150), unique=True)
    reg_date = Column(Date, nullable=False)

    card = relationship('ClientCard', back_populates='client', uselist=False)
    payments = relationship('Payment', back_populates='client')
    subscriptions = relationship('Subscription', back_populates='client')
    visits = relationship('Visit', back_populates='client')
    enrollments = relationship('ClassEnrollment', back_populates='client')
    personal_trainings = relationship('PersonalTraining', back_populates='client')


class ClientCard(Base):
    __tablename__ = 'client_card'
    id = Column(Integer, primary_key=True)
    client_id = Column(Integer, ForeignKey('client.id'), nullable=False, unique=True)
    card_number = Column(String(30), nullable=False, unique=True)
    issue_date = Column(Date, nullable=False)

    client = relationship('Client', back_populates='card')


class Trainer(Base):
    __tablename__ = 'trainer'
    id = Column(Integer, primary_key=True)
    club_id = Column(Integer, ForeignKey('club.id'), nullable=False)
    last_name = Column(String(100), nullable=False)
    first_name = Column(String(100), nullable=False)
    middle_name = Column(String(100))
    phone = Column(String(20), nullable=False, unique=True)
    hire_date = Column(Date, nullable=False)

    club = relationship('Club', back_populates='trainers')
    specializations = relationship('TrainerSpecialization', back_populates='trainer')
    classes = relationship('ScheduledClass', back_populates='trainer')
    personal_trainings = relationship('PersonalTraining', back_populates='trainer')


class Payment(Base):
    __tablename__ = 'payment'
    id = Column(Integer, primary_key=True)
    client_id = Column(Integer, ForeignKey('client.id'), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    payment_date = Column(DateTime, nullable=False)
    payment_method = Column(String(30), nullable=False)

    client = relationship('Client', back_populates='payments')
    subscription = relationship('Subscription', back_populates='payment', uselist=False)


class Subscription(Base):
    __tablename__ = 'subscription'
    id = Column(Integer, primary_key=True)
    client_id = Column(Integer, ForeignKey('client.id'), nullable=False)
    type_id = Column(Integer, ForeignKey('subscription_type.id'), nullable=False)
    payment_id = Column(Integer, ForeignKey('payment.id'), nullable=False, unique=True)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    status = Column(String(30), nullable=False, default='Активен')

    client = relationship('Client', back_populates='subscriptions')
    type = relationship('SubscriptionType', back_populates='subscriptions')
    payment = relationship('Payment', back_populates='subscription')
    freezes = relationship('SubscriptionFreeze', back_populates='subscription')


class SubscriptionFreeze(Base):
    __tablename__ = 'subscription_freeze'
    id = Column(Integer, primary_key=True)
    subscription_id = Column(Integer, ForeignKey('subscription.id'), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    reason = Column(String(255))

    subscription = relationship('Subscription', back_populates='freezes')


class Visit(Base):
    __tablename__ = 'visit'
    id = Column(Integer, primary_key=True)
    client_id = Column(Integer, ForeignKey('client.id'), nullable=False)
    club_id = Column(Integer, ForeignKey('club.id'), nullable=False)
    enter_time = Column(DateTime, nullable=False)
    exit_time = Column(DateTime)

    client = relationship('Client', back_populates='visits')
    club = relationship('Club', back_populates='visits')


class TrainerSpecialization(Base):
    __tablename__ = 'trainer_specialization'
    trainer_id = Column(Integer, ForeignKey('trainer.id'), primary_key=True)
    direction_id = Column(Integer, ForeignKey('direction.id'), primary_key=True)
    level = Column(String(30), nullable=False)

    trainer = relationship('Trainer', back_populates='specializations')
    direction = relationship('Direction', back_populates='specializations')


class ScheduledClass(Base):
    __tablename__ = 'scheduled_class'
    id = Column(Integer, primary_key=True)
    direction_id = Column(Integer, ForeignKey('direction.id'), nullable=False)
    trainer_id = Column(Integer, ForeignKey('trainer.id'), nullable=False)
    hall_id = Column(Integer, ForeignKey('hall.id'), nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    max_seats = Column(Integer, nullable=False)

    direction = relationship('Direction', back_populates='classes')
    trainer = relationship('Trainer', back_populates='classes')
    hall = relationship('Hall', back_populates='classes')
    enrollments = relationship('ClassEnrollment', back_populates='scheduled_class')


class ClassEnrollment(Base):
    __tablename__ = 'class_enrollment'
    id = Column(Integer, primary_key=True)
    class_id = Column(Integer, ForeignKey('scheduled_class.id'), nullable=False)
    client_id = Column(Integer, ForeignKey('client.id'), nullable=False)
    enrollment_date = Column(DateTime, nullable=False)
    status = Column(String(30), nullable=False, default='Записан')

    scheduled_class = relationship('ScheduledClass', back_populates='enrollments')
    client = relationship('Client', back_populates='enrollments')


class PersonalTraining(Base):
    __tablename__ = 'personal_training'
    id = Column(Integer, primary_key=True)
    client_id = Column(Integer, ForeignKey('client.id'), nullable=False)
    trainer_id = Column(Integer, ForeignKey('trainer.id'), nullable=False)
    hall_id = Column(Integer, ForeignKey('hall.id'), nullable=False)
    start_time = Column(DateTime, nullable=False)
    duration_min = Column(Integer, nullable=False)
    cost = Column(Numeric(10, 2), nullable=False)

    client = relationship('Client', back_populates='personal_trainings')
    trainer = relationship('Trainer', back_populates='personal_trainings')
    hall = relationship('Hall', back_populates='personal_trainings')


class AppUser(Base):
    __tablename__ = 'app_user'
    id = Column(Integer, primary_key=True)
    username = Column(String(50), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)
    full_name = Column(String(150), nullable=False)
    email = Column(String(150))
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False)
    last_login_at = Column(DateTime)