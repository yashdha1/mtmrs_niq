import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.lib.database import init_db, fill_media_db
from src.static.create_csv import create_reviews_csv

from colorama import Fore, Style
def starter():
    try:
        print("Initializing database...", end="")
        init_db()
        print(Fore.GREEN + "...Done." + Style.RESET_ALL)
 
        # media entries 
        if input("Add 1000 random media entries. Do you want to continue? (y/n): ").lower() != 'y':
            print(Fore.YELLOW + "Skipping media database population." + Style.RESET_ALL)
        else:
            print("Filling media database with random data...", end="")
            fill_media_db()
            print(Fore.GREEN + ".......Done." + Style.RESET_ALL)
        
        # csv idea for bulk reviews
        if input("Create 50000 random reviews csv file for operations. continue? (y/n): ").lower() != 'y':
            print(Fore.YELLOW + "Skipping reviews creation." + Style.RESET_ALL)
        else:
            print("Creating reviews...", end="")
            create_reviews_csv(50000)
            print(Fore.GREEN + ".......Done." + Style.RESET_ALL)
        print(Fore.GREEN + "<<<<Project Setup successfull>>>>" + Style.RESET_ALL)

    except Exception as e:
        print(Fore.RED + f"Databases connection failed: {e}" + Style.RESET_ALL)
        return 
    
    print(Fore.GREEN + "<<<<Project Setup successfull>>>>" + Style.RESET_ALL)

if __name__ == "__main__":
    starter()