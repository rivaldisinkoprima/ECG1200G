# Meminta input teks dari pengguna
teks = input("Masukkan teks anda: ")

# Mengubah teks menjadi list dengan memisahkan berdasarkan spasi
# dan mengonversi setiap elemen menjadi integer
array = [int(x) for x in teks.split()]

# Menampilkan hasil
print("hasil:")
print(array)