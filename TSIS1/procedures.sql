-- =========================================
-- 1. UPSERT CONTACT (добавить или обновить)
-- =========================================
CREATE OR REPLACE PROCEDURE upsert_contact(
    p_name VARCHAR,
    p_phone VARCHAR
)
LANGUAGE plpgsql AS $$
DECLARE 
    cid INT;
BEGIN
    -- ищем контакт
    SELECT id INTO cid FROM contacts WHERE name = p_name;

    IF cid IS NOT NULL THEN
        -- если есть → просто добавляем новый телефон
        INSERT INTO phones(contact_id, phone, type)
        VALUES (cid, p_phone, 'mobile');
    ELSE
        -- если нет → создаём контакт
        INSERT INTO contacts(name)
        VALUES (p_name)
        RETURNING id INTO cid;

        -- добавляем телефон
        INSERT INTO phones(contact_id, phone, type)
        VALUES (cid, p_phone, 'mobile');
    END IF;
END;
$$;


-- =========================================
-- 2. DELETE CONTACT (по имени или телефону)
-- =========================================
CREATE OR REPLACE PROCEDURE delete_contact(p_value VARCHAR)
LANGUAGE plpgsql AS $$
BEGIN
    -- удалить по имени
    DELETE FROM contacts WHERE name = p_value;

    -- удалить по телефону
    DELETE FROM phones WHERE phone = p_value;
END;
$$;


-- =========================================
-- 3. ADD PHONE (добавить новый телефон)
-- =========================================
CREATE OR REPLACE PROCEDURE add_phone(
    p_contact_name VARCHAR,
    p_phone VARCHAR,
    p_type VARCHAR
)
LANGUAGE plpgsql AS $$
DECLARE 
    cid INT;
BEGIN
    SELECT id INTO cid FROM contacts WHERE name = p_contact_name;

    IF cid IS NULL THEN
        RAISE EXCEPTION 'Contact not found';
    END IF;

    INSERT INTO phones(contact_id, phone, type)
    VALUES (cid, p_phone, p_type);
END;
$$;


-- =========================================
-- 4. MOVE TO GROUP (переместить в группу)
-- =========================================
CREATE OR REPLACE PROCEDURE move_to_group(
    p_contact_name VARCHAR,
    p_group_name VARCHAR
)
LANGUAGE plpgsql AS $$
DECLARE 
    gid INT;
BEGIN
    -- ищем группу
    SELECT id INTO gid FROM groups WHERE name = p_group_name;

    -- если нет → создаём
    IF gid IS NULL THEN
        INSERT INTO groups(name)
        VALUES(p_group_name)
        RETURNING id INTO gid;
    END IF;

    -- обновляем контакт
    UPDATE contacts 
    SET group_id = gid 
    WHERE name = p_contact_name;
END;
$$;


-- =========================================
-- 5. SEARCH CONTACTS (главная функция TSIS)
-- =========================================
CREATE OR REPLACE FUNCTION search_contacts(p_query TEXT)
RETURNS TABLE(
    name TEXT,
    email TEXT,
    phone TEXT,
    type TEXT
)
LANGUAGE plpgsql AS $$
BEGIN
    RETURN QUERY
    SELECT 
        c.name,
        COALESCE(c.email, ''),
        COALESCE(p.phone, ''),
        COALESCE(p.type, '')
    FROM contacts c
    LEFT JOIN phones p ON c.id = p.contact_id
    WHERE 
        c.name ILIKE '%' || p_query || '%'
        OR c.email ILIKE '%' || p_query || '%'
        OR p.phone ILIKE '%' || p_query || '%';
END;
$$;