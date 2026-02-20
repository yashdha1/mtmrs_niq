1. initializes the database and make the table and all that stuff 
```
uv run .\src\initialize.py
```

**also requried docker redis docker image to be started on localhost:6379**

first register useing only : 
```uv run media_review.py --register <USERNAME> <PASS>```

then login  starts the session : 
```uv run media_review.py --login <USERNAME> <PASS>```

only after login : -> 

see the manual all the operations of the USER :->  
    ```
        --man {returns all the available commands} 
    ```

Make sure to logout when exiting the session. Else the redis user login will not be deleted...? in the FIXEX