class NotificationManager:
    __ntf_list = None
    @classmethod
    def set_ntf_list(cls, ntf_list):
        cls.__ntf_list = ntf_list

    @classmethod
    def clear_ntf_list(cls): 
        """
            Once viewed del the notification...  
        """
        cls.__ntf_list = None
    
    @classmethod
    def has_notifications(cls):
        return cls.__ntf_list is not None
    
    @classmethod    
    def get_notifications(cls):
        """
            Get the notifications list. 
        """
        return cls.__ntf_list