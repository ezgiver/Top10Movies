from flask import Flask, render_template, redirect, url_for, request
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.fields.numeric import FloatField
from wtforms.fields.simple import URLField
from wtforms.validators import DataRequired, NumberRange
from config import Config
import requests

'''
Red underlines? Install the required packages first: 
Open the Terminal in PyCharm (bottom left). 

On Windows type:
python -m pip install -r requirements.txt

On MacOS type:
pip3 install -r requirements.txt

This will install the packages from requirements.txt for this project.
'''


MOVIE_DB_API_KEY = Config.API_KEY
MOVIE_DB_SEARCH_URL = "https://api.themoviedb.org/3/search/movie"
MOVIE_DB_INFO_URL = "https://api.themoviedb.org/3/movie"
MOVIE_DB_IMAGE_URL = "https://image.tmdb.org/t/p/w500"



# Initialize Flask app and Bootstrap
app = Flask(__name__)
app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
Bootstrap5(app)

# CREATE DB
class Base(DeclarativeBase):
  pass

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///top-movies.db"
db = SQLAlchemy(model_class=Base)
db.init_app(app)


# CREATE MOVIE TABLE
class Movie(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(unique=True)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    description: Mapped[str] = mapped_column(String(250), nullable=False)
    rating: Mapped[float] = mapped_column(Float, nullable=True)
    ranking: Mapped[int] = mapped_column(Integer, nullable=True)
    review: Mapped[str]  = mapped_column(String(250), nullable=True)
    img_url: Mapped[str] = mapped_column(String(250), nullable=False)



# CREATE TABLE
with app.app_context():
    db.create_all()

# Edit Movie Form
class RateMovieForm(FlaskForm):
    rating = FloatField('Your Rating out of 10', validators=[DataRequired()])
    review = StringField('Your Review', validators=[DataRequired()])
    submit = SubmitField('Done')



# Find movie form
class FindMovieForm(FlaskForm):
    title = StringField('Movie Title', validators=[DataRequired()])
    submit = SubmitField('Add Movie')



@app.route("/")
def home():
    result = db.session.execute(db.select(Movie).order_by(Movie.rating))
    all_movies = result.scalars().all()

    for i in range(len(all_movies)):
        all_movies[i].ranking = len(all_movies) - i
    db.session.commit()

    return render_template("index.html", movies=all_movies)


# Edit Movie rating and review
@app.route("/edit/<int:movie_id>", methods=['GET', 'POST'])
def edit(movie_id):
     form = RateMovieForm()
     if form.validate_on_submit():
            movie = db.session.execute(db.select(Movie).where(Movie.id == movie_id)).scalar()
            movie.rating = form.rating.data
            movie.review = form.review.data
            db.session.commit()
            return redirect(url_for('home'))
     return render_template("edit.html", form=form)

# Delete selected movie by id
@app.route("/delete")
def delete_movie():
        movie_id = request.args.get('movie_id')
        movie = db.get_or_404(Movie, movie_id)
        db.session.delete(movie)
        db.session.commit()
        return redirect(url_for('home'))

# Search for a movie by title via external API and add it to the database
@app.route("/find", methods=['GET','POST'])
def find_movie():
    form = FindMovieForm()
    if form.validate_on_submit():
        url = MOVIE_DB_SEARCH_URL
        params = {
            "query": form.title.data,        }
        headers = {
            "accept": "application/json",
            "Authorization": f"Bearer {MOVIE_DB_API_KEY}"
        }
        response = requests.get(url, params= params ,headers=headers)
        response.raise_for_status()
        movies = response.json()["results"]
        return render_template("select.html", movies = movies)

    return render_template("add.html", form=form)


@app.route("/add", methods=['GET','POST'])
def add_movie():
    movie_id = request.args.get('movie_id')
    url = f"{MOVIE_DB_INFO_URL}/{movie_id}"

    headers = {
            "accept": "application/json",
            "Authorization": f"Bearer {MOVIE_DB_API_KEY}"
        }
    response = requests.get(url, headers=headers)
    data = response.json()
    new_movie = Movie(
        title=data["title"],
        year=int(data["release_date"].split("-")[0]),
        description=data["overview"],
        img_url=f"{MOVIE_DB_IMAGE_URL}{data['poster_path']}"
    )
    db.session.add(new_movie)
    db.session.commit()
    return redirect(url_for('edit', movie_id=new_movie.id))

if __name__ == '__main__':
    app.run(debug=True)
