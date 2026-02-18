class SessionManager:
    __id = None
    __session = None

    @classmethod
    def set_stored_session(cls, session_id):
        cls.__session = session_id

    @classmethod
    def set_stored_id(cls, id):
        cls.__id = id

    @classmethod
    def get_stored_id(cls):
        return cls.__id

    @classmethod
    def get_stored_session(cls):
        return cls.__session
    
    @classmethod
    def clear(cls):
        cls.__session = None
        cls.__id = None 