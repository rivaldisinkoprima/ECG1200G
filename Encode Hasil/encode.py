import base64
import struct

def decode_ecg_leadi(base64_string):
    """
    Decode Base64 string ke data ECG Lead I asli.
    Input: String Base64 dari perintah read_leadi.
    Output: List integer (nilai ECG Lead I asli setelah menghapus offset).
    """
    try:
        # Decode Base64 ke bytes
        binary_data = base64.b64decode(base64_string)
        
        # Pastikan panjang data valid (harus kelipatan 2 untuk uint16_t)
        if len(binary_data) % 2 != 0:
            raise ValueError("Panjang data biner tidak valid, harus kelipatan 2 byte")
        
        # Konversi bytes ke list uint16_t (little-endian)
        ecg_values = []
        for i in range(0, len(binary_data), 2):
            # Ambil 2 byte dan unpack sebagai uint16_t (little-endian)
            uint16_val = struct.unpack('<H', binary_data[i:i+2])[0]
            # Hapus offset 32768 untuk mendapatkan nilai asli
            original_val = uint16_val - 32768
            ecg_values.append(original_val)
        
        return ecg_values
    
    except base64.binascii.Error:
        print("Error: String Base64 tidak valid")
        return None
    except Exception as e:
        print(f"Error: {str(e)}")
        return None

def main():
    # Contoh input: String Base64 dari output read_leadi
    # Ganti dengan string Base64 aktual dari serial monitor
    base64_input = input("Masukkan string Base64 dari data ECG Lead I: ").strip()
    
    # Decode data
    ecg_data = decode_ecg_leadi(base64_input)
    
    if ecg_data:
        print("\n=== Data ECG Lead I ===")
        print(f"Jumlah sampel: {len(ecg_data)}")
        print("Nilai ECG (uV):")
        for i, value in enumerate(ecg_data):
            print(f"Sampel {i + 1}: {value}")
        print("======================")

if __name__ == "__main__":
    main()
