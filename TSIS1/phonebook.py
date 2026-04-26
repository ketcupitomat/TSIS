from connect import connect
import json
import csv


# ➕ Add / Update contact
def add_contact():
    conn = connect()
    cur = conn.cursor()

    name = input("Enter name: ")
    phone = input("Enter phone: ")

    cur.execute("CALL upsert_contact(%s, %s)", (name, phone))

    conn.commit()
    cur.close()
    conn.close()

    print("✅ Added/Updated")


# 📱 Add phone
def add_phone():
    conn = connect()
    cur = conn.cursor()

    name = input("Name: ")
    phone = input("Phone: ")
    ptype = input("Type (home/work/mobile): ")

    cur.execute("CALL add_phone(%s, %s, %s)", (name, phone, ptype))

    conn.commit()
    cur.close()
    conn.close()

    print("📱 Phone added")


# 📂 Move to group
def move_group():
    conn = connect()
    cur = conn.cursor()

    name = input("Name: ")
    group = input("Group: ")

    cur.execute("CALL move_to_group(%s, %s)", (name, group))

    conn.commit()
    cur.close()
    conn.close()

    print("📂 Moved to group")


# 🔍 Search
def search():
    conn = connect()
    cur = conn.cursor()

    query = input("Search: ")

    cur.execute("SELECT * FROM search_contacts(%s::TEXT)", (query,))
    rows = cur.fetchall()

    for row in rows:
        print(row)

    cur.close()
    conn.close()


# 🔍 Filter by group
def filter_by_group():
    conn = connect()
    cur = conn.cursor()

    group = input("Enter group: ")

    cur.execute("""
        SELECT c.name, c.email
        FROM contacts c
        JOIN groups g ON c.group_id = g.id
        WHERE g.name = %s
    """, (group,))

    for row in cur.fetchall():
        print(row)

    cur.close()
    conn.close()


# 🔽 Sort
def sort_contacts():
    conn = connect()
    cur = conn.cursor()

    print("1. Sort by name")
    print("2. Sort by birthday")

    choice = input("Choose: ")

    if choice == "1":
        cur.execute("SELECT name, email FROM contacts ORDER BY name")
    elif choice == "2":
        cur.execute("SELECT name, birthday FROM contacts ORDER BY birthday")

    for row in cur.fetchall():
        print(row)

    cur.close()
    conn.close()


# 📄 Pagination
def pagination():
    conn = connect()
    cur = conn.cursor()

    limit = int(input("Limit: "))
    offset = 0

    while True:
        cur.execute(
            "SELECT * FROM get_contacts_paginated(%s, %s)",
            (limit, offset)
        )

        rows = cur.fetchall()

        if not rows:
            print("No more data")
            break

        for row in rows:
            print(row)

        cmd = input("next / prev / quit: ")

        if cmd == "next":
            offset += limit
        elif cmd == "prev":
            offset = max(0, offset - limit)
        elif cmd == "quit":
            break

    cur.close()
    conn.close()


# ❌ Delete
def delete():
    conn = connect()
    cur = conn.cursor()

    value = input("Enter name or phone: ")

    cur.execute("CALL delete_contact(%s)", (value,))
    conn.commit()

    cur.close()
    conn.close()

    print("🗑 Deleted")


# 📤 Export JSON
def export_to_json():
    conn = connect()
    cur = conn.cursor()

    cur.execute("""
        SELECT c.name, c.email, c.birthday, g.name, p.phone, p.type
        FROM contacts c
        LEFT JOIN groups g ON c.group_id = g.id
        LEFT JOIN phones p ON c.id = p.contact_id
    """)

    rows = cur.fetchall()
    contacts = {}

    for name, email, birthday, group, phone, ptype in rows:
        if name not in contacts:
            contacts[name] = {
                "name": name,
                "email": email,
                "birthday": str(birthday) if birthday else None,
                "group": group,
                "phones": []
            }

        if phone:
            contacts[name]["phones"].append({
                "phone": phone,
                "type": ptype
            })

    with open("contacts.json", "w") as f:
        json.dump(list(contacts.values()), f, indent=4)

    cur.close()
    conn.close()

    print("📤 Exported")


# 📥 Import JSON
def import_from_json():
    conn = connect()
    cur = conn.cursor()

    with open("contacts.json", "r") as f:
        data = json.load(f)

    for contact in data:
        name = contact["name"]

        cur.execute("SELECT id FROM contacts WHERE name=%s", (name,))
        exists = cur.fetchone()

        if exists:
            choice = input(f"{name} exists (skip/overwrite): ")
            if choice == "skip":
                continue
            elif choice == "overwrite":
                cur.execute("DELETE FROM contacts WHERE name=%s", (name,))

        cur.execute("""
            INSERT INTO contacts(name, email, birthday)
            VALUES (%s, %s, %s)
            RETURNING id
        """, (name, contact["email"], contact["birthday"]))

        contact_id = cur.fetchone()[0]

        if contact.get("group"):
            cur.execute("CALL move_to_group(%s, %s)", (name, contact["group"]))

        for p in contact["phones"]:
            cur.execute(
                "INSERT INTO phones(contact_id, phone, type) VALUES (%s, %s, %s)",
                (contact_id, p["phone"], p["type"])
            )

    conn.commit()
    cur.close()
    conn.close()

    print("📥 Imported")


# 📥 Import CSV
def import_from_csv(filename):
    conn = connect()
    cur = conn.cursor()

    with open(filename, "r") as file:
        reader = csv.DictReader(file)

        for row in reader:
            name = row["name"]
            phone = row["phone"]
            ptype = row["type"]
            email = row["email"]
            birthday = row["birthday"]
            group = row["group"]

            cur.execute("CALL upsert_contact(%s, %s)", (name, phone))

            cur.execute("""
                UPDATE contacts
                SET email=%s, birthday=%s
                WHERE name=%s
            """, (email, birthday, name))

            cur.execute("CALL move_to_group(%s, %s)", (name, group))

            cur.execute("""
                UPDATE phones
                SET type=%s
                WHERE phone=%s
            """, (ptype, phone))

    conn.commit()
    cur.close()
    conn.close()

    print("✅ CSV imported")


# 📋 MENU
def menu():
    while True:
        print("\n=== PHONEBOOK TSIS ===")
        print("1. Add/Update contact")
        print("2. Search")
        print("3. Add phone")
        print("4. Move to group")
        print("5. Filter by group")
        print("6. Sort")
        print("7. Pagination")
        print("8. Delete")
        print("9. Export JSON")
        print("10. Import JSON")
        print("11. Import CSV")
        print("0. Exit")

        choice = input("Choose: ")

        if choice == "1":
            add_contact()
        elif choice == "2":
            search()
        elif choice == "3":
            add_phone()
        elif choice == "4":
            move_group()
        elif choice == "5":
            filter_by_group()
        elif choice == "6":
            sort_contacts()
        elif choice == "7":
            pagination()
        elif choice == "8":
            delete()
        elif choice == "9":
            export_to_json()
        elif choice == "10":
            import_from_json()
        elif choice == "11":
            import_from_csv("contacts.csv")
        elif choice == "0":
            break
        else:
            print("Invalid choice")


if __name__ == "__main__":
    menu()