import sqlite3
import os
import argparse

def update_user(user_id, new_username=None, new_email=None):
    db_path = os.path.join(os.path.dirname(__file__), 'instance', 'harake.db')
    
    if not os.path.exists(db_path):
        print("Database not found.")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Check if user exists
    user = cursor.execute("SELECT * FROM user WHERE id = ?", (user_id,)).fetchone()
    if not user:
        print(f"User with ID {user_id} not found.")
        conn.close()
        return

    print(f"Current User: ID={user[0]}, Username={user[1]}, Email={user[2]}")

    if new_username:
        cursor.execute("UPDATE user SET username = ? WHERE id = ?", (new_username, user_id))
        print(f"Updating Username to: {new_username}")
    
    if new_email:
        cursor.execute("UPDATE user SET email = ? WHERE id = ?", (new_email, user_id))
        print(f"Updating Email to: {new_email}")
    
    if new_username or new_email:
        conn.commit()
        print("Update Success!")
    else:
        print("No changes specified.")

    conn.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Update User Details")
    parser.add_argument("user_id", type=int, help="ID of the user to update")
    parser.add_argument("--username", "-u", type=str, help="New username")
    parser.add_argument("--email", "-e", type=str, help="New email")

    args = parser.parse_args()

    update_user(args.user_id, args.username, args.email)
