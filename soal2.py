import threading
import queue
import time

FILE_PATH = "data.txt"
JUMLAH_READER = 3

kunci_hasil = threading.Lock()
reader_selesai = 0

semua_reader_selesai = threading.Event()

def hitung_total_baris(file_path: str) -> int:
    try:
        with open(file_path, "r") as f:
            return sum(1 for _ in f)
    except FileNotFoundError:
        return 0


def baca_segmen(id_thread: int, baris_awal: int, baris_akhir: int, antrian: queue.Queue) -> None:
 
    global reader_selesai

    print(f"[Reader-{id_thread}] Mulai membaca baris {baris_awal}–{baris_akhir}...")

    try:
        with open(FILE_PATH, "r") as berkas:
            for nomor, baris in enumerate(berkas, start=1):
                if nomor < baris_awal:
                    continue
                if nomor > baris_akhir:
                    break

                antrian.put((nomor, baris.strip()))
                time.sleep(0.08)  

    except FileNotFoundError:
        print(f"[Reader-{id_thread}] Error: File '{FILE_PATH}' tidak ditemukan!")

    print(f"[Reader-{id_thread}] Selesai.")

    with kunci_hasil:
        reader_selesai += 1
        if reader_selesai == JUMLAH_READER:
            semua_reader_selesai.set()


def tampilkan_data(antrian: queue.Queue) -> None:
    print("[Penampil] Menunggu data dari antrian...\n")
    buffer = {} 

    while not (semua_reader_selesai.is_set() and antrian.empty()):
        try:
            nomor, isi = antrian.get(timeout=0.2)
            buffer[nomor] = isi
        except queue.Empty:
            continue

    print("\n[Penampil] Semua data diterima. Menampilkan urut:\n")
 
    for nomor in sorted(buffer.keys()):
        print(f"  Baris {nomor:>3}: {buffer[nomor]}")



if __name__ == "__main__":

    total_baris = hitung_total_baris(FILE_PATH)

    if total_baris == 0:
        print(f"File '{FILE_PATH}' tidak ditemukan atau kosong.")
        exit()

    antrian = queue.Queue()

    # Bagi rentang baris ke tiap reader
    ukuran_segmen = total_baris // JUMLAH_READER
    threads = []

    t_tampil = threading.Thread(target=tampilkan_data, args=(antrian,), name="Penampil")
    threads.append(t_tampil)

    for i in range(JUMLAH_READER):
        awal = i * ukuran_segmen + 1
        akhir = total_baris if i == JUMLAH_READER - 1 else (i + 1) * ukuran_segmen

        t = threading.Thread(
            target=baca_segmen,
            args=(i + 1, awal, akhir, antrian),
            name=f"Reader-{i + 1}"
        )
        threads.append(t)

    mulai = time.time()

    for t in threads:
        t.start()

    for t in threads:
        t.join()