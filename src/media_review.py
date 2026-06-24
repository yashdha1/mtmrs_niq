import argparse as ap 
import os
import sys
import time
import threading
from pathlib import Path
from colorama import Fore, Style
from pyfiglet import Figlet
from src.lib.notify import check_notifications, save_notification_locally, clear_notifications


sys.path.insert(0, str(Path(__file__).resolve().parent))  


def cmd_login(ns): 
    from src.services.User import login 
    from src.lib.SessionManager import SessionManager
    result = login(ns.username, ns.password)
    if result:
        _id, sid = result

        # save in the local PCB: 
        SessionManager.set_stored_session(sid)
        SessionManager.set_stored_id(_id)
        print(Fore.GREEN + "Session saved for this terminal. Session Created" + Style.RESET_ALL)
        return True # for the loop 
    else : 
        print(Fore.RED + "....ERROR LOGGING IN..." + Style.RESET_ALL)
        return False
def cmd_register(ns): 
    from src.services.User import register 
    result = register(ns.username, ns.password)
    if result:
        print(Fore.GREEN + "User registered successfully." + Style.RESET_ALL)

def logout() : 
    from src.services.User import logout
    from src.lib.SessionManager import SessionManager
    from src.lib.redis_c import delete_session_data
    
    user_id = SessionManager.get_stored_id()
    session_id = SessionManager.get_stored_session()
    
    # Delete from Redis 
    delete_session_data(session_id, user_id)
    
    # Clear from SessionManager
    SessionManager.clear()
    
    # changed this shit : this is unnesacary :  
    # result = logout(user_id)
# decorator at the top of application :- 
def show_banner(username: str = None):
    print()
    print(Fore.CYAN + "=" * 50 + Style.RESET_ALL)
    f = Figlet(font='big')
    logo = f.renderText('MRCLI')
    for line in logo.split('\n'):
        print(Fore.YELLOW + line + Style.RESET_ALL)
    
    # Tagline
    print(Fore.GREEN + " Media Review System" + Style.RESET_ALL)
    print(Fore.CYAN + "  v0.1.0" + Style.RESET_ALL)
    
    # Bottom border
    print(Fore.CYAN + "=" * 50 + Style.RESET_ALL)
    print()


def main() : 
    __APPLICATION__ = False 
    # create a parser 
    parser = ap.ArgumentParser(
        prog="media_review.py",
        description="CLI Media Review System. Use --login or --register to create a session for this terminal.",
    )
    parser.add_argument(
        "--register",
        nargs=2,
        metavar=("username", "password"),
        help="Register and create session for this terminal",
    )
    parser.add_argument(
        "--login",
        nargs=2,
        metavar=("username", "password"),
        help="Login and create session for this terminal",
    )
    args = parser.parse_args()

    # callers 
    if args.register:
        args.username, args.password = args.register
        cmd_register(args)
    elif args.login:
        args.username, args.password = args.login
        __APPLICATION__ = cmd_login(args)
    else:
        parser.print_help()
        print(Fore.YELLOW + "\nPlease use --login or --register to start a session." + Style.RESET_ALL)
        return
    

    if __APPLICATION__ : 
        from src.lib.redis_c import fetch_session_data
        from src.lib.SessionManager import SessionManager 

        data = fetch_session_data(SessionManager.get_stored_session())

        if not data : 
            print(Fore.RED + "Session expired or invalid. Please login again." + Style.RESET_ALL)
            return None
        try : 
            show_banner(data.get("username", "Guest"))
            print(Fore.BLUE + "Welcome to the Media Review System CLI!" + Style.RESET_ALL)
            print(Fore.GREEN + ": USER INPUT : " + Style.RESET_ALL)

            # thread worker -> 
            def poll_ntf(data): 
                while True:
                    time.sleep(1) 
                    ntf_list = check_notifications(data.get("user_id"))
                    if ntf_list:
                        save_notification_locally(ntf_list)
                        clear_notifications(data.get("user_id"))
                        print("\n" + Fore.GREEN + f"You have {len(ntf_list)} notifications. --notify to view." + Style.RESET_ALL + "\n" + Fore.YELLOW + ">>> " + Style.RESET_ALL, end="", flush=True)

            # daemon thread to check for the notification -> 
            threading.Thread(target=poll_ntf, args=(data,), daemon=True).start()

            while __APPLICATION__ :
                uin = input(Fore.YELLOW + ">>> " + Style.RESET_ALL).strip().lower()
                # fun :
                if uin == "" :
                    continue  
                elif uin == "clear" :  
                    os.system("cls")
                elif uin == "--man" : 
                    from src.static.man import show_man_cmds
                    print(show_man_cmds()) 
                elif uin == "logout" :
                    logout()
                    __APPLICATION__ = False
                    break

                # all of this will go to he services: 

                # 1. lists all thy media
                elif uin == "--list":
                    from src.services.media import fetch_media
                    fetch_media()
                # can add a simple fetching of latest n number of media only :  

                # 2. review of the media by the current USER : 
                elif uin.startswith("--review") :
                    curr = uin.split(" ")
                    if len(curr) < 3:
                        print(Fore.RED + "Invalid command. check --man." + Style.RESET_ALL)
                        continue 
                    m_id = curr[1]
                    rating = curr[2]
                    description = " ".join(curr[3:])

                    from src.services.reviews import add_media_review
                    print(f"Adding the user review..." ) 
                    add_media_review(m_id, rating, description)
                    print(Fore.GREEN + "Review added successfully." + Style.RESET_ALL)

                    # print(f"Reviewing media item {m_id} with rating {rating} and comment: {description}") 
                
                # 3. bulke mein reviews 
                # threaded 
                elif uin.startswith("--bulk-review-t"):
                    from src.services.reviews import add_bulk_reviews_threaded
                    curr = uin.split()

                    if len(curr) < 2 : 
                        print(Fore.RED + "Invalid command. check --man." + Style.RESET_ALL)
                        continue
                    file_path = curr[1]
                    num_threads = 10 # keeping it static with 10 for now

                    if not os.path.exists(file_path):
                        print(Fore.RED + "File not found." + Style.RESET_ALL)
                        continue
                    add_bulk_reviews_threaded(file_path, num_threads=num_threads)
                    print(Fore.GREEN + "Bulk reviews (threaded) done." + Style.RESET_ALL)
                # single threaded
                elif uin.startswith("--bulk-review"):
                    from src.services.reviews import add_bulk_reviews
                    curr = uin.split(" ")
                    if len(curr) < 2 : 
                        print(Fore.RED + "Invalid command. check --man." + Style.RESET_ALL)
                        continue
                    file_path = curr[1]
                    print(file_path)
                    if not os.path.exists(file_path):
                        print(Fore.RED + "File not found." + Style.RESET_ALL)
                        continue
                    
                    add_bulk_reviews(file_path)
                    print(Fore.GREEN + "Bulk reviews added successfully." + Style.RESET_ALL)

                # 4. get the media details of the media 
                elif uin.startswith("--search") : 
                    from src.services.media import search_media
                    curr = uin.split(" ")
                    print("searching media!")
                    search_media(" ".join(curr[1:]))

                # 5. get all of my current reviews 
                elif uin.startswith("--my-reviews") :
                    # print("Getting your reviews...")
                    from src.services.reviews import fetch_my_review
                    print("Getting your reviews...")
                    fetch_my_review()               
                    print(Fore.GREEN + "Reviews fetched successfully." + Style.RESET_ALL)
                
                # 6. get the top rated from the ? needs the redis cache cause common...
                elif uin.startswith("--top-rated") : 
                    from src.services.media import get_top_rated
                    curr = uin.split(" ")
                    t = curr[1] 

                    if not t : # checker 
                        print(Fore.RED + "Invalid type. check --man" + Style.RESET_ALL)
                        continue

                    if t != "movie" and t != "tvshow" and t != "music" : 
                        print(Fore.RED + "Invalid type." + Style.RESET_ALL)
                        return None
                    genre = curr[2]
                    lim = 10 # default top 10 only 
                    get_top_rated(t, genre, int(lim))
                    print("Getting top rated media items...")
                
                # 7. fav operations 
                elif uin.startswith("--fav-a") : 
                    curr = uin.split(" ")
                    if not curr : 
                        print(Fore.RED + "Invalid command. check --man." + Style.RESET_ALL)
                        continue

                    if len(curr) < 2 : 
                        print(Fore.RED + "Invalid command. check --man." + Style.RESET_ALL)
                        continue
                    m_id = curr[1]
                    from src.services.fav import add_fav
                    add_fav(m_id)
                    print("Added media to the favorites.") 
                elif uin == "--fav-g" : 
                    from src.services.fav import get_fav
                    get_fav()
                    print("list of all the favs for the curr user. ")
                
                # 8. get recommendation
                elif uin.startswith("--recommend"):
                    from src.services.fav import recommend
                    curr = uin.split()
                    if len(curr) < 1:
                        print(Fore.YELLOW + "Use the --man for usees instruction." + Style.RESET_ALL)
                        continue
                    t = curr[1].lower()
                    if t not in ("movie", "tvshow", "music"):
                        print(Fore.RED + "Invalid type. Use movie, tvshow, or music." + Style.RESET_ALL)
                    
                    print("Getting media recommendations for you...") # reviews are random by default. 
                    result = recommend(t)
                    if result:
                        from src.lib.pretty_table import render_pretty_table
                        render_pretty_table(result, title="Recommendations for you...")
            
                # 9. get notified 
                elif uin.startswith("--notify") :  
                    from src.lib.NotificationManager import NotificationManager
                    from src.services.reviews import fetch_review_byid

                    lis = NotificationManager.get_notifications()
                    if lis is None : 
                        print(Fore.YELLOW + "No new notification received!" + Style.RESET_ALL)
                        continue
                    if len(lis) == 0 :
                        print(Fore.YELLOW + "No new notification received!" + Style.RESET_ALL)
                        continue
                    fetch_review_byid(lis)
                    NotificationManager.clear_ntf_list() # del the mangager 
                    print("Notifications cleared.") 
                else : 
                    print(Fore.RED + "Unknown command. Type --man for manual." + Style.RESET_ALL)
            print()
        except KeyboardInterrupt:
            # Handle Ctrl+C
            print("Inturrupted by the user. Logging out...")
        finally:
            logout()
            __APPLICATION__ = False

if __name__ == "__main__":
    main() 