-- =========================
-- 1. CONTACTS (основная таблица)
-- =========================
CREATE TABLE IF NOT EXISTS contacts (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    birthday DATE,
    group_id INTEGER
);


-- =========================
-- 2. GROUPS (категории)
-- =========================
CREATE TABLE IF NOT EXISTS groups (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL
);


-- =========================
-- 3. PHONES (несколько телефонов)
-- =========================
CREATE TABLE IF NOT EXISTS phones (
    id SERIAL PRIMARY KEY,
    contact_id INTEGER REFERENCES contacts(id) ON DELETE CASCADE,
    phone VARCHAR(20) NOT NULL,
    type VARCHAR(10) CHECK (type IN ('home', 'work', 'mobile'))
);


-- =========================
-- 4. FOREIGN KEY (связь с группами)
-- =========================
ALTER TABLE contacts
ADD CONSTRAINT fk_group
FOREIGN KEY (group_id) REFERENCES groups(id);


-- =========================
-- 5. БАЗОВЫЕ ГРУППЫ
-- =========================
INSERT INTO groups (name) VALUES
('Family'),
('Work'),
('Friend'),
('Other')
ON CONFLICT DO NOTHING;