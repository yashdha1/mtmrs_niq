from src.lib.redis_c import connect_redis
from src.models.Favorite import Favorite
from colorama import Fore, Style
from src.lib.NotificationManager import NotificationManager
import json


# def _save_cache_notification(u_id, review_id) :
#     reviews = r.get(f"{u_id}")
#     if reviews is None : 
#     serialised = json.dumps({u_id, review_id})
#     r.set(f"{", serialised, ex=600) 
#     return True


# not needed actually can be deleted later: 
def _save_notification(db, u_id, review_id, m_id):
    
    r = connect_redis()
    if not r:
        return
    key = f"n:{u_id}"
    r.rpush(key, str(review_id))

# this is for sending the notification
def _save_notifications_batch(user_ids, review_id):
    """
        save the notification for the users in a batch. 
        rpush to a redis list is way fuckin faster. 
    """
    r = connect_redis()
    if not r:
        return
    pipe = r.pipeline()
    rid = str(review_id)
    for u_id in user_ids:
        pipe.rpush(f"n:{u_id}", rid)
    pipe.execute()

def notify_users_review(db, media_id, review_id):
    """
        get all the users who have media id in as their favorites. 
    """
    rows = db.query(Favorite.user_id).filter(Favorite.media_id == media_id).all()
    if not rows : 
        print(Fore.YELLOW + "No new notification sent." + Style.RESET_ALL)
        return None
     
    user_ids = [r[0] for r in rows]
    if not user_ids:
        return
    _save_notifications_batch(user_ids, review_id)

def check_notifications(user_id):
    """
        check if there are any notifications for the user. 
    """
    r = connect_redis()
    if not r:
        return
    key = f"n:{user_id}"
    ntf_list = r.lrange(key, 0, -1)
    if not ntf_list:
        return
    print(Fore.GREEN + "You have new notifications. --notification to view." + Style.RESET_ALL)
    return ntf_list

def clear_notifications(user_id):
    """
        clear the notifications for the user. 
    """
    r = connect_redis()
    if not r:
        return
    key = f"n:{user_id}"
    r.delete(key)

def save_notification_locally(ntf_list) : 
    if not ntf_list:
        print(Fore.YELLOW + "No new notification sent." + Style.RESET_ALL)
        return None 
    NotificationManager.set_ntf_list(ntf_list)