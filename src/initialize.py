from lib.database import init_db, fill_media_db
def starter():
    try:
        print("Initializing database...", end="")
        init_db()
        print(".......Done.")
        print("Filling media database with random data...", end="")
        fill_media_db()
        print(".......Done.")
    except Exception as e:
        print("Database connection failed:", e)
        return 
    
    print("HELLO FROM TEH MTMRS BACKEND :")

if __name__ == "__main__":
    starter()