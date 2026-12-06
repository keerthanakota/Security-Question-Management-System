
import sqlite3
import hashlib

# Database connection
con = sqlite3.connect("security_questions.db")
cur = con.cursor()

# Create database tables
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY,
    password TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS questions (
    qid INTEGER PRIMARY KEY AUTOINCREMENT,
    question TEXT UNIQUE
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS answers (
    username TEXT,
    qid INTEGER,
    answer TEXT,
    PRIMARY KEY(username, qid)
)
""")

# Insert default security questions
default_questions = [
    "What is your mother's maiden name?",
    "What was the name of your first school?",
    "What is your favorite color?",
    "What is the name of your childhood friend?",
    "What is your favorite place?"
]

for q in default_questions:
    cur.execute("INSERT OR IGNORE INTO questions (question) VALUES (?)", (q,))

# Create default admin account
cur.execute(
    "INSERT OR IGNORE INTO users VALUES (?, ?)",
    ("admin", hashlib.sha256("admin123".encode()).hexdigest())
)

con.commit()


# Password hashing function
def hash_text(text):
    return hashlib.sha256(text.encode()).hexdigest()


# Admin module
def admin_module():
    while True:
        print("\n--- ADMIN MODULE ---")
        print("1. View Questions")
        print("2. Add Question")
        print("3. Update Question")
        print("4. Delete Question")
        print("5. Logout")

        choice = input("Enter choice: ")

        if choice == "1":
            cur.execute("SELECT * FROM questions")
            for row in cur.fetchall():
                print(row)

        elif choice == "2":
            question = input("Enter new question: ")
            try:
                cur.execute(
                    "INSERT INTO questions (question) VALUES (?)",
                    (question,)
                )
                con.commit()
                print("Question added successfully.")
            except sqlite3.IntegrityError:
                print("Question already exists.")

        elif choice == "3":
            qid = input("Enter Question ID: ")
            new_question = input("Enter updated question: ")
            cur.execute(
                "UPDATE questions SET question=? WHERE qid=?",
                (new_question, qid)
            )
            con.commit()
            print("Question updated.")

        elif choice == "4":
            qid = input("Enter Question ID to delete: ")
            cur.execute("DELETE FROM questions WHERE qid=?", (qid,))
            con.commit()
            print("Question deleted.")

        elif choice == "5":
            break

        else:
            print("Invalid choice.")


# User registration
def register():
    username = input("Enter username: ")
    password = input("Enter password: ")

    try:
        cur.execute(
            "INSERT INTO users VALUES (?, ?)",
            (username, hash_text(password))
        )
        con.commit()
        print("Registration successful.")
    except sqlite3.IntegrityError:
        print("Username already exists.")


# Security question selection
def select_questions(username):
    cur.execute("SELECT * FROM questions")
    questions = cur.fetchall()

    print("\nAvailable Security Questions:")
    for q in questions:
        print(q[0], "-", q[1])

    selected = input(
        "Enter three Question IDs separated by commas: "
    ).split(",")

    if len(selected) != 3:
        print("Please select exactly three questions.")
        return

    if len(set(selected)) != 3:
        print("Select three different questions.")
        return

    for qid in selected:
        cur.execute("SELECT question FROM questions WHERE qid=?", (qid,))
        result = cur.fetchone()

        if result:
            answer = input(result[0] + " ")
            cur.execute(
                "INSERT OR REPLACE INTO answers VALUES (?, ?, ?)",
                (username, qid, hash_text(answer.strip().lower()))
            )

    con.commit()
    print("Security questions saved successfully.")


# Identity verification
def verify_identity(username):
    cur.execute("""
        SELECT q.question, a.qid, a.answer
        FROM answers a
        JOIN questions q ON a.qid = q.qid
        WHERE a.username=?
    """, (username,))

    records = cur.fetchall()

    if len(records) != 3:
        print("Please select your security questions first.")
        return

    correct = 0

    for question, qid, stored_answer in records:
        entered_answer = input(question + " ")
        if hash_text(entered_answer.strip().lower()) == stored_answer:
            correct += 1

    if correct == 3:
        print("Identity Verification Successful!")
    else:
        print("Identity Verification Failed!")


# User module
def user_module(username):
    while True:
        print("\n--- USER MODULE ---")
        print("1. Select Security Questions")
        print("2. Verify Identity")
        print("3. Logout")

        choice = input("Enter choice: ")

        if choice == "1":
            select_questions(username)

        elif choice == "2":
            verify_identity(username)

        elif choice == "3":
            break

        else:
            print("Invalid choice.")


# Login module
def login():
    username = input("Enter username: ")
    password = input("Enter password: ")

    cur.execute(
        "SELECT password FROM users WHERE username=?",
        (username,)
    )
    result = cur.fetchone()

    if result and result[0] == hash_text(password):
        print("Login successful.")

        if username == "admin":
            admin_module()
        else:
            user_module(username)

    else:
        print("Invalid username or password.")


# Main program
while True:
    print("\n===== SECURITY QUESTION MANAGEMENT SYSTEM =====")
    print("1. Register")
    print("2. Login")
    print("3. Exit")

    choice = input("Enter choice: ")

    if choice == "1":
        register()

    elif choice == "2":
        login()

    elif choice == "3":
        print("Thank you for using the system.")
        break

    else:
        print("Invalid choice.")

con.close()
