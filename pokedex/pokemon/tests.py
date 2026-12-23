from unittest.mock import Mock, patch

import requests
from django.core.cache import cache
from django.test import SimpleTestCase

# id: (nombre, tipos, altura en dm, peso en hg). Valores inventados para probar los límites.
FAKE_POKEMON = {
    1: ("bulbasaur", ["grass", "poison"], 7, 69),
    2: ("limit-low", ["normal"], 5, 30),
    3: ("limit-high", ["normal"], 5, 80),
    4: ("just-inside", ["normal"], 5, 31),
    5: ("short-bird", ["normal", "flying"], 10, 300),
    6: ("tall-bird", ["normal", "flying"], 11, 300),
    7: ("tall-not-bird", ["fire"], 17, 905),
}


def fake_get(session, url, **kwargs):
    pokemon_id = int(url.rsplit("/", 1)[1])
    name, types, height, weight = FAKE_POKEMON[pokemon_id]
    response = Mock(status_code=200)
    response.json.return_value = {
        "id": pokemon_id,
        "name": name,
        "types": [{"type": {"name": t}} for t in types],
        "height": height,
        "weight": weight,
    }
    return response


def fake_get_with_one_error(session, url, **kwargs):
    if url.endswith("/4"):
        response = requests.Response()
        response.status_code = 500
        return response
    return fake_get(session, url, **kwargs)


def names(pokemon_list):
    return [p["name"] for p in pokemon_list]


@patch("pokemon.poke_api.POKEMON_IDS", list(FAKE_POKEMON))
class DashboardTests(SimpleTestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)

    def get_dashboard(self, side_effect=fake_get):
        with patch("requests.Session.get", autospec=True, side_effect=side_effect) as get:
            response = self.client.get("/")
        return response, get

    def test_lists_every_pokemon_in_id_order(self):
        response, _ = self.get_dashboard()
        self.assertEqual(response.status_code, 200)
        self.assertEqual([p["id"] for p in response.context["all_pokemon"]], list(FAKE_POKEMON))

    def test_weight_filter_excludes_both_limits(self):
        response, _ = self.get_dashboard()
        self.assertEqual(names(response.context["filtered_weight"]), ["bulbasaur", "just-inside"])

    def test_grass_filter(self):
        response, _ = self.get_dashboard()
        self.assertEqual(names(response.context["grass_type"]), ["bulbasaur"])

    def test_flying_filter_needs_height_over_10(self):
        response, _ = self.get_dashboard()
        self.assertEqual(names(response.context["flying_type"]), ["tall-bird"])

    def test_reversed_names_are_shown(self):
        response, _ = self.get_dashboard()
        self.assertContains(response, "ruasablub")

    def test_second_visit_uses_the_cache(self):
        _, first = self.get_dashboard()
        self.assertEqual(first.call_count, len(FAKE_POKEMON))
        response, second = self.get_dashboard()
        self.assertEqual(response.status_code, 200)
        second.assert_not_called()

    def test_every_request_has_a_timeout(self):
        _, get = self.get_dashboard()
        self.assertTrue(all(call.kwargs.get("timeout") for call in get.call_args_list))

    def test_api_down_shows_a_message(self):
        with self.assertLogs("pokemon.views", "WARNING"):
            response, _ = self.get_dashboard(side_effect=requests.ConnectionError("down"))
        self.assertContains(response, "No se pudo consultar PokeAPI", status_code=503)
        self.assertNotContains(response, "<table", status_code=503)

    def test_a_failed_request_is_not_cached(self):
        with self.assertLogs("pokemon.views", "WARNING"):
            response, _ = self.get_dashboard(side_effect=fake_get_with_one_error)
        self.assertEqual(response.status_code, 503)

        response, _ = self.get_dashboard()
        self.assertEqual(response.status_code, 200)
