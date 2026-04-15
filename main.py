import sqlite3
import hashlib
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt
import csv
import json

# ---------------- DATABASE ---------------- #

def connect():
    return sqlite3.connect("tasks.db")


def create_tables():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        title TEXT,
        description TEXT,
        created_date TEXT,
        deadline TEXT,
        priority TEXT,
        status TEXT
    )
    """)

    conn.commit()
    conn.close()


# ---------------- UTIL ---------------- #

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def validate_date(date_text):
    try:
        datetime.strptime(date_text, '%Y-%m-%d')
        return True
    except:
        return False


# ---------------- USER ---------------- #

def register():
    username = input("Username: ")
    password = input("Password: ")

    conn = connect()
    cursor = conn.cursor()

    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                       (username, hash_password(password)))
        conn.commit()
        print("✅ Registered Successfully")
    except:
        print("❌ Username already exists")

    conn.close()


def login():
    username = input("Username: ")
    password = input("Password: ")

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE username=? AND password=?",
                   (username, hash_password(password)))

    user = cursor.fetchone()
    conn.close()

    if user:
        print("✅ Login Successful")
        return user[0]
    else:
        print("❌ Invalid Login")
        return None


# ---------------- TASK ---------------- #

def add_task(user_id):
    title = input("Title: ")
    desc = input("Description: ")
    deadline = input("Deadline (YYYY-MM-DD): ")

    if not validate_date(deadline):
        print("❌ Invalid Date Format")
        return

    priority = input("Priority (Low/Medium/High): ")

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO tasks (user_id, title, description, created_date, deadline, priority, status)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (user_id, title, desc, datetime.now().strftime("%Y-%m-%d"), deadline, priority, "Pending"))

    conn.commit()
    conn.close()

    print("✅ Task Added")


def view_tasks(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tasks WHERE user_id=?", (user_id,))
    tasks = cursor.fetchall()

    today = datetime.now().strftime("%Y-%m-%d")

    for t in tasks:
        status = t[7]
        if t[5] < today and status != "Completed":
            status = "⚠ Overdue"

        print(f"\nID:{t[0]} | {t[2]} | {t[3]}")
        print(f"Deadline: {t[5]} | Priority: {t[6]} | Status: {status}")

    conn.close()


def complete_task():
    task_id = input("Enter Task ID: ")

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("UPDATE tasks SET status='Completed' WHERE id=?", (task_id,))
    conn.commit()
    conn.close()

    print("✅ Task Completed")


def delete_task():
    task_id = input("Enter Task ID: ")

    conn = connect()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    conn.commit()
    conn.close()

    print("🗑 Task Deleted")


# ---------------- ANALYTICS ---------------- #

def analytics(user_id):
    conn = connect()
    df = pd.read_sql_query(f"SELECT * FROM tasks WHERE user_id={user_id}", conn)

    if df.empty:
        print("No data")
        return

    print("\n📊 Summary:")
    print(df['status'].value_counts())

    df['status'].value_counts().plot(kind='bar')
    plt.title("Task Status")
    plt.show()

    conn.close()


# ---------------- FILE HANDLING ---------------- #

def export_csv(user_id):
    conn = connect()
    df = pd.read_sql_query(f"SELECT * FROM tasks WHERE user_id={user_id}", conn)
    df.to_csv("tasks_export.csv", index=False)
    print("✅ Exported to CSV")
    conn.close()


def backup_json(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tasks WHERE user_id=?", (user_id,))
    data = cursor.fetchall()

    with open("backup.json", "w") as f:
        json.dump(data, f)

    print("✅ Backup Created")
    conn.close()


# ---------------- MENU ---------------- #

def dashboard(user_id):
    while True:
        print("\n1.Add Task\n2.View Tasks\n3.Complete Task\n4.Delete Task\n5.Analytics\n6.Export CSV\n7.Backup\n8.Logout")
        ch = input("Choose: ")

        if ch == "1":
            add_task(user_id)
        elif ch == "2":
            view_tasks(user_id)
        elif ch == "3":
            complete_task()
        elif ch == "4":
            delete_task()
        elif ch == "5":
            analytics(user_id)
        elif ch == "6":
            export_csv(user_id)
        elif ch == "7":
            backup_json(user_id)
        elif ch == "8":
            break


# ---------------- MAIN ---------------- #

def main():
    create_tables()

    while True:
        print("\n1.Register\n2.Login\n3.Exit")
        ch = input("Enter choice: ")

        if ch == "1":
            register()
        elif ch == "2":
            user_id = login()
            if user_id:
                dashboard(user_id)
        elif ch == "3":
            break


if __name__ == "__main__":
    main()