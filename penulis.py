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


def _ambil_satu_buku_penulis(cursor, user_id, id_buku):
    # ambil detail 1 buku berdasarkan ID, khusus milik penulis yang sedang login
    cursor.execute('''
        SELECT b.id, b.judul, b.sinopsis, b.id_kategori,
               c.nama_kategori,
               AVG(d.rating) AS rata_rating,
               COUNT(d.id)   AS jumlah_diary
        FROM books b
        JOIN categories c ON b.id_kategori = c.id
        LEFT JOIN diaries d ON d.id_buku = b.id
        WHERE b.id = ? AND b.id_penulis = ?
        GROUP BY b.id
    ''', (id_buku, user_id))
    return cursor.fetchone()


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


def _detail_buku_penulis(cursor, buku):
    # tampilkan detail lengkap satu buku beserta ulasan pembacanya
    if buku['rata_rating'] is not None:
        rating = f"{buku['rata_rating']:.1f} / 5.0"
    else:
        rating = "Belum ada rating"

    print("\n--- DETAIL BUKU SAYA ---")
    print(f"ID Buku     : {buku['id']}")
    print(f"Judul       : {buku['judul']}")
    print(f"Kategori    : {buku['nama_kategori']}")
    print(f"Rating      : {rating}")
    print(f"Dicatat     : {buku['jumlah_diary']}x di diary pembaca")
    print(f"Sinopsis    : {buku['sinopsis'] or '-'}")

    cursor.execute('''
        SELECT u.username AS nama_pembaca, d.rating, d.isi_ulasan
        FROM diaries d
        JOIN users u ON d.id_user = u.id
        WHERE d.id_buku = ?
          AND d.isi_ulasan IS NOT NULL
          AND TRIM(d.isi_ulasan) != ''
        ORDER BY d.tanggal_baca DESC, d.id DESC
    ''', (buku['id'],))
    ulasan = cursor.fetchall()

    print("\nUlasan Pembaca:")
    if not ulasan:
        print("Belum ada ulasan.")
    else:
        for u in ulasan:
            bintang = f"({u['rating']}/5) " if u['rating'] is not None else ""
            print(f"- {u['nama_pembaca']} {bintang}: {u['isi_ulasan']}")

    input("\nTekan Enter untuk kembali...")


def _edit_buku_by_id(conn, cursor, user_id, buku):
    # mengedit data buku yang sudah dipilih dari tabel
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
        print(f"\nError: Anda sudah memiliki buku lain berjudul '{judul_baru}'.")
        return

    print(f"\nKategori saat ini: {buku['nama_kategori']}")
    id_kategori_baru = _pilih_kategori(cursor, id_default=buku['id_kategori'])
    if id_kategori_baru is None:
        return

    sinopsis_lama = buku['sinopsis'] or ''
    preview_sinopsis = f"{sinopsis_lama[:40]}..." if sinopsis_lama else "-"
    sinopsis_baru = input(f"Sinopsis baru [{preview_sinopsis}]: ").strip()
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


def _hapus_buku_by_id(conn, cursor, user_id, buku):
    # menghapus buku yang sudah dipilih dari tabel dengan konfirmasi y/n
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


# ---------- fitur utama penulis ----------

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
    """Menampilkan tabel buku milik penulis beserta opsi Detail, Edit, dan Hapus."""
    while True:
        conn = get_connection()
        cursor = conn.cursor()
        daftar = _ambil_buku_penulis(cursor, user_id)

        print("\n=================================")
        print("          BUKU SAYA              ")
        print("=================================")

        if not daftar:
            conn.close()
            print("Anda belum memiliki buku. Silakan tambah buku terlebih dahulu.")
            return

        print("\n{:<5} {:<30} {:<18} {:<12} {}".format(
            "ID", "Judul", "Kategori", "Rating", "Dicatat"
        ))
        print("-" * 80)

        for b in daftar:
            judul = b['judul'][:27] + "..." if len(b['judul']) > 30 else b['judul']
            rating = f"{b['rata_rating']:.1f}/5.0" if b['rata_rating'] is not None else "-"
            dicatat = f"{b['jumlah_diary']}x"

            print("{:<5} {:<30} {:<18} {:<12} {}".format(
                b['id'], judul, b['nama_kategori'], rating, dicatat
            ))

        print("-" * 80)
        print(f"Total: {len(daftar)} buku")

        print("\n--- MENU KELOLA BUKU ---")
        print("1. Lihat Detail Buku")
        print("2. Edit Data Buku")
        print("3. Hapus Buku")
        print("4. Kembali ke Menu Utama")
        pilihan = input("Pilih menu (1-4): ").strip()

        if pilihan in {"1", "2", "3"}:
            id_input = input("Masukkan ID buku: ").strip()
            if not id_input.isdigit():
                conn.close()
                print("\nError: ID buku harus berupa angka!")
                continue

            buku = _ambil_satu_buku_penulis(cursor, user_id, int(id_input))
            if buku is None:
                conn.close()
                print("\nError: Buku tidak ditemukan atau bukan milik Anda!")
                continue

            if pilihan == "1":
                _detail_buku_penulis(cursor, buku)
            elif pilihan == "2":
                _edit_buku_by_id(conn, cursor, user_id, buku)
            elif pilihan == "3":
                _hapus_buku_by_id(conn, cursor, user_id, buku)

            conn.close()
        elif pilihan == "4":
            conn.close()
            return
        else:
            conn.close()
            print("\nPilihan tidak valid!")