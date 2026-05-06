import serial
import serial.tools.list_ports
import os
import time

# Nama file log akan sama dengan nama file Python dengan ekstensi .log
LOG_FILE = os.path.splitext(__file__)[0] + '.log'

def list_ports():
    ports = serial.tools.list_ports.comports()
    if not ports:
        print("Tidak ada port serial yang tersedia.")
        with open(LOG_FILE, 'w') as f:
            f.write("Tidak ada port serial yang tersedia.\n")
        return []

    print("Daftar Port Serial:")
    with open(LOG_FILE, 'w') as f:  # Menghapus log sebelumnya dan memulai baru
        f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Daftar Port Serial:\n")
        for i, port in enumerate(ports):
            port_info = f"{i + 1}. {port.device} - {port.description}"
            print(port_info)
            f.write(f"{port_info}\n")
    return ports

def show_port_info(port):
    print("\nInformasi Port:")
    info = (
        f"Port         : {port.device}\n"
        f"Description  : {port.description}\n"
        f"Manufacturer : {port.manufacturer}\n"
        f"Product      : {port.product}\n"
        f"Serial Number: {port.serial_number}\n"
        f"Vendor ID    : {port.vid if port.vid is not None else 'N/A'}\n"
        f"Product ID   : {port.pid if port.pid is not None else 'N/A'}"
    )
    print(info)
    with open(LOG_FILE, 'a') as f:
        f.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Informasi Port:\n{info}\n")

def handle_data(data):
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
    data_str = "[DATA MASUK] : " + data.decode('utf-8', errors='ignore').strip()
    hex_str = "[HEX]        : " + ' '.join(f'{byte:02X}' for byte in data)
    print(f"[{timestamp}] {data_str}")
    print(f"[{timestamp}] {hex_str}")
    with open(LOG_FILE, 'a') as f:
        f.write(f"\n[{timestamp}] {data_str}\n")
        f.write(f"[{timestamp}] {hex_str}\n")

def connect_and_listen(port):
    try:
        ser = serial.Serial(port.device, baudrate=9600, timeout=1)
        print(f"✅ Terhubung ke {port.device}. Menunggu data...(CTRL+C untuk keluar)\n")
        with open(LOG_FILE, 'a') as f:
            f.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Terhubung ke {port.device}. Menunggu data...\n")
        
        while True:
            if ser.in_waiting > 0:
                data = ser.read(ser.in_waiting)
                handle_data(data)
            time.sleep(0.1)  # Mencegah penggunaan CPU berlebihan

    except KeyboardInterrupt:
        print("\n🔌 Menutup koneksi...")
        with open(LOG_FILE, 'a') as f:
            f.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Menutup koneksi...\n")
        ser.close()
    except Exception as e:
        error_msg = f"❌ Error: {str(e)}"
        print(error_msg)
        with open(LOG_FILE, 'a') as f:
            f.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] {error_msg}\n")
        if 'ser' in locals():
            ser.close()

def main():
    ports = list_ports()
    if not ports:
        return

    try:
        pilihan = int(input("\nPilih nomor port: ")) - 1
        if 0 <= pilihan < len(ports):
            port = ports[pilihan]
            show_port_info(port)
            connect_and_listen(port)
        else:
            print("Pilihan tidak valid.")
            with open(LOG_FILE, 'a') as f:
                f.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Pilihan tidak valid.\n")
    except ValueError:
        print("Input harus berupa angka.")
        with open(LOG_FILE, 'a') as f:
            f.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] Input harus berupa angka.\n")

if __name__ == "__main__":
    main()