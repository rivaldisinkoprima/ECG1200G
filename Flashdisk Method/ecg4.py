# Mendeteksi yang tanpa nomor
import os
import re
import string
import xml.etree.ElementTree as ET
import matplotlib.pyplot as plt
import numpy as np
from ctypes import windll

# 1. Fungsi untuk mendeteksi semua flashdisk (removable drive)
def get_removable_drives():
    drives = []
    for letter in string.ascii_uppercase:
        drive = letter + ':\\'
        if os.path.exists(drive):
            drive_type = windll.kernel32.GetDriveTypeW(drive)
            if drive_type == 2:  # DRIVE_REMOVABLE
                drives.append(drive)
    return drives

# 2. Fungsi utama
def main():
    # Cari semua flashdisk
    removable_drives = get_removable_drives()
    if not removable_drives:
        print("Tidak ada flashdisk ditemukan.")
        return

    print("Flashdisk terdeteksi:")
    for drive in removable_drives:
        print(f" - {drive}")

    # Gunakan flashdisk pertama
    flashdisk = removable_drives[0]

    # 3. Cari semua folder ecg_archive (dengan atau tanpa angka)
    folder_pattern = re.compile(r'^ecg_archive(_\d+)?$')
    try:
        all_items = os.listdir(flashdisk)
    except PermissionError:
        print("Tidak bisa mengakses flashdisk. Pastikan flashdisk tidak rusak.")
        return

    ecg_folders = [f for f in all_items if os.path.isdir(os.path.join(flashdisk, f)) and folder_pattern.match(f)]

    if not ecg_folders:
        print("Tidak ada folder ecg_archive ditemukan di flashdisk.")
        return

    # Fungsi sort aman meskipun tanpa angka
    def get_sort_key(folder_name):
        match = folder_pattern.match(folder_name)
        if match and match.group(1):  # jika ada _angka
            return int(match.group(1)[1:])  # ambil angka setelah underscore
        return -1  # folder tanpa angka dianggap paling awal

    # Urutkan folder berdasarkan angka atau default
    ecg_folders.sort(key=get_sort_key, reverse=True)
    latest_folder = ecg_folders[0]
    folder_path = os.path.join(flashdisk, latest_folder)
    print(f"Mencari file XML di folder terbaru: {latest_folder}")

    # 4. Cari file XML di dalam folder terbaru
    xml_files = [f for f in os.listdir(folder_path) if f.endswith('.XML')]
    if not xml_files:
        print("Tidak ada file XML ditemukan di folder terbaru.")
        return

    latest_file = xml_files[0]  # Ambil file pertama
    file_path = os.path.join(folder_path, latest_file)
    print(f"Membuka file XML: {latest_file}")

    # 5. Parsing XML
    try:
        tree = ET.parse(file_path)
    except ET.ParseError:
        print("File XML rusak atau bukan file XML valid.")
        return

    root = tree.getroot()

    # 6. Namespace dari XML
    ns = {'v3': 'urn:hl7-org:v3'}

    # 7. Parsing informasi pasien dan data klinis
    patient_info = {}

    # Nama pasien
    name_elem = root.find('.//v3:subjectDemographicPerson/v3:name', ns)
    patient_info['name'] = name_elem.text if name_elem is not None else "N/A"

    # Jenis kelamin (sex): 1 = Pria, 2 = Wanita
    sex_elem = root.find('.//v3:administrativeGenderCode', ns)
    if sex_elem is not None:
        code = sex_elem.get('code', 'N/A')
        patient_info['sex'] = "Pria" if code == 'M' else "Wanita" if code == 'F' else "Tidak Diketahui"
    else:
        patient_info['sex'] = "N/A"

    # Umur
    age_elem = root.find('.//v3:Age', ns)
    patient_info['age'] = age_elem.get('value', 'N/A') if age_elem is not None else "N/A"

    # Room ID
    room_elem = root.find('.//v3:Room', ns)
    patient_info['sickroomid'] = room_elem.get('value', 'N/A') if room_elem is not None else "N/A"

    # Bed ID
    bed_elem = root.find('.//v3:Bed', ns)
    patient_info['bedid'] = bed_elem.get('value', 'N/A') if bed_elem is not None else "N/A"

    # Inhospital ID
    inhospital_elem = root.find('.//v3:inhospitalid', ns)
    patient_info['inhospitalid'] = inhospital_elem.text if inhospital_elem is not None else "N/A"

    # Operator (cop)
    cop_elem = root.find('.//v3:cop', ns)
    patient_info['cop'] = cop_elem.text if cop_elem is not None else "N/A"

    # Heart Rate (HR)
    hr_elem = root.find('.//v3:Parameters/v3:HR', ns)
    patient_info['hr'] = hr_elem.text if hr_elem is not None and hr_elem.text else "N/A"

    # 8. Tampilkan informasi pasien di console
    print("\n=== Informasi Pasien ===")
    print(f"Nama Pasien     : {patient_info['name']}")
    print(f"Jenis Kelamin   : {patient_info['sex']}")
    print(f"Umur            : {patient_info['age']} tahun")
    print(f"Room ID         : {patient_info['sickroomid']}")
    print(f"Bed ID          : {patient_info['bedid']}")
    print(f"Inhospital ID   : {patient_info['inhospitalid']}")
    print(f"Operator        : {patient_info['cop']}")
    print(f"Heart Rate      : {patient_info['hr']} bpm")
    print("========================\n")

    # 9. Cari semua lead yang diperlukan
    leads_to_plot = [
        'MDC_ECG_LEAD_I', 'MDC_ECG_LEAD_II', 'MDC_ECG_LEAD_III',
        'MDC_ECG_LEAD_AVL', 'MDC_ECG_LEAD_AVR', 'MDC_ECG_LEAD_AVF',
        'MDC_ECG_LEAD_V1', 'MDC_ECG_LEAD_V2', 'MDC_ECG_LEAD_V3',
        'MDC_ECG_LEAD_V4', 'MDC_ECG_LEAD_V5', 'MDC_ECG_LEAD_V6'
    ]

    all_lead_data = {}
    time_seq = None

    # Loop untuk mencari semua lead
    for sequence in root.findall('.//v3:sequence', ns):
        code_elem = sequence.find('.//v3:code', ns)
        if code_elem is not None:
            code = code_elem.get('code')
            if code in leads_to_plot:
                digits_str = sequence.find('.//v3:digits', ns).text
                origin = float(sequence.find('.//v3:origin', ns).get('value'))
                scale = float(sequence.find('.//v3:scale', ns).get('value'))

                lead_data = np.array(list(map(int, digits_str.strip().split())))
                all_lead_data[code] = lead_data

            elif code == 'TIME_ABSOLUTE':
                time_seq = sequence

    if not all_lead_data:
        print("Tidak ada lead ECG ditemukan dalam file XML.")
        return

    # Buat waktu (sumbu X)
    increment = 0.001
    if time_seq is not None:
        increment_elem = time_seq.find('.//v3:increment', ns)
        if increment_elem is not None:
            increment = float(increment_elem.get('value'))

    max_length = max(len(data) for data in all_lead_data.values())
    times = np.arange(max_length) * increment

    # Plot semua lead
    fig, axes = plt.subplots(len(all_lead_data), 1, figsize=(14, 24), sharex=True)

    for ax, (lead_name, data) in zip(axes, all_lead_data.items()):
        ax.plot(times, data, label=lead_name.replace("MDC_ECG_", "").replace("_", " "))
        ax.set_ylabel("µV")
        ax.grid(True)
        ax.legend(loc="upper right")

    plt.xlabel("Time (seconds)")
    plt.suptitle(f"12-Lead ECG from {latest_file}")
    plt.tight_layout()
    plt.subplots_adjust(hspace=0.1, top=0.96)

    # Tambahkan Heart Rate di kiri atas grafik
    if patient_info['hr'] != "N/A":
        hr_text = f"Heart Rate: {patient_info['hr']} bpm"
    else:
        hr_text = "Heart Rate: N/A"

    fig.text(0.05, 0.97, hr_text, fontsize=12, ha='left', va='top',
             bbox=dict(facecolor='white', alpha=0.8))

    plt.show()

if __name__ == '__main__':
    main()
