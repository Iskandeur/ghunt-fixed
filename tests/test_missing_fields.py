import asyncio
import json

from ghunt.apis.peoplepa import PeoplePaHttp
from ghunt.parsers import people as people_parser
from ghunt.parsers.people import PersonPhoto


def run(coro):
    return asyncio.run(coro)


def test_profile_photo_without_url_is_default_and_makes_no_request(monkeypatch):
    async def boom(*a, **k):
        raise AssertionError("must not fetch an image when there is no URL")

    monkeypatch.setattr(people_parser, "is_default_profile_pic", boom)
    photo = PersonPhoto()
    run(photo._scrape(None, {"metadata": {"container": "PROFILE"}}, "profile_photo"))
    assert photo.isDefault is True
    assert photo.url == ""
    assert photo.flathash is None


def test_profile_photo_with_url_still_hashes(monkeypatch):
    async def fake(client, url):
        return False, "abc"

    monkeypatch.setattr(people_parser, "is_default_profile_pic", fake)
    photo = PersonPhoto()
    run(photo._scrape(None, {"url": "https://x/y=s100"}, "profile_photo"))
    assert (photo.url, photo.isDefault, photo.flathash) == ("https://x/y=s100", False, "abc")


def test_cover_photo_without_image_url_does_not_crash():
    photo = PersonPhoto()
    run(photo._scrape(None, {"isDefault": True}, "cover_photo"))
    assert photo.url == ""
    assert photo.isDefault is True


class _Resp:
    def __init__(self, payload):
        self.text = json.dumps(payload)


def _lookup(monkeypatch, payload):
    api = PeoplePaHttp.__new__(PeoplePaHttp)
    monkeypatch.setattr(api, "_load_endpoint", lambda *a, **k: None, raising=False)

    async def fake_query(*a, **k):
        return _Resp(payload)

    monkeypatch.setattr(api, "_query", fake_query, raising=False)
    return run(api.people_lookup(None, "someone@example.com", params_template="just_gaia_id"))


def test_people_lookup_without_people_key_reports_not_found(monkeypatch):
    for payload in ({"error": {"code": 403}}, {"people": {}}, {}):
        found, person = _lookup(monkeypatch, payload)
        assert found is False


def test_people_lookup_with_people_key_still_parses(monkeypatch):
    found, person = _lookup(monkeypatch, {"people": {"c0123": {"personId": "42"}}})
    assert found is True
    assert person.personId == "42"
