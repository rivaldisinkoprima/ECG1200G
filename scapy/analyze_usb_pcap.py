from scapy.all import rdpcap, Raw
from scapy.layers.usb import USB, USBpcap
from datetime import datetime
import os

def get_transfer_type(transfer_type):
    """Convert USB transfer type code to human-readable string."""
    transfer_types = {
        0x00: "Isochronous",
        0x01: "Interrupt",
        0x02: "Control",
        0x03: "Bulk"
    }
    return transfer_types.get(transfer_type, "Unknown")

def analyze_usb_packet(packet, log_file, stats):
    """Analyze a single USB packet and log relevant information."""
    timestamp = datetime.fromtimestamp(float(packet.time)).strftime("%Y-%m-%d %H:%M:%S.%f")
    usb_layer = packet.getlayer(USB)

    if not usb_layer:
        return

    # Extract USB packet details
    device_address = usb_layer.device
    endpoint = usb_layer.endpoint
    transfer_type = get_transfer_type(usb_layer.transfer_type)
    vendor_id = usb_layer.idVendor if hasattr(usb_layer, "idVendor") else None
    product_id = usb_layer.idProduct if hasattr(usb_layer, "idProduct") else None

    # Update statistics
    stats["total_packets"] += 1
    stats["transfer_types"][transfer_type] = stats["transfer_types"].get(transfer_type, 0) + 1
    if vendor_id and product_id:
        device_key = f"{vendor_id:04x}:{product_id:04x}"
        stats["devices"][device_key] = stats["devices"].get(device_key, 0) + 1

    # Extract raw data (if any)
    raw_data = None
    if packet.haslayer(Raw):
        raw_data = packet[Raw].load
        stats["data_bytes"] += len(raw_data)

    # Log packet details
    log_entry = f"[{timestamp}] USB Packet:\n"
    log_entry += f"  Device Address: {device_address}\n"
    log_entry += f"  Endpoint: {endpoint:02x}\n"
    log_entry += f"  Transfer Type: {transfer_type}\n"
    if vendor_id and product_id:
        log_entry += f"  Vendor ID: {vendor_id:04x}, Product ID: {product_id:04x}\n"
    if raw_data:
        log_entry += f"  Data: {raw_data.hex()}\n"
    log_entry += "-" * 50 + "\n"

    with open(log_file, "a") as f:
        f.write(log_entry)
    print(log_entry.strip())

def print_statistics(stats, log_file):
    """Print and log summary statistics."""
    summary = "Analysis Summary:\n"
    summary += f"Total Packets: {stats['total_packets']}\n"
    summary += "Transfer Types:\n"
    for transfer_type, count in stats["transfer_types"].items():
        summary += f"  {transfer_type}: {count} packets\n"
    summary += "Devices (VendorID:ProductID):\n"
    for device, count in stats["devices"].items():
        summary += f"  {device}: {count} packets\n"
    summary += f"Total Data Bytes: {stats['data_bytes']}\n"
    summary += "=" * 50 + "\n"

    with open(log_file, "a") as f:
        f.write(summary)
    print(summary)

def main():
    # Prompt for .pcap file path
    pcap_file = input("Enter the path to the .pcap file: ")
    if not os.path.exists(pcap_file):
        print(f"Error: File {pcap_file} not found.")
        return

    # Initialize log file
    log_file = f"usb_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

    # Initialize statistics
    stats = {
        "total_packets": 0,
        "transfer_types": {},
        "devices": {},
        "data_bytes": 0
    }

    # Read and analyze .pcap file
    print(f"Analyzing {pcap_file}...")
    packets = rdpcap(pcap_file)
    
    for packet in packets:
        if USB in packet or USBpcap in packet:
            analyze_usb_packet(packet, log_file, stats)

    # Print and log statistics
    print_statistics(stats, log_file)
    print(f"Analysis complete. Results saved to {log_file}")

if __name__ == "__main__":
    main()