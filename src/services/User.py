# 1. login  -> create and store the session in the DB
# 2. register -> create session and store in the DB
# 3. review the media -> check if the session is valid and then allow the user to review the media
 
import json
import uuid  
from colorama import Fore, Style 
from colorama import Fore, Style
from datetime import datetime, timedelta, timezone


from src.models.User import User
from src.models.User import Session
from src.lib.redis_c import put_session_data

def register(username, password) : 
    
    from src.lib.database import SessionLocal 
    db = SessionLocal()
    try : 
        user = db.query(User).filter(User.username == username).first() 
        if user :
            print("Username already exists.")
            return None 
        user = User(username=username, password=password)
        db.add(user)
        db.commit()
        db.refresh(user)

        print(Fore.GREEN + "User registered successfully. Please login for further actions !!!" + Style.RESET_ALL)
        return True
    except Exception as e : 
        print(Fore.RED + f"Error during registration: {e}" + Style.RESET_ALL)
        return False

def login(username, password) : 
    
    from src.lib.database import SessionLocal 
    from src.lib.redis_c import connect_redis 

    db = SessionLocal()
    try : 
        user = db.query(User).filter(User.username == username, User.password == password).first() 
        if not user : 
            print(Fore.RED + "Invalid username or password. PLease Register" + Style.RESET_ALL)
            return None 
         
        sid = str(uuid.uuid4())
        expiry_time= 3600  # if kept on session expires in 1 hr
        
        data = {
            "user_id": user.u_id,
            "username": user.username
        }

        put_session_data(sid, data, expiry_time)
        print(Fore.GREEN + "Login successful. Session created. WELCOME BACK : " + user.username + Style.RESET_ALL)
        return sid # user uses this session data for all the operations : 
    except Exception as e : 
        print(Fore.RED + f"Error during login: {e}" + Style.RESET_ALL)
        return None

def logout(sid) : 
    from src.lib.redis_c import connect_redis
    r_conn = connect_redis() # returns a redis connection object

    try : 
        r_conn.delete(f"session:{sid}")
        print(Fore.GREEN + "Logout successful. Session deleted." + Style.RESET_ALL)
    except Exception as e : 
        print(Fore.RED + f"Error during logout: {e}" + Style.RESET_ALL)