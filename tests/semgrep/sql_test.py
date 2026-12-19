import sqlite3

conn = sqlite3.connect("users.db")
cursor = conn.cursor()

username = input("Username: ")

# Intentionally vulnerable example
query = "SELECT * FROM users WHERE username = '" + username + "'"
cursor.execute(query)