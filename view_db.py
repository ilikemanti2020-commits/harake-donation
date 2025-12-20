import sqlite3
import os

def view_data():
    # Path to the database file
    db_path = os.path.join(os.path.dirname(__file__), 'instance', 'harake.db')
    
    if not os.path.exists(db_path):
        print(f"Database not found at: {db_path}")
        print("Run the app first to create it.")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    print("--- USERS ---")
    try:
        users = cursor.execute("SELECT id, username, email FROM user").fetchall()
        for u in users:
            print(f"ID: {u[0]}, Name: {u[1]}, Email: {u[2]}")
    except Exception as e:
        print(f"Error reading users: {e}")

    print("\n--- DONATIONS ---")
    try:
        donations = cursor.execute("SELECT id, user_id, flower_type, quantity, amount, timestamp FROM donation").fetchall()
        for d in donations:
            print(f"ID: {d[0]}, UserID: {d[1]}, Flower: {d[2]}, Qty: {d[3]}, Amount: ₹{d[4]}, Time: {d[5]}")
    except Exception as e:
        print(f"Error reading donations: {e}")

    conn.close()

if __name__ == "__main__":
    view_data()
