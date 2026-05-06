import os
import re
import xml.etree.ElementTree as ET
import matplotlib.pyplot as plt
import numpy as np

# Folder tempat file XML disimpan
folder_path = r'C:\XMLConvert'

# Daftar semua lead yang ingin diplot
leads_to_plot = [
    'MDC_ECG_LEAD_I', 'MDC_ECG_LEAD_II', 'MDC_ECG_LEAD_III',
    'MDC_ECG_LEAD_AVL', 'MDC_ECG_LEAD_AVR', 'MDC_ECG_LEAD_AVF',
    'MDC_ECG_LEAD_V1', 'MDC_ECG_LEAD_V2', 'MDC_ECG_LEAD_V3',
    'MDC_ECG_LEAD_V4', 'MDC_ECG_LEAD_V5', 'MDC_ECG_LEAD_V6'
]

# Namespace dari XML ECG
ns = {'v3': 'urn:hl7-org:v3'}

# Cari file XML terbaru berdasarkan nama numerik
xml_files = [f for f in os.listdir(folder_path) if f.endswith('.xml')]

def extract_number(f):
    match = re.search(r'(\d+)\.xml', f)
    return int(match.group(1)) if match else -1

xml_files.sort(key=extract_number, reverse=True)

if not xml_files:
    print("Tidak ada file XML ditemukan.")
else:
    latest_file = xml_files[0]
    file_path = os.path.join(folder_path, latest_file)
    print(f"Membuka file terbaru: {latest_file}")

    # Parsing XML
    tree = ET.parse(file_path)
    root = tree.getroot()

    # Simpan data lead
    all_lead_data = {}

    # Cari semua sequence
    for sequence in root.findall('.//v3:sequence', ns):
        code_elem = sequence.find('.//v3:code', ns)
        if code_elem is not None and code_elem.get('code') in leads_to_plot:
            lead_name = code_elem.get('code')
            digits_str = sequence.find('.//v3:digits', ns).text
            origin = float(sequence.find('.//v3:origin', ns).get('value'))
            scale = float(sequence.find('.//v3:scale', ns).get('value'))

            # Konversi ke array numerik
            lead_data = np.array(list(map(int, digits_str.strip().split())))
            all_lead_data[lead_name] = lead_data

    # Cari TIME_ABSOLUTE untuk sumbu X
    time_seq = None
    for sequence in root.findall('.//v3:sequence', ns):
        code_elem = sequence.find('.//v3:code', ns)
        if code_elem is not None and code_elem.get('code') == 'TIME_ABSOLUTE':
            time_seq = sequence
            break

    increment = 0.001  # Default jika TIME_ABSOLUTE tidak ditemukan
    if time_seq is not None:
        increment = float(time_seq.find('.//v3:increment', ns).get('value'))

    # Buat waktu
    max_length = max(len(data) for data in all_lead_data.values())
    times = np.arange(max_length) * increment

    # Plot semua lead
    fig, axes = plt.subplots(len(all_lead_data), 1, figsize=(14, 20), sharex=True)

    for ax, (lead_name, data) in zip(axes, all_lead_data.items()):
        ax.plot(times, data, label=lead_name.replace("MDC_ECG_", "").replace("_", " "))
        ax.set_ylabel("µV")
        ax.grid(True)
        ax.legend(loc="upper right")

    plt.xlabel("Time (seconds)")
    plt.suptitle(f"ECG 12-Lead from {latest_file}")
    plt.tight_layout()
    plt.subplots_adjust(hspace=0.1)
    plt.show()