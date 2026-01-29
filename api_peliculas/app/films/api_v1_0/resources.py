from flask import request, Blueprint
from flask_restful import Api, Resource
from .schemas import FilmSchema
from ..models import Film, Actor
from app.common.error_handling import ObjectNotFound

# Definimos el Blueprint primero
films_v1_0_bp = Blueprint('films_v1_0_bp', __name__)
film_schema = FilmSchema()

# La inicialización de la API se asocia al blueprint
api = Api(films_v1_0_bp)

class FilmListResource(Resource):
    def get(self):
        """Escenario 9.2: Lectura de Colecciones"""
        films = Film.get_all()
        result = film_schema.dump(films, many=True)
        return result
    
    def post(self):
        """Escenario 9.1: Creación de Recursos"""
        data = request.get_json()
        film_dict = film_schema.load(data)
        
        film = Film(
            title=film_dict['title'],
            length=film_dict['length'],
            year=film_dict['year'],
            director=film_dict['director']
        )
        
        # Procesar la lista de actores anidados
        for actor_data in film_dict.get('actors', []):
            film.actors.append(Actor(name=actor_data['name']))
            
        film.save()
        resp = film_schema.dump(film)
        return resp, 201

class FilmResource(Resource):
    def get(self, film_id):
        """Lectura de un recurso individual"""
        film = Film.get_by_id(film_id)
        if film is None:
            raise ObjectNotFound('La película no existe') # Lanza el 404 personalizado
        resp = film_schema.dump(film)
        return resp

    def put(self, film_id):
        """Escenario 9.3: Actualización (Ampliación)"""
        film = Film.get_by_id(film_id)
        if film is None:
            raise ObjectNotFound('La película no existe')
        
        data = request.get_json()
        # Usamos partial=True por si no se envían todos los campos
        film_dict = film_schema.load(data, partial=True)
        
        # Actualización de campos básicos
        film.title = film_dict.get('title', film.title)
        film.length = film_dict.get('length', film.length)
        film.year = film_dict.get('year', film.year)
        film.director = film_dict.get('director', film.director)
        
        # Actualización de actores (reemplazo total)
        if 'actors' in film_dict:
            film.actors = [] # La cascada 'delete-orphan' los borra de la DB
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

# Registro de rutas al final para evitar problemas de inicialización
api.add_resource(FilmListResource, '/api/v1.0/films/', endpoint='film_list_resource')
api.add_resource(FilmResource, '/api/v1.0/films/<int:film_id>', endpoint='film_resource')