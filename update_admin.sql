UPDATE app_user
SET password_hash = '$2b$12$BggrXbRoJtpSQ5KDATJoveERL1gd2u8FV9hJsKbzFKrGu0LRgNAga',
    is_active = true
WHERE username = 'admin';