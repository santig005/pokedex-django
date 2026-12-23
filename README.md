# Pokédex dashboard

**English** | [Español](README.es.md)

A small Django page that downloads the first 50 Pokémon from [PokeAPI](https://pokeapi.co/) and shows them in filtered tables.
A short exercise in consuming a REST API: concurrent requests, caching, and a clear message when the API is down.

![Three of the dashboard's tables: weight range, Grass type, and tall Flying type](docs/dashboard.png)

*Part of the running dashboard with live PokeAPI data. The interface is in Spanish.*

## What it shows

| Table | Rule in the code |
| --- | --- |
| All Pokémon | ids 1 to 50 |
| Weight range | more than 30 and less than 80 hg (3 to 8 kg); 30 and 80 themselves are excluded |
| Grass type | has the type `grass` |
| Tall Flying type | has the type `flying` and is taller than 10 dm (1 m) |
| Reversed names | all 50, with the name backwards (`bulbasaur` becomes `ruasablub`) |

PokeAPI gives weight in hectograms and height in decimetres, and the tables show those raw values.

## Run it

Needs Python 3.10 or newer and an internet connection.

```bash
git clone https://github.com/santig005/pokedex-django.git
cd pokedex-django
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd pokedex
python manage.py runserver
```

Open <http://127.0.0.1:8000>. Django warns about unapplied migrations; the dashboard does not use the database, so you can ignore it.

## How it works

`pokemon/poke_api.py` makes one request per Pokémon, five at a time, each with a 5-second timeout. The result stays in Django's cache for a day. If any request fails, nothing is cached and the page answers with status 503 and a message instead of incomplete tables. `pokemon/views.py` applies the filters.

Page load time, measured once on a home connection:

| | Time |
| --- | --- |
| Original version, sequential, on every visit | about 20 s |
| First visit now | about 3 s |
| Later visits, from the cache | under 0.05 s |

## Tests

```bash
python manage.py test
```

Run it from the `pokedex` folder. The nine tests replace PokeAPI with fake data, so they need no network. They cover the filters and their limits, the cache, and the API-down case.

## Configuration

Every variable is optional for local use.

| Variable | Default | Purpose |
| --- | --- | --- |
| `DJANGO_DEBUG` | `true` | Set to `false` outside development |
| `DJANGO_SECRET_KEY` | a development-only value | Required when debug is off |
| `DJANGO_ALLOWED_HOSTS` | empty | Comma-separated host names |

## Limitations

- The filters are fixed in the code; the page has no search or controls.
- The cache lives in the server process, so a restart downloads the data again.
- The `Pokemon` model exists but nothing uses it.
- Bootstrap and the logo load from external sites.

## Credits

Data from [PokeAPI](https://pokeapi.co/), a free public API. Pokémon and its character names are trademarks of Nintendo; this project is not affiliated with Nintendo or PokeAPI.
