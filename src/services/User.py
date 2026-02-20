# 1. login  -> create and store the session in the DB
# 2. register -> create session and store in the DB
# 3. review the media -> check if the session is valid and then allow the user to review the media
  
import uuid  
from colorama import Fore, Style 
from colorama import Fore, Style


from src.models.User import User
from src.models.User import Session
from src.lib.redis_c import put_session_data
import bcrypt 

def register(username, password) : 
    
    from src.lib.database import SessionLocal 
    db = SessionLocal()
    try : 
        user = db.query(User).filter(User.username == username).first() 
        if user :
            print("Username already exists.")
            return None 
        h_pass = bcrypt.hashpw(
            password.encode("utf-8") if isinstance(password, str) else password,
            bcrypt.gensalt(),
        ) 
        user = User(username=username, password=h_pass.decode("latin-1"))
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
    from src.lib.SessionManager import SessionManager

    db = SessionLocal()
    r_conn = connect_redis() 
    try : 
        user = db.query(User).filter(User.username == username).first() 
        if not user or not bcrypt.checkpw(
            password.encode("utf-8"),
            user.password if isinstance(user.password, bytes) else user.password.encode("latin-1"),
        ):
            print(Fore.RED + "Invalid username or password. PLease Register" + Style.RESET_ALL)
            return None 
        
        # already logged in wali condition : 
        user_session_key = f"user:{user.u_id}:session"
        existing_sid = r_conn.get(user_session_key)

        if existing_sid:
            print(Fore.YELLOW + "User already logged in. Multiple sessions not allowed." + Style.RESET_ALL)
            return None
         
        sid = str(uuid.uuid4())
        expiry_time= 3600  # if kept on session expires in 1 hr
        
        data = {
            "user_id": user.u_id,
            "username": user.username
        }

        put_session_data(sid, data, expiry_time)
        print(Fore.GREEN + "Login successful. Session created. WELCOME BACK : " + user.username + Style.RESET_ALL)
        return user.u_id, sid # user uses this session data for all the operations : 
    except Exception as e : 
        print(Fore.RED + f"Error during login: {e}" + Style.RESET_ALL)
        return None

def logout(sid) : 
    from src.lib.redis_c import connect_redis, fetch_session_data
    r_conn = connect_redis()
    try : 
        data = fetch_session_data(sid)
        print(f"Logging out user_id: {data.get('user_id')}, username: {data.get('username')}")
        r_conn.delete(f"session:{sid}")
        if data and data.get("user_id") is not None:
            r_conn.delete(f"user:{data['user_id']}:session")
        print(Fore.GREEN + "Logout successful. Session deleted." + Style.RESET_ALL)
    except Exception as e : 
        print(Fore.RED + f"Error during logout: {e}" + Style.RESET_ALL)