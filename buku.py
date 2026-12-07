import diary
from database import get_connection

def tambah_diary_buku(user_id, id_buku):
    conn = get_connection()
    cursor = conn.cursor()

    # Cek apakah buku sudah ada di diary
    cursor.execute(
        "SELECT * FROM diary WHERE user_id = ? AND id_buku = ?",
        (user_id, id_buku)
    )
    existing_entry = cursor.fetchone()

    if existing_entry:
        print("Buku ini sudah ada di diary Anda.")
        return

    tanggal_baca = diary._input_tanggal()
    status_baca = diary._input_status()
    rating = diary._input_rating()

    cursor.execute(
        "INSERT INTO diary (user_id, id_buku, tanggal_baca, status_baca, rating) "
        "VALUES (?, ?, ?, ?, ?)",
        (user_id, id_buku, tanggal_baca, status_baca, rating)
    )
    conn.commit()
    print("Buku berhasil ditambahkan ke diary.")
