import base64
import struct

# Fungsi untuk mengonversi array uint16_t ke dalam data biner (byte)
def uint16_to_bytes(data):
    binary_data = bytearray()
    for value in data:
        # Menyusun byte dari uint16_t (little-endian)
        binary_data.append(value & 0xFF)  # Low byte
        binary_data.append((value >> 8) & 0xFF)  # High byte
    return bytes(binary_data)

# Fungsi untuk meng-encode data biner ke Base64
def base64_encode(binary_data):
    return base64.b64encode(binary_data).decode('utf-8')

# Fungsi untuk mendecode data Base64 kembali menjadi data biner
def base64_decode(base64_data):
    return base64.b64decode(base64_data)

# Fungsi untuk mengonversi data biner menjadi array uint16_t
def bytes_to_uint16(binary_data):
    ecg_lead_i_data = []
    for i in range(0, len(binary_data), 2):
        # Ambil dua byte (little-endian) dan konversi kembali ke uint16_t
        value = binary_data[i] + (binary_data[i + 1] << 8)
        ecg_lead_i_data.append(value)
    return ecg_lead_i_data

# Proses Encode: String ke Base64 dengan offset 32768
def encode_process():
    while True:
        # Input data ECG Lead I manual dari pengguna
        user_input = input("Masukkan data ECG Lead I (spasi-separate, contoh: 65 67 70 ...): ")

        # Memproses input menjadi list angka
        try:
            ecg_lead_i_data = list(map(int, user_input.split()))
        except ValueError:
            print("Input tidak valid, harap masukkan angka yang dipisahkan dengan spasi.")
            continue

        # Langkah 1: Parse ke uint16_t dengan offset 32768
        ecg_lead_i_data_with_offset = [value + 32768 for value in ecg_lead_i_data]

        # Langkah 2: Konversi data uint16_t menjadi data biner
        binary_data = uint16_to_bytes(ecg_lead_i_data_with_offset)

        # Langkah 3: Encode data biner ke dalam format Base64
        base64_encoded_data = base64_encode(binary_data)

        # Tampilkan hasil encoding Base64
        print("\n=== ECG Lead I Data (Base64) ===")
        print(base64_encoded_data)
        print("==============================")

        # Tanya apakah pengguna ingin mengulang proses
        repeat = input("\nIngin mencoba lagi? (y/n): ").lower()
        if repeat != 'y':
            break

# Proses Decode: Base64 ke uint16_t dengan mengurangi offset 32768
def decode_process():
    while True:
        # Input Base64 data dari pengguna
        base64_input = input("Masukkan data ECG Lead I dalam format Base64: ")

        # Langkah 1: Decode data Base64 menjadi data biner
        try:
            binary_data = base64_decode(base64_input)
        except base64.binascii.Error:
            print("Input tidak valid, harap masukkan Base64 yang benar.")
            continue

        # Langkah 2: Mengonversi data biner ke array uint16_t
        ecg_lead_i_data_with_offset = bytes_to_uint16(binary_data)

        # Langkah 3: Mengurangi offset 32768 untuk mendapatkan data asli
        ecg_lead_i_data = [value - 32768 for value in ecg_lead_i_data_with_offset]

        # Tampilkan hasil konversi ke data ECG Lead I (uint16_t)
        print("\n=== Data ECG Lead I (uint16_t) ===")
        print(ecg_lead_i_data)
        print("==============================")

        # Tanya apakah pengguna ingin mengulang proses
        repeat = input("\nIngin mencoba lagi? (y/n): ").lower()
        if repeat != 'y':
            break

def main():
    while True:
        print("\nPilih opsi:")
        print("1. Encode data ECG Lead I ke Base64")
        print("2. Decode data Base64 kembali ke data ECG Lead I")
        print("3. Keluar")

        pilihan = input("Masukkan pilihan (1/2/3): ")

        if pilihan == '1':
            encode_process()
        elif pilihan == '2':
            decode_process()
        elif pilihan == '3':
            print("Terima kasih! Program selesai.")
            break
        else:
            print("Pilihan tidak valid, silakan pilih lagi.")

if __name__ == "__main__":
    main()
