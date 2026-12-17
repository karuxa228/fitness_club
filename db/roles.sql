DROP ROLE IF EXISTS fitness_app;
CREATE ROLE fitness_app LOGIN PASSWORD 'AppSecure2026!';

DROP ROLE IF EXISTS fitness_admin;
DROP ROLE IF EXISTS fitness_manager;
DROP ROLE IF EXISTS fitness_trainer;
DROP ROLE IF EXISTS fitness_client;

CREATE ROLE fitness_admin;
CREATE ROLE fitness_manager;
CREATE ROLE fitness_trainer;
CREATE ROLE fitness_client;

GRANT SELECT ON ALL TABLES IN SCHEMA public TO fitness_app;

GRANT INSERT, UPDATE ON
    client, client_card, payment, subscription, subscription_freeze,
    visit, class_enrollment, personal_training, scheduled_class,
    trainer, equipment, hall, club, direction, subscription_type,
    trainer_specialization
TO fitness_app;

GRANT DELETE ON class_enrollment, subscription_freeze TO fitness_app;

GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO fitness_app;

GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO fitness_admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO fitness_admin;

GRANT SELECT, INSERT, UPDATE ON
    client, client_card, payment, subscription, subscription_freeze,
    class_enrollment
TO fitness_manager;
GRANT SELECT ON
    club, hall, direction, subscription_type, trainer,
    scheduled_class, visit
TO fitness_manager;

GRANT SELECT ON scheduled_class, direction, hall, client TO fitness_trainer;
GRANT INSERT, UPDATE ON visit, class_enrollment TO fitness_trainer;

GRANT SELECT ON
    subscription, payment, visit, scheduled_class
TO fitness_client;

REVOKE ALL ON ALL TABLES IN SCHEMA public FROM PUBLIC;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA public FROM PUBLIC;