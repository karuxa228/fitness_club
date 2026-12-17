INSERT INTO app_user (username, password_hash, role, full_name, email, is_active, created_at)
VALUES
('manager', '$2b$12$yyzGYrJfA5c0uiUDW75Geu9PvN2zxH3aU.5T8aypC3BfDeZ2stNcC', 'manager', 'Менеджер', 'manager@fitness.local', true, NOW()),
('trainer', '$2b$12$EN7d2yVYdNbgk5e25mHcfeYlwCXj70IpOtJIq3PP0Q2ixuj8ZbuEa', 'trainer', 'Тренер', 'trainer@fitness.local', true, NOW()),
('client',  '$2b$12$sb.hJmFjFxqZwswpQW8zdOvxpXxRnF3OBl.Lvngl4LZ6s3QcHSqRS', 'client',  'Клиент',  'client@fitness.local',  true, NOW())
ON CONFLICT (username) DO NOTHING;
