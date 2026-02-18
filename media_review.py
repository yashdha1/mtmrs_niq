import argparse as ap 
import sys  
from pathlib import Path
from colorama import Fore, Style
from pyfiglet import Figlet


sys.path.insert(0, str(Path(__file__).resolve().parent))  


def cmd_login(ns): 
    from src.services.User import login 
    from src.lib.SessionManager import SessionManager
    result = login(ns.username, ns.password)
    if result:
        id, sid = result
        SessionManager.set_stored_session(sid)
        SessionManager.set_stored_id(id)
        print(Fore.GREEN + "Session saved for this terminal. Session Created" + Style.RESET_ALL)
        return True
    else : 
        print(Fore.RED + "....ERROR LOGGING IN..." + Style.RESET_ALL)
        return False

def cmd_register(ns): 
    from src.services.User import register 
    result = register(ns.username, ns.password)
    if result:
        print(Fore.GREEN + "User registered successfully." + Style.RESET_ALL)

# decorator at the top of application :- 
def show_banner(username: str = None):
    print(Fore.CYAN + "=" * 50 + Style.RESET_ALL)
    f = Figlet(font='slant')
    logo = f.renderText('MRCLI')
    for line in logo.split('\n'):
        print(Fore.YELLOW + line + Style.RESET_ALL)
    
    # Tagline
    print(Fore.GREEN + " Media Review System" + Style.RESET_ALL)
    print(Fore.CYAN + "  v1.0.0" + Style.RESET_ALL)
    
    # Bottom border
    print(Fore.CYAN + "=" * 50 + Style.RESET_ALL)
    print()


def main() : 
    _APPLICATION_ = False 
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

    # main controllers
    if args.register: 
        args.username , args.password = args.register 
        cmd_register(args)
    else : 
        args.username , args.password = args.login 
        _APPLICATION_ = cmd_login(args)
    

    if _APPLICATION_ : 
        from src.lib.redis_c import fetch_session_data
        from src.lib.SessionManager import SessionManager

        data = fetch_session_data(SessionManager.get_stored_session())

        # TODO : 
        #  - show the banner 
        #  - show the media list with pagination 
        #  - allow user to review the media 
        #  - show the reviews of the media 
        #  - allow user to logout (clear session)

        if not data : 
            print(Fore.RED + "Session expired or invalid. Please login again." + Style.RESET_ALL)
            return None
        while _APPLICATION_ :
            show_banner(data.get("username", "Guest"))
            print(Fore.BLUE + "Welcome to the Media Review System CLI!" + Style.RESET_ALL)
            while _APPLICATION_ : 
                print(Fore.GREEN + ": USER INPUT : " + Style.RESET_ALL)
                uin = input(Fore.YELLOW + ">>>> " + Style.RESET_ALL).strip().lower() 
                if uin == "logout" :
                    SessionManager.delete_stored_session()
                    _APPLICATION_ = False
                    break 
                print(Fore.RED + f"You entered :{uin}" + Style.RESET_ALL) 
                
            print()

if __name__ == "__main__":
    main() 