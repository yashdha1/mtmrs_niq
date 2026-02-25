import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.lib.database import init_db, fill_media_db
from src.static.create_csv import create_reviews_csv
from src.lib.logger import log_info, log_error

from colorama import Fore, Style
def starter():
    try:
        print("Initializing database...", end="")
        init_db()
        log_info("initialize", "starter", "Database initialized")
        print(Fore.GREEN + "...Done." + Style.RESET_ALL)
 
        # media entries 
        if input("Add 1000 random media entries. Do you want to continue? (y/n): ").lower() != 'y':
            log_info("initialize", "starter", "Skipped media population")
            print(Fore.YELLOW + "Skipping media database population." + Style.RESET_ALL)
        else:
            print("Filling media database with random data...", end="")
            fill_media_db()
            log_info("initialize", "starter", "Media database filled")
            print(Fore.GREEN + ".......Done." + Style.RESET_ALL)
        
        # csv idea for bulk reviews
        if input("Create 50000 random reviews csv file for operations. continue? (y/n): ").lower() != 'y':
            log_info("initialize", "starter", "Skipped reviews CSV creation")
            print(Fore.YELLOW + "Skipping reviews creation." + Style.RESET_ALL)
        else:
            print("Creating reviews...", end="")
            create_reviews_csv(50000)
            log_info("initialize", "starter", "Reviews CSV created")
            print(Fore.GREEN + ".......Done." + Style.RESET_ALL)
        log_info("initialize", "starter", "Project setup successful")
        print(Fore.GREEN + "<<<<Project Setup successfull>>>>" + Style.RESET_ALL)

    except Exception as e:
        log_error("initialize", "starter", f"Setup failed: {e}", exc_info=True)
        print(Fore.RED + f"Databases connection failed: {e}" + Style.RESET_ALL)
        return 

if __name__ == "__main__":
    starter()