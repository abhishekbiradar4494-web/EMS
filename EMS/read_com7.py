from pymodbus.client import ModbusSerialClient

client = ModbusSerialClient(
    port="COM7",
    baudrate=19200,
    bytesize=8,
    parity="E",
    stopbits=1,
    timeout=2
)

if client.connect():
    print("Connected to Schneider meter")

    result = client.read_input_registers(
        address=0,
        count=10,
        slave=1
    )

    if result.isError():
        print("Modbus error:", result)
    else:
        print("Received registers:")
        print(result.registers)

    client.close()

else:
    print("Could not connect to COM7")