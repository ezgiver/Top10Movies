import os
basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    # ...
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'app.db')
    API_KEY = os.environ.get('API_KEY', 'eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiJkNWQ3NDFhODEwNzc3N2VjYjUzZmM0ZjRlNjE0YmJjMyIsIm5iZiI6MTc1NDQ2NzI1Mi4xMTIsInN1YiI6IjY4OTMwYmI0NGRhNGI0ZDdiOWZmZDJjYyIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.Q4qUKOkDTdSZ9uIgXQUMpC8glm2410Ap406FppuVx60')