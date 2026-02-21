***MTMRS ***

**1. also requried docker redis docker image to be started on localhost:6379**
```docker run --name redis -d -p 6379:6379 redis:latest```
startup of the application initializes the database and make the table and initialize the medias and .csv file


```bash
uv sync
uv run .\src\initialize.py
```

**2. first register using only :**
```bash
uv run media_review.py --register <USERNAME> <PASS>
```

**3. then login  starts the session :** 
```bash
uv run media_review.py --login <USERNAME> <PASS>
```

    only after login : -> 

    see the manual all the operations of the USER :->  
        ```
            --man {returns all the available commands}
        ```
**4. bulk review file in the csv**
    Simple adding - ```--bulk-review movie_reviews.csv```
    threaded adds - ```--bulk-review-t movie_reviews.csv numthreads=N```


Make sure to logout when exiting the session.

---

### Running tests

Run all tests:
```bash
uv run pytest tests/ -v
```

Run tests with coverage:
```bash
uv run pytest tests/ --cov=src --cov=media_review --cov-report=term-missing
```