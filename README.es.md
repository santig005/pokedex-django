# Dashboard Pokédex

[English](README.md) | **Español**

Una página pequeña en Django que descarga los primeros 50 Pokémon de [PokeAPI](https://pokeapi.co/) y los muestra en tablas filtradas.
Es un ejercicio corto de consumo de una API REST: peticiones concurrentes, caché y un mensaje claro cuando la API no responde.

![Tres de las tablas del dashboard: rango de peso, tipo Grass y tipo Flying de más de 10 dm](docs/dashboard.png)

*Parte del dashboard en ejecución, con datos reales de PokeAPI.*

## Qué muestra

| Tabla | Regla en el código |
| --- | --- |
| Todos los Pokémon | ids del 1 al 50 |
| Rango de peso | más de 30 y menos de 80 hg (de 3 a 8 kg); 30 y 80 exactos quedan fuera |
| Tipo Grass | tiene el tipo `grass` |
| Tipo Flying y alto | tiene el tipo `flying` y mide más de 10 dm (1 m) |
| Nombres invertidos | los 50, con el nombre al revés (`bulbasaur` pasa a ser `ruasablub`) |

PokeAPI entrega el peso en hectogramos y la altura en decímetros, y las tablas muestran esos valores tal cual.

## Cómo ejecutarlo

Necesitas Python 3.10 o superior y conexión a internet.

```bash
git clone https://github.com/santig005/pokedex-django.git
cd pokedex-django
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd pokedex
python manage.py runserver
```

Abre <http://127.0.0.1:8000>. Django avisa que hay migraciones sin aplicar; el dashboard no usa la base de datos, así que puedes ignorarlo.

## Cómo funciona

`pokemon/poke_api.py` hace una petición por Pokémon, de a cinco a la vez y con un tiempo límite de 5 segundos cada una. El resultado queda un día en la caché de Django. Si falla alguna petición, no se guarda nada y la página responde con estado 503 y un mensaje, en lugar de mostrar tablas incompletas. `pokemon/views.py` aplica los filtros.

Tiempo de carga de la página, medido una vez en una conexión doméstica:

| | Tiempo |
| --- | --- |
| Versión original, secuencial, en cada visita | unos 20 s |
| Primera visita ahora | unos 3 s |
| Visitas siguientes, desde la caché | menos de 0,05 s |

## Pruebas

```bash
python manage.py test
```

Ejecútalo desde la carpeta `pokedex`. Las nueve pruebas reemplazan PokeAPI por datos falsos, así que no necesitan red. Cubren los filtros y sus límites, la caché y el caso en que la API no responde.

## Configuración

Para uso local, todas las variables son opcionales.

| Variable | Valor por defecto | Para qué sirve |
| --- | --- | --- |
| `DJANGO_DEBUG` | `true` | Ponla en `false` fuera de desarrollo |
| `DJANGO_SECRET_KEY` | un valor solo para desarrollo | Obligatoria si debug está apagado |
| `DJANGO_ALLOWED_HOSTS` | vacío | Nombres de host separados por comas |

## Limitaciones

- Los filtros están fijos en el código; la página no tiene buscador ni controles.
- La caché vive en el proceso del servidor, así que al reiniciarlo se descargan los datos otra vez.
- El modelo `Pokemon` existe, pero nada lo usa.
- Bootstrap y el logo se cargan desde sitios externos.

## Créditos

Datos de [PokeAPI](https://pokeapi.co/), una API pública y gratuita. Pokémon y los nombres de sus personajes son marcas registradas de Nintendo; este proyecto no está afiliado a Nintendo ni a PokeAPI.
