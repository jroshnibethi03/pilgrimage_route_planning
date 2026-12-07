import sqlite3

conn = sqlite3.connect("temple.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS bookings(
id INTEGER PRIMARY KEY AUTOINCREMENT,
user_email TEXT,
hotel_name TEXT,
name TEXT,
phone TEXT,
date TEXT,
beds TEXT,
people TEXT
)
""")

conn.commit()
conn.close()

print("Bookings table created successfully")