from .redis_c import connect_redis 
from colorama import Fore, Style
import json

def _connect_cache() : 
    r = connect_redis()
    return r

def upload_cache(t, genre, data) : 
    t = t.upper() 
    genre = genre.upper()
    try: 
        r = _connect_cache()
        # deleted after 10 minute ->  
        serialised = json.dumps([media_to_dict(m) for m in data])
        r.set(f"{t}:{genre}", serialised, ex=600) 
        return True
    except Exception as e: 
        print(Fore.RED + f"Failed to upload to Redis {e}" + Style.RESET_ALL)
        return False

def check_in_cache(t, genre):
    t = t.upper()
    genre = genre.upper()
    try: 
        r = _connect_cache()
        data = r.get(f"{t}:{genre}")  # music : <genre_>
        if data :
            print(Fore.GREEN+"Cache Hit!"+Style.RESET_ALL)
            # conversion wali condition : -> 
            if isinstance(data, bytes):
                data = data.decode("utf-8")
            deserialised = json.loads(data)

            # updating 
            r.set(f"{t}:{genre}", data, ex=600) # update the timer:-> 
            return deserialised
        
        print("Fresh Data Need to be fetched...")
        return None
    
    except Exception as e:
        print(Fore.YELLOW + f"Fresh Data (cache miss/error): {e}" + Style.RESET_ALL)
        return None

def delete_pattern(pattern):
    """Delete all Redis keys matching pattern (e.g. 'recommend:*', 'media:list:*')."""
    try:
        r = _connect_cache()
        if not r:
            return False
        deleted = 0
        for key in r.scan_iter(match=pattern):
            r.delete(key)
            deleted += 1
        return True
    except Exception as e:
        print(Fore.RED + f"Failed to delete pattern {pattern}: {e}" + Style.RESET_ALL)
        return False


def media_to_dict(media):
    """Convert a Media ORM object to a JSON-serializable dict (e.g. for Redis)."""
    mt = media.media_type
    return {
        "media_id": media.media_id,
        "title": media.title,
        "creator": media.creator,
        "media_type": mt.value if hasattr(mt, "value") else str(mt),
        "genre": media.genre,
        "rating": media.rating,
    }