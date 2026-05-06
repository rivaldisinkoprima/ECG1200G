import os
import re
import xml.etree.ElementTree as ET
import matplotlib.pyplot as plt
import numpy as np

# sudah bisa mencari file otomatis yang di direktori, mencari berdasarkan file xml yang terbaru, setelah mencari target yaitu bagian untuk grafik LEAD I, lalu memparsing data yang ada didalam file tersebut dengan mengambil data paket bytes nya, setelah itu mengolah data sehingga menjadi grafik PQRST grafik dan mencetak gambarnya. 

# 1. Cari file XML terbaru berdasarkan urutan numerik pada nama file
folder_path = r'C:\XMLConvert'

# Ambil semua file .xml
xml_files = [f for f in os.listdir(folder_path) if f.endswith('.xml')]

# Urutkan berdasarkan angka di dalam nama file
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

    # 2. Parsing XML
    tree = ET.parse(file_path)
    root = tree.getroot()

    # Namespace (sesuaikan jika beda)
    ns = {
        'v3': 'urn:hl7-org:v3'
    }

    # 3. Cari Lead I secara manual
    lead_i_data_element = None
    for sequence in root.findall('.//v3:sequence', ns):
        code = sequence.find('.//v3:code', ns)
        if code is not None and code.get('code') == 'MDC_ECG_LEAD_I':
            lead_i_data_element = sequence
            break

    if lead_i_data_element is None:
        print("Lead I tidak ditemukan dalam file XML.")
    else:
        digits_str = lead_i_data_element.find('.//v3:digits', ns).text
        origin = float(lead_i_data_element.find('.//v3:origin', ns).get('value'))
        scale = float(lead_i_data_element.find('.//v3:scale', ns).get('value'))

        # Konversi ke array numerik
        lead_i_data = np.array(list(map(int, digits_str.strip().split())))

        # 4. Cari TIME_ABSOLUTE untuk sumbu X
        time_seq = None
        for sequence in root.findall('.//v3:sequence', ns):
            code = sequence.find('.//v3:code', ns)
            if code is not None and code.get('code') == 'TIME_ABSOLUTE':
                time_seq = sequence
                break

        if time_seq is not None:
            increment = float(time_seq.find('.//v3:increment', ns).get('value'))
            times = np.arange(len(lead_i_data)) * increment
        else:
            times = np.arange(len(lead_i_data))

        # 5. Plotting
        plt.figure(figsize=(14, 4))
        plt.plot(times, lead_i_data, label="Lead I", color="blue")
        plt.title(f"ECG Lead I - {latest_file}")
        plt.xlabel("Time (seconds)" if time_seq is not None else "Sample Index")
        plt.ylabel("Amplitude (µV)")
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.show()