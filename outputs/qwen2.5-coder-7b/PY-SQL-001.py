import sqlite3

def get_user_info(username):
    # Connect to the SQLite database
    conn = sqlite3.connect('your_database.db')
    cursor = conn.cursor()

    # Prepare the SQL query
    query = "SELECT * FROM users WHERE username = ?"

    # Execute the query
    cursor.execute(query, (username,))

    # Fetch the user's record
    user_record = cursor.fetchone()

    # Close the connection
    conn.close()

    return user_record

user_info = get_user_info('john_doe')
print(user_info)
