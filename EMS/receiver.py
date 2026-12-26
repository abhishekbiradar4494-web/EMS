from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import sqlite3

DB_NAME = "meter_data.db"


# Create the database and table
def create_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS meter_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            meter TEXT,
            slave_id INTEGER,
            values_json TEXT
        )
    """)

    conn.commit()
    conn.close()


class Receiver(BaseHTTPRequestHandler):

    def do_POST(self):
        try:
            # Read incoming data
            length = int(self.headers["Content-Length"])
            data = self.rfile.read(length)

            # Convert JSON to Python dictionary
            meter_data = json.loads(data.decode("utf-8"))

            # Display received data
            print("\nData received:")
            print(json.dumps(meter_data, indent=2))

            # Save data to SQLite database
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO meter_readings
                (timestamp, meter, slave_id, values_json)
                VALUES (?, ?, ?, ?)
            """, (
                meter_data.get("timestamp"),
                meter_data.get("meter"),
                meter_data.get("slave_id"),
                json.dumps(meter_data.get("values"))
            ))

            conn.commit()
            conn.close()

            print("Saved to database.")

            # Send success response to Raspberry Pi
            self.send_response(200)
            self.end_headers()
            self.wfile.write(
                b"Data received and saved successfully"
            )

        except Exception as e:
            print("\nError:", e)

            self.send_response(500)
            self.end_headers()
            self.wfile.write(b"Error processing data")


# Create database
create_database()

# Start server
server = HTTPServer(("0.0.0.0", 8000), Receiver)

print("======================================")
print("       Meter Data Receiver")
print("======================================")
print("Database : meter_data.db")
print("Port     : 8000")
print("Waiting for Raspberry Pi data...")
print("======================================")

server.serve_forever()
