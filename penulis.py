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
