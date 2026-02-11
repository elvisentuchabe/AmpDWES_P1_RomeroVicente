from flask import request, Blueprint
from flask_restful import Api, Resource
from marshmallow import ValidationError

from .schemas import FilmSchema
from ..models import Film, Actor
from app.common.error_handling import ObjectNotFound

films_v1_0_bp = Blueprint('films_v1_0_bp', __name__)
film_schema = FilmSchema()
api = Api(films_v1_0_bp)

class FilmListResource(Resource):
    def get(self):
        films = Film.get_all()
        result = film_schema.dump(films, many=True)
        return result
    
    def post(self):
        data = request.get_json()
        try:
            film_dict = film_schema.load(data)
        except ValidationError as err:
            return err.messages, 400

        film = Film(
            title=film_dict['title'],
            length=film_dict['length'],
            year=film_dict['year'],
            director=film_dict['director']
        )
        
        for actor_data in film_dict.get('actors', []):
            film.actors.append(Actor(name=actor_data['name']))
            
        film.save()
        resp = film_schema.dump(film)
        return resp, 201

class FilmResource(Resource):
    def get(self, film_id):
        film = Film.get_by_id(film_id)
        if film is None:
            raise ObjectNotFound('La película no existe')
        resp = film_schema.dump(film)
        return resp

    def put(self, film_id):
        film = Film.get_by_id(film_id)
        if film is None:
            raise ObjectNotFound('La película no existe')
        
        data = request.get_json()
        try:
            film_dict = film_schema.load(data, partial=True)
        except ValidationError as err:
            return err.messages, 400
            
        film.title = film_dict.get('title', film.title)
        film.length = film_dict.get('length', film.length)
        film.year = film_dict.get('year', film.year)
        film.director = film_dict.get('director', film.director)
        
        if 'actors' in film_dict:
            film.actors = []
            for actor_data in film_dict['actors']:
                film.actors.append(Actor(name=actor_data['name']))
        
        film.save()
        return film_schema.dump(film), 200

    def delete(self, film_id):
        """Escenario 9.4: Eliminación (Ampliación)"""
        film = Film.get_by_id(film_id)
        if film is None:
            raise ObjectNotFound('La película no existe')
        
        film.delete()
        return '', 204

api.add_resource(FilmListResource, '/api/v1.0/films/', endpoint='film_list_resource')
api.add_resource(FilmResource, '/api/v1.0/films/<int:film_id>', endpoint='film_resource')