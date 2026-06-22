import hid
import time
import requests  # Digunakan jika Anda ingin menembak data ke API Website [cite: 33]

# TENTUKAN VID DAN PID RFID READER ANDA (Ubah angka di bawah ini)
# Contoh: VID = 0x1a86, PID = 0xe026 (Gunakan format hex atau desimal)
VENDOR_ID = 0x1A86
PRODUCT_ID = 0xE026

def decode_hid_to_string(data_buffer):
    """
    Mengonversi data raw buffer dari HID Keyboard menjadi karakter teks/angka.
    Setiap RFID reader memiliki mapping buffer yang bisa berbeda.
    """
    # Mapping sederhana untuk karakter standar keyboard HID (0-9)
    hid_mapping = {
        39: "0", 30: "1", 31: "2", 32: "3", 33: "4",
        34: "5", 35: "6", 36: "7", 37: "8", 38: "9"
    }

    id_kartu = ""
    for byte in data_buffer:
        if byte in hid_mapping:
            id_kartu += hid_mapping[byte]
    return id_kartu

def kirim_ke_server(card_id):
    """Fungsi untuk mengirim data ID kartu ke website presensi Anda"""
    url_api = "http://localhost/presensi/api/scan.php" # Ubah dengan URL API Anda [cite: 33]
    payload = {'rfid_id': card_id}

    try:
        response = requests.post(url_api, data=payload, timeout=5)
        if response.status_code == 200:
            print(f"Successfully sent ID {card_id} to server.")
        else:
            print(f"Server responded with code: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"Failed to connect to server: {e}")

def main():
    try:
        print("Membuka perangkat RFID...")
        device = hid.device()
        device.open(VENDOR_ID, PRODUCT_ID)
        device.set_nonblocking(1)
        print("RFID Reader siap. Menunggu scan kartu...")

        buffer_kartu = []

        while True:
            # Membaca data dari device (biasanya mengembalikan array byte)
            data = device.read(64)

            if data:
                # Cari byte yang berisi informasi karakter (bukan byte kosong)
                # Umumnya data HID mengirimkan keypress di indeks tertentu
                for byte in data:
                    if byte != 0:
                        buffer_kartu.append(byte)

                # Cek apakah karakter 'Enter' (biasanya kode 40 pada HID) sudah ditekan
                if 40 in data:
                    # Proses konversi buffer menjadi string nomor kartu
                    nomor_kartu = decode_hid_to_string(buffer_kartu)

                    if nomor_kartu:
                        print(f"Kartu Terdeteksi: {nomor_kartu}")
                        # Kirim langsung ke database / website [cite: 33]
                        kirim_ke_server(nomor_kartu)

                    # Reset buffer untuk pembacaan kartu berikutnya
                    buffer_kartu = []

            # Berikan jeda kecil agar CPU tidak bekerja 100% (tetap ringan) [cite: 42]
            time.sleep(0.05)

    except IOError as ex:
        print(f"Error membuka/membaca alat RFID: {ex}")
    except KeyboardInterrupt:
        print("\nProgram dihentikan oleh pengguna.")
    finally:
        try:
            device.close()
        except:
            pass

if __name__ == "__main__":
    main()
