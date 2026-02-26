class SessionManager:
    __id__ = None
    __session__ = None

    @classmethod
    def set_stored_session(cls, session_id):
        cls.__session__ = session_id

    @classmethod
    def set_stored_id(cls, id):
        cls.__id__ = id

    @classmethod
    def get_stored_id(cls):
        return cls.__id__

    @classmethod
    def get_stored_session(cls):
        return cls.__session__
    
    @classmethod
    def clear(cls):
        cls.__session__ = None
        cls.__id__ = None 