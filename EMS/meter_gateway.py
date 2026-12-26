from pymodbus.client import ModbusSerialClient
import struct
import json
import time
from datetime import datetime


# ============================================================
# METER CONFIGURATION
# ============================================================

PORT = "COM7"
BAUDRATE = 19200
SLAVE_ID = 1

START_REGISTER = 2998
REGISTER_COUNT = 120

READ_INTERVAL = 2


# ============================================================
# MODBUS CONNECTION
# ============================================================

client = ModbusSerialClient(
    port=PORT,
    baudrate=BAUDRATE,
    bytesize=8,
    parity="E",
    stopbits=1,
    timeout=2
)


# ============================================================
# FLOAT32 DECODING
# ============================================================

def decode_float_swapped(reg1, reg2):
    raw = struct.pack(">HH", reg2, reg1)
    return struct.unpack(">f", raw)[0]


# ============================================================
# READ METER
# ============================================================

def read_meter():

    result = client.read_holding_registers(
        address=START_REGISTER,
        count=REGISTER_COUNT,
        device_id=SLAVE_ID
    )

    if result.isError():
        raise Exception(str(result))

    registers = result.registers

    values = {}

    for i in range(0, len(registers) - 1, 2):

        address = START_REGISTER + i

        reg1 = registers[i]
        reg2 = registers[i + 1]

        value = decode_float_swapped(reg1, reg2)

        values[address] = value

    return values


# ============================================================
# SAVE DATA
# ============================================================

def save_json(data):

    with open("meter_data.json", "w") as file:
        json.dump(data, file, indent=4)


# ============================================================
# DISPLAY
# ============================================================

def display_values(values):

    print("\n" + "=" * 70)
    print("ELMEASURE LG 6400P")
    print("=" * 70)

    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    print("Detected Float Values")
    print("-" * 70)

    for address, value in values.items():

        if value != value:
            continue

        if abs(value) > 1000000:
            continue

        print(
            f"Register {address}: "
            f"{value:.4f}"
        )

    print("=" * 70)


# ============================================================
# MAIN
# ============================================================

print("ElMeasure LG 6400P RS485 Gateway")
print("-" * 70)

print(f"Port       : {PORT}")
print(f"Baudrate   : {BAUDRATE}")
print(f"Parity     : Even")
print(f"Stop bits  : 1")
print(f"Device ID  : {SLAVE_ID}")
print(f"Function   : 03")
print("-" * 70)


if not client.connect():

    print("ERROR: Could not connect to COM7")
    print("Check whether the USB-RS485 converter is connected.")
    exit()


print("Connected successfully.")
print()


try:

    while True:

        try:

            values = read_meter()

            timestamp = datetime.now().isoformat()

            data = {
                "meter": "ElMeasure LG 6400P",
                "serial_number": "5455859LG0623",
                "timestamp": timestamp,
                "slave_id": SLAVE_ID,
                "values": values
            }

            display_values(values)

            save_json(data)

            print("Data saved to meter_data.json")

        except Exception as error:

            print()
            print("READ ERROR:")
            print(error)

        time.sleep(READ_INTERVAL)


except KeyboardInterrupt:

    print()
    print("Stopping gateway...")


finally:

    client.close()

    print("Connection closed.")