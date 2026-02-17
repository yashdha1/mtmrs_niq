class SessionManager:
    __session = None

    @classmethod
    def set_stored_session(cls, session_id):
        cls.__session = session_id

    @classmethod
    def get_stored_session(cls):
        return cls.__session
    
    @classmethod
    def clear_stored_session(cls):
        cls.__session = None