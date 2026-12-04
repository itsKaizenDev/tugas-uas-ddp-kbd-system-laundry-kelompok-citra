import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="sistem_manajemen_laundry_uas_ddp_kbd"
    )

    if conn.is_connected():
        print("Koneksi ke database berhasil!")
    else:
        print("Koneksi ke database gagal!")

except mysql.connector.Error as err:
    print("Error: {err}")

finally:
    if conn.is_connected():
        conn.close()
        print("Koneksi ke database ditutup.")