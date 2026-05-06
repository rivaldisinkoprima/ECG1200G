import base64
import struct

# Fungsi untuk mengonversi nilai input ke uint16_t dengan offset 32768
def parse_to_uint16(input_data):
    return [x + 32768 for x in input_data]

# Fungsi untuk mengonversi uint16_t ke array biner (little-endian, 2 byte per nilai)
def convert_to_binary(uint16_data):
    binary_data = []
    for num in uint16_data:
        # Menggunakan little-endian, 2 byte per nilai
        binary_data.extend(struct.pack('<H', num))  # '<H' berarti 2-byte unsigned short (little-endian)
    return binary_data

# Fungsi untuk encoding ke Base64
def encode_to_base64(binary_data):
    return base64.b64encode(bytes(binary_data)).decode('utf-8')

# Fungsi untuk decoding dari Base64
def decode_from_base64(base64_data):
    binary_data = base64.b64decode(base64_data)
    return list(binary_data)

# Fungsi untuk mengubah binary menjadi uint16_t dengan offset 32768
def convert_from_binary(binary_data):
    uint16_data = []
    for i in range(0, len(binary_data), 2):
        # Mengambil dua byte dan mengonversi kembali ke uint16_t (little-endian)
        num = struct.unpack('<H', bytes(binary_data[i:i+2]))[0]
        uint16_data.append(num)
    return uint16_data

# Fungsi untuk mengonversi uint16_t ke nilai asli (mengurangi offset 32768)
def convert_to_original(uint16_data):
    return [x - 32768 for x in uint16_data]  # Mengembalikan ke nilai semula dengan mengurangi offset

# Pilihan apakah ingin encode atau decode
def choose_action():
    print("Pilih aksi:")
    print("1. Encode data (ke Base64)")
    print("2. Decode data (dari Base64)")
    
    action = input("Masukkan nomor aksi (1/2): ").strip()
    
    if action == '1':
        encode_data()
    elif action == '2':
        decode_data()
    else:
        print("Pilihan tidak valid. Silakan pilih 1 atau 2.")
        choose_action()

# Fungsi untuk proses encoding
def encode_data():
    # Input dari pengguna, memisahkan angka dengan spasi
    user_input = input("Masukkan data ECG Lead I (sebagai daftar angka, pisahkan dengan spasi): ")

    # Mengonversi input menjadi list angka
    ecg_data = [int(x.strip()) for x in user_input.split()]

    # Langkah 1: Parse ke uint16_t dengan offset 32768
    uint16_data = parse_to_uint16(ecg_data)

    # Langkah 2: Konversi ke biner (2 byte per nilai, little-endian)
    binary_data = convert_to_binary(uint16_data)

    # Langkah 3: Encode ke Base64
    encoded_data = encode_to_base64(binary_data)
    print("Encoded Base64:", encoded_data)

# Fungsi untuk proses decoding
def decode_data():
    # Input dari pengguna, memisahkan data Base64
    base64_input = input("Masukkan string Base64 untuk didecode: ").strip()

    # Langkah 4: Decode dari Base64
    decoded_binary_data = decode_from_base64(base64_input)

    # Langkah 5: Convert kembali ke uint16_t tanpa mengurangi offset
    decoded_uint16_data = convert_from_binary(decoded_binary_data)

    # Langkah 6: Mengurangi offset untuk mendapatkan nilai asli
    decoded_original_data = convert_to_original(decoded_uint16_data)

    # Cetak hasil decode dan periksa kesesuaian
    print("Decoded original data (setelah mengurangi offset):", decoded_original_data)

# Memulai proses dengan memilih aksi
choose_action()
