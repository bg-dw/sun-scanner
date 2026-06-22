from pynput import keyboard

# Variabel untuk menampung ID kartu
current_id = ""

def on_press(key):
    global current_id
    try:
        # Jika tombol yang ditekan adalah angka/karakter
        current_id += key.char
    except AttributeError:
        # Jika mendeteksi tombol "Enter" (akhir dari scan RFID)
        if key == keyboard.Key.enter:
            print(f"Kartu Terdeteksi di Background: {current_id}")
            # Lakukan sesuatu di sini (simpan ke database/API)
            current_id = "" # Reset untuk scan berikutnya

# Menjalankan listener di background
with keyboard.Listener(on_press=on_press) as listener:
    listener.join()
