from pymodbus.client import ModbusSerialClient
import struct

client = ModbusSerialClient(
    port="COM7",
    baudrate=19200,
    bytesize=8,
    parity="E",
    stopbits=1,
    timeout=2
)

if not client.connect():
    print("Could not connect to COM7")
    exit()

print("Connected to Schneider meter\n")

START = 2998
COUNT = 120

result = client.read_holding_registers(
    address=START,
    count=COUNT,
    device_id=1
)

if result.isError():
    print("Modbus error:")
    print(result)

else:
    print("Registers received:", len(result.registers))
    print()

    for i in range(0, len(result.registers) - 1, 2):

        address = START + i

        r1 = result.registers[i]
        r2 = result.registers[i + 1]

        # Convert two 16-bit registers to IEEE-754 Float32
        raw = struct.pack(">HH", r1, r2)
        value = struct.unpack(">f", raw)[0]

        print(
            f"Register {address}: "
            f"{r1:5d} {r2:5d}  ->  {value:.4f}"
        )

client.close()