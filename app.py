import mysql.connector

def cek_koneksi():
    conn = None

    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="sistem_manajemen_laundry_uas_ddp_kbd"
        )

        if conn.is_connected():
            print("")
            return True

    except mysql.connector.Error as err:
        print(f"Error koneksi database: {err}")
        return False

    finally:
        if conn is not None and conn.is_connected():
            conn.close()
            print("")
