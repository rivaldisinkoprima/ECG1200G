import serial
import time

# Konfigurasi port serial
ser = serial.Serial(
    port='COM10',           # Ganti sesuai COM port Anda
    baudrate=115200,        # Coba baud rate lain jika tidak berhasil
    parity=serial.PARITY_NONE,
    stopbits=serial.STOPBITS_ONE,
    bytesize=serial.EIGHTBITS,
    timeout=1               # Timeout baca (1 detik)
)

def send_command(cmd_bytes):
    ser.write(cmd_bytes)
    print(f"Sent: {cmd_bytes.hex()}")
    time.sleep(0.1)  # Delay antar perintah

def read_response():
    response = ser.read(256)
    if response:
        print("Received:", response.hex())
    else:
        print("No response from device")

try:
    # Handshake awal
    send_command(bytes([0x00, 0x00]))  # Reset/status handshake
    send_command(bytes([0x91]))
    send_command(bytes([0x91]))
    send_command(bytes([0x83]))

    # Kirim perintah utama
    command = bytes([
        0x1b, 0x00, 0x10, 0x80, 0xaf, 0x04, 0x8f, 0xd1,
        0xff, 0xff, 0x00, 0x00, 0x00, 0x00, 0x09, 0x00
    ])
    send_command(command)

    # Baca respons
    read_response()

except Exception as e:
    print(f"[ERROR] Terjadi kesalahan: {e}")

finally:
    if ser.is_open:
        ser.close()
        print("Port serial telah ditutup.")