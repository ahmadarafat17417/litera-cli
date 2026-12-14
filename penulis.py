from database import get_connection


# ---------- fungsi bantu ----------

def _ambil_buku_penulis(cursor, user_id):
    # ambil semua buku milik penulis ini, sekalian nama kategori dan rata2 rating
    cursor.execute('''
        SELECT b.id, b.judul, b.sinopsis, b.id_kategori,
               c.nama_kategori,
               AVG(d.rating) AS rata_rating,
               COUNT(d.id)   AS jumlah_diary
        FROM books b
        JOIN categories c ON b.id_kategori = c.id
        LEFT JOIN diaries d ON d.id_buku = b.id
        WHERE b.id_penulis = ?
        GROUP BY b.id
        ORDER BY b.id
    ''', (user_id,))
    return cursor.fetchall()


def _tampilkan_daftar_ringkas(daftar_buku):
    # list singkat buat menu edit dan hapus
    for b in daftar_buku:
        print(f"  [{b['id']}] {b['judul']}  ({b['nama_kategori']})")


def _pilih_kategori(cursor, id_default=None):
    # tampilkan kategori terus suruh pilih satu
    # kalau lagi ngedit (id_default ada), klik Enter = kategori lama dipakai lagi
    cursor.execute("SELECT id, nama_kategori FROM categories ORDER BY id")
    kategori = cursor.fetchall()

    if not kategori:
        print("Error: Belum ada kategori. Hubungi Admin untuk menambahkan kategori.")
        return None

    ids_valid = {k['id'] for k in kategori}

    print("\nDaftar Kategori:")
    for k in kategori:
        print(f"  {k['id']}. {k['nama_kategori']}")

    # ulang terus sampai inputnya bener
    while True:
        prompt = "Pilih ID kategori"
        if id_default is not None:
            prompt += " (Enter = tidak diubah)"
        masukan = input(f"{prompt}: ").strip()

        if masukan == '' and id_default is not None:
            return id_default

        if masukan.isdigit() and int(masukan) in ids_valid:
            return int(masukan)

        print("Error: ID kategori tidak valid, coba lagi.")


def _pilih_buku_milik_sendiri(cursor, user_id, aksi):
    # tampilkan buku punya penulis, terus minta ID yang mau dipilih
    # yang bisa dipilih cuma buku miliknya sendiri
    # return None kalau batal atau ga ada bukunya
    daftar = _ambil_buku_penulis(cursor, user_id)

    if not daftar:
        print("\nAnda belum memiliki buku. Silakan tambah buku terlebih dahulu.")
        return None

    print(f"\n--- PILIH BUKU YANG AKAN {aksi.upper()} ---")
    _tampilkan_daftar_ringkas(daftar)

    masukan = input("Masukkan ID buku (0 untuk batal): ").strip()

    if masukan == '0':
        print("Dibatalkan.")
        return None

    if not masukan.isdigit():
        print("Error: ID buku harus berupa angka!")
        return None

    for b in daftar:
        if b['id'] == int(masukan):
            return b

    print("Error: Buku tidak ditemukan atau bukan milik Anda!")
    return None

# ---------- fitur penulis ----------

def tambah_buku(user_id):
    print("\n--- TAMBAH BUKU BARU ---")

    judul = input("Judul buku: ").strip()
    if not judul:
        print("Error: Judul tidak boleh kosong!")
        return

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # jangan sampai ada judul kembar di penulis yang sama
        cursor.execute(
            "SELECT 1 FROM books WHERE id_penulis = ? AND LOWER(judul) = LOWER(?)",
            (user_id, judul)
        )
        if cursor.fetchone():
            print(f"Error: Anda sudah memiliki buku berjudul '{judul}'.")
            return

        id_kategori = _pilih_kategori(cursor)
        if id_kategori is None:
            return

        sinopsis = input("Sinopsis: ").strip()

        cursor.execute(
            "INSERT INTO books (judul, id_kategori, sinopsis, id_penulis) VALUES (?, ?, ?, ?)",
            (judul, id_kategori, sinopsis, user_id)
        )
        conn.commit()
        print(f"\nBerhasil! Buku '{judul}' telah ditambahkan.")
    finally:
        conn.close()


def lihat_buku_saya(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    daftar = _ambil_buku_penulis(cursor, user_id)
    conn.close()

    print("\n=================================")
    print("          BUKU SAYA              ")
    print("=================================")

    if not daftar:
        print("Anda belum memiliki buku.")
        return

    for b in daftar:
        # rating bisa kosong kalau belum ada yang ngereview
        if b['rata_rating'] is not None:
            rating = f"{b['rata_rating']:.1f} / 5.0"
        else:
            rating = "Belum ada rating"

        print(f"[{b['id']}] {b['judul']}")
        print(f"    Kategori : {b['nama_kategori']}")
        print(f"    Sinopsis : {b['sinopsis'] or '-'}")
        print(f"    Rating   : {rating}")
        print(f"    Dicatat  : {b['jumlah_diary']}x di diary pembaca")
        print("---------------------------------")

    print(f"Total: {len(daftar)} buku")
    

def edit_buku(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        buku = _pilih_buku_milik_sendiri(cursor, user_id, "diedit")
        if buku is None:
            return

        print(f"\n--- EDIT BUKU: {buku['judul']} ---")
        print("(Tekan Enter langsung jika tidak ingin mengubah data tersebut)")

        judul_baru = input(f"Judul baru [{buku['judul']}]: ").strip()
        if not judul_baru:
            judul_baru = buku['judul']

        # cek juga biar ga bentrok sama judul buku lain miliknya
        cursor.execute(
            "SELECT 1 FROM books WHERE id_penulis = ? AND LOWER(judul) = LOWER(?) AND id != ?",
            (user_id, judul_baru, buku['id'])
        )
        if cursor.fetchone():
            print(f"Error: Anda sudah memiliki buku lain berjudul '{judul_baru}'.")
            return

        print(f"\nKategori saat ini: {buku['nama_kategori']}")
        id_kategori_baru = _pilih_kategori(cursor, id_default=buku['id_kategori'])
        if id_kategori_baru is None:
            return

        sinopsis_lama = buku['sinopsis'] or ''
        sinopsis_baru = input(f"Sinopsis baru [{sinopsis_lama[:40]}...]: ").strip()
        if not sinopsis_baru:
            sinopsis_baru = sinopsis_lama

        cursor.execute(
            """UPDATE books
               SET judul = ?, id_kategori = ?, sinopsis = ?
               WHERE id = ? AND id_penulis = ?""",
            (judul_baru, id_kategori_baru, sinopsis_baru, buku['id'], user_id)
        )
        conn.commit()
        print("\nBuku berhasil diperbarui!")
    finally:
        conn.close()
        

def hapus_buku(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        buku = _pilih_buku_milik_sendiri(cursor, user_id, "dihapus")
        if buku is None:
            return

        print(f"\nAnda akan menghapus buku '{buku['judul']}'.")
        if buku['jumlah_diary'] > 0:
            print(f"PERINGATAN: {buku['jumlah_diary']} catatan diary/ulasan pembaca "
                  f"untuk buku ini juga akan ikut terhapus!")

        konfirmasi = input(f"Yakin ingin menghapus buku '{buku['judul']}'? (y/n): ").strip().lower()
        if konfirmasi != 'y':
            if konfirmasi == 'n':
                print("Penghapusan dibatalkan.")
            else:
                print("Konfirmasi tidak valid. Penghapusan dibatalkan.")
            return

        # diary-nya dihapus dulu, kalau nggak nanti ada data yang nyangkut ke buku yang udah ga ada
        cursor.execute("DELETE FROM diaries WHERE id_buku = ?", (buku['id'],))
        cursor.execute(
            "DELETE FROM books WHERE id = ? AND id_penulis = ?",
            (buku['id'], user_id)
        )
        conn.commit()
        print(f"\nBuku '{buku['judul']}' berhasil dihapus.")
    finally:
        conn.close()