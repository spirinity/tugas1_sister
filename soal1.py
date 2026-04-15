import threading
import queue
import time

selesai_baca = threading.Event()

def pembaca(nama_file: str, antrian: queue.Queue) -> None:

    try:
        with open(nama_file, "r") as berkas:
            for nomor, baris in enumerate(berkas, start=1):
                antrian.put((nomor, baris.strip()))
                time.sleep(0.1)  

    except FileNotFoundError:
        print(f"[Pembaca] Error: File '{nama_file}' tidak ditemukan!")

    finally:
        selesai_baca.set()

def penampil(antrian: queue.Queue) -> None:
    while not (selesai_baca.is_set() and antrian.empty()):
        try:
            nomor, isi = antrian.get(timeout=0.2)
            print(f"Baris {nomor:>3}: {isi}")
        except queue.Empty:
            continue


if __name__ == "__main__":
    nama_file = "data.txt"

    antrian = queue.Queue()

    t_baca   = threading.Thread(target=pembaca,  args=(nama_file, antrian))
    t_tampil = threading.Thread(target=penampil, args=(antrian,))

    mulai = time.time()

    t_baca.start()
    t_tampil.start()

    t_baca.join()
    t_tampil.join()