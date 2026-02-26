import json
import redis  
from colorama import Fore, Style
from src.lib.logger import log_info, log_error


def connect_redis():
    # print("Connecting to Redis..." , end="")

    try :
        r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
        return r
    except Exception as e :
        log_error("redis_c", "connect_redis", f"Failed to connect to Redis: {e}", exc_info=True)
        print(Fore.RED + f" #### Failed to connect to Redis: {e}" + Style.RESET_ALL)
        return None

def fetch_session_data(sid):
    """returns the payload by just the sessionID"""
    try : 
        r_conn = connect_redis()
        session_key = f"session:{sid}"
        session_data = r_conn.get(session_key)
        if session_data:
            return json.loads(session_data)
        else :
            log_info("redis_c", "fetch_session_data", "Session expired or does not exist")
            print(Fore.YELLOW + "Session expired or does not exist." + Style.RESET_ALL)
            return None
    except Exception as e : 
        log_error("redis_c", "fetch_session_data", f"Error fetching session data: {e}", exc_info=True)
        print(Fore.RED + f"Error fetching session data: {e}" + Style.RESET_ALL)
        return None

def put_session_data(sid, data, expiry_time=1800) :
    """2 entries in the redis database, 
        user:id:session:s_id
        session:s_id:data:payload
        """
    try : 
        r_conn = connect_redis()
        session_key = f"session:{sid}"
        r_conn.setex(session_key, expiry_time, json.dumps(data))

        # single-session-per-user: so "already logged in" check works
        uid = data.get("user_id")
        if uid is not None:
            r_conn.setex(f"user:{uid}:session", expiry_time, sid)
    except Exception as e : 
        log_error("redis_c", "put_session_data", f"Error putting session data: {e}", exc_info=True)
        print(Fore.RED + f"Error putting session data: {e}" + Style.RESET_ALL)

def delete_session_data(sid, uid=None):
    """Delete the entries in the database."""
    try:
        r_conn = connect_redis()
        session_key = f"session:{sid}"
        r_conn.delete(session_key)
        
        if uid is not None:
            r_conn.delete(f"user:{uid}:session")
        
        print(Fore.GREEN + "Session deleted successfully." + Style.RESET_ALL)
    except Exception as e:
        log_error("redis_c", "delete_session_data", f"Error deleting session data: {e}", exc_info=True)
        print(Fore.RED + f"Error deleting session data: {e}" + Style.RESET_ALL)

# helper 
def validate_session(uid, sid):
    """
    validate the session data for the user
    and return the data.id and data.username -> 
    this will be called in every operations : 
    """
    r_conn = connect_redis()
    try: 
        ssid = r_conn.get(f"user:{uid}:session")
        if not ssid:
            log_info("redis_c", "validate_session", "Invalid or expired session")
            print(Fore.RED + "Invalid or expired session. Please login again." + Style.RESET_ALL)
            return None

        # type_conversion : 
        if isinstance(ssid, bytes):
            ssid = ssid.decode()

        if ssid != sid:
            log_info("redis_c", "validate_session", "Session mismatch")
            print(Fore.RED + "Session mismatch. Please login again." + Style.RESET_ALL)
            return None

        session_data = r_conn.get(f"session:{sid}")

        if not session_data:
            log_info("redis_c", "validate_session", "Session expired")
            print(Fore.RED + "Session expired. Please login again." + Style.RESET_ALL)
            return None
        if isinstance(session_data, bytes):
            session_data = session_data.decode()

        return json.loads(session_data)

    except Exception as e:
        log_error("redis_c", "validate_session", f"Error during session validation: {e}", exc_info=True)
        print(Fore.RED + f"Error during session validation: {e}" + Style.RESET_ALL)
        return None