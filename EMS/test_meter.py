from pymodbus.client import ModbusSerialClient
import struct
import math

PORT = "COM7"
SLAVE_ID = 1

START_ADDRESS = 2998
COUNT = 120


def float_normal(reg1, reg2):
    raw = struct.pack(">HH", reg1, reg2)
    return struct.unpack(">f", raw)[0]


def float_swapped(reg1, reg2):
    raw = struct.pack(">HH", reg2, reg1)
    return struct.unpack(">f", raw)[0]


def valid_float(value):
    return (
        math.isfinite(value)
        and abs(value) < 1000000
        and value != 0
    )


client = ModbusSerialClient(
    port=PORT,
    baudrate=19200,
    bytesize=8,
    parity="E",
    stopbits=1,
    timeout=2
)


if not client.connect():
    print("Could not connect to COM7")
    exit()

print("Connected to ElMeasure LG 6400P")
print("-" * 80)

result = client.read_holding_registers(
    address=START_ADDRESS,
    count=COUNT,
    device_id=SLAVE_ID
)

if result.isError():
    print("Modbus error:")
    print(result)
    client.close()
    exit()

registers = result.registers

print("Registers received:", len(registers))
print("-" * 80)

for i in range(0, len(registers) - 1, 2):

    address = START_ADDRESS + i

    reg1 = registers[i]
    reg2 = registers[i + 1]

    normal = float_normal(reg1, reg2)
    swapped = float_swapped(reg1, reg2)

    print(
        f"Register {address}: "
        f"{reg1:5d} {reg2:5d}   "
        f"Normal: {normal:12.4f}   "
        f"Swapped: {swapped:12.4f}"
    )

client.close()

print("-" * 80)
print("Connection closed.")