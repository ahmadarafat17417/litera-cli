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

def hapus_diary_buku(user_id, id_buku):
    conn = get_connection()
    cursor = conn.cursor()

    # Cek apakah buku ada di diary
    cursor.execute(
        "SELECT * FROM diary WHERE user_id = ? AND id_buku = ?",
        (user_id, id_buku)
    )
    existing_entry = cursor.fetchone()

    if not existing_entry:
        print("Buku ini tidak ditemukan di diary Anda.")
        return

    cursor.execute(
        "DELETE FROM diary WHERE user_id = ? AND id_buku = ?",
        (user_id, id_buku)
    )
    conn.commit()
    print("Buku berhasil dihapus dari diary.")

def tampilkan_diary_buku(user_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM diary WHERE user_id = ?",
        (user_id,)
    )
    diary_entries = cursor.fetchall()

    if not diary_entries:
        print("Diary Anda kosong.")
        return

    print("Diary Buku Anda:")
    for entry in diary_entries:
        id_buku = entry[1]
        tanggal_baca = entry[2]
        status_baca = entry[3]
        rating = entry[4]
        print(f"ID Buku: {id_buku}, Tanggal Baca: {tanggal_baca}, Status: {status_baca}, Rating: {rating}")

def update_diary_buku(user_id, id_buku):
    conn = get_connection()
    cursor = conn.cursor()

    # Cek apakah buku ada di diary
    cursor.execute(
        "SELECT * FROM diary WHERE user_id = ? AND id_buku = ?",
        (user_id, id_buku)
    )
    existing_entry = cursor.fetchone()

    if not existing_entry:
        print("Buku ini tidak ditemukan di diary Anda.")
        return

    tanggal_baca = diary._input_tanggal()
    status_baca = diary._input_status()
    rating = diary._input_rating()

    cursor.execute(
        "UPDATE diary SET tanggal_baca = ?, status_baca = ?, rating = ? "
        "WHERE user_id = ? AND id_buku = ?",
        (tanggal_baca, status_baca, rating, user_id, id_buku)
    )
    conn.commit()
    print("Diary buku berhasil diperbarui.")