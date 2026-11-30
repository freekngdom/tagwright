"""Sort Album Artist: a user-owned album field, filled from MusicBrainz when empty (ADR 0112)."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from mutagen.flac import FLAC

import app as tagwright

from .test_import_titles import MB, MB_ID, mb_apply


def test_sort_names_follow_the_credit_with_join_phrases() -> None:
	credit = [
		{'name': 'Paul Simon', 'joinphrase': ' & ', 'artist': {'sort-name': 'Simon, Paul'}},
		{'name': 'Art Garfunkel', 'artist': {'sort-name': 'Garfunkel, Art'}},
	]
	assert tagwright.mb_sort_names(credit) == 'Simon, Paul & Garfunkel, Art'
	assert tagwright.mb_sort_names([{'name': 'No Sort', 'artist': {}}]) == 'No Sort'
	assert tagwright.mb_sort_names(None) == ''


def test_the_field_is_written_and_removed(client: TestClient, album: Path) -> None:
	def post(value: str) -> None:
		r = client.post(
			'/api/tags',
			json={'path': str(album), 'fields': {'ALBUMARTISTSORT': value}, 'tracks': []},
		)
		assert r.status_code == 200, r.text

	post('Taylor, James')
	assert all(FLAC(f)['ALBUMARTISTSORT'] == ['Taylor, James'] for f in album.glob('*.flac'))
	fields = client.get('/api/tags', params={'path': str(album)}).json()['fields']
	assert fields['ALBUMARTISTSORT'] == 'Taylor, James'
	post('')
	assert all('ALBUMARTISTSORT' not in FLAC(f) for f in album.glob('*.flac'))


@pytest.fixture
def mb_sorted(monkeypatch: pytest.MonkeyPatch) -> None:
	monkeypatch.setitem(tagwright.mb_releases, MB_ID, {**MB, 'artist_sort': 'Artist, Test'})


def test_apply_fills_an_empty_sort_name(client: TestClient, album: Path, mb_sorted: None) -> None:
	mb_apply(client, album)
	assert all(FLAC(f)['ALBUMARTISTSORT'] == ['Artist, Test'] for f in album.glob('*.flac'))


def test_apply_keeps_a_sort_name_that_is_set(
	client: TestClient, album: Path, mb_sorted: None
) -> None:
	for f in album.glob('*.flac'):
		a = FLAC(f)
		a['ALBUMARTISTSORT'] = ['Mine']
		a.save()
	mb_apply(client, album)
	assert all(FLAC(f)['ALBUMARTISTSORT'] == ['Mine'] for f in album.glob('*.flac'))


def sort_items(s: dict) -> list[str]:
	return [m['label'] for m in s['missing'] if m.get('action') == 'album']


@pytest.fixture
def known_sorts(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> dict[str, str]:
	sorts: dict[str, str] = {}
	monkeypatch.setattr(tagwright, 'mb_sorts', sorts)
	monkeypatch.setattr(tagwright, 'MB_SORTS_FILE', tmp_path / 'mb-sort-names.json')
	return sorts


def retag(album: Path, **tags: str) -> None:
	for f in album.glob('*.flac'):
		a = FLAC(f)
		for k, v in tags.items():
			if v:
				a[k] = [v]
			elif k in a:
				del a[k]
		a.save()


def test_a_missing_sort_artist_is_an_optional_item(
	album: Path, known_sorts: dict[str, str]
) -> None:
	"""ADR 0116: it shows on the summary, but the album stays fixed."""
	assert sort_items(tagwright.fresh_summary(album)) == []
	retag(album, ALBUMARTISTSORT='')
	s = tagwright.fresh_summary(album)
	assert sort_items(s) == ['No sort artist']
	assert s['missing'][-1]['optional'] and s['missing'][-1]['count'] == 2
	assert s['status'] == 'fixed'


def test_a_sort_artist_that_differs_from_musicbrainz(
	album: Path, known_sorts: dict[str, str]
) -> None:
	retag(album, MUSICBRAINZ_ALBUMID=MB_ID)
	assert sort_items(tagwright.fresh_summary(album)) == []  # nothing known yet
	known_sorts[MB_ID] = 'Artist, Test'
	assert sort_items(tagwright.get_summary(album)) == []  # the same
	known_sorts[MB_ID] = 'Other, An'
	s = tagwright.get_summary(album)  # no file is read again: the check is made when served
	assert sort_items(s) == ['Sort artist differs']
	assert s['missing'][-1]['note'] == 'MusicBrainz: Other, An'
	assert s['status'] == 'fixed'
	assert sort_items(tagwright.stored_summary(album)) == []


def test_the_background_pass_learns_sort_names(
	monkeypatch: pytest.MonkeyPatch, album: Path, known_sorts: dict[str, str]
) -> None:
	lib = tagwright.INGEST / 'Test Artist-Test Album'
	album.rename(lib)
	retag(lib, MUSICBRAINZ_ALBUMID=MB_ID.upper())
	monkeypatch.setattr(tagwright, 'library_signatures', lambda: {lib.name: ()})
	tagwright.fresh_summary(lib)
	asked: list[str] = []

	def fake(path: str, **params: str) -> dict:
		asked.append(path)
		return {'artist-credit': [{'name': 'An Other', 'artist': {'sort-name': 'Other, An'}}]}

	monkeypatch.setattr(tagwright, 'musicbrainz', fake)
	assert tagwright.fill_mb_sorts() == 1
	assert asked == [f'/release/{MB_ID}']
	assert tagwright.fill_mb_sorts() == 0  # known now: not asked again
	assert sort_items(tagwright.get_summary(lib)) == ['Sort artist differs']
	assert tagwright.MB_SORTS_FILE.exists()


def test_the_sort_endpoint_uses_the_known_name_first(
	client: TestClient, monkeypatch: pytest.MonkeyPatch, known_sorts: dict[str, str]
) -> None:
	"""ADR 0117: a remembered name without a request, else one light lookup that is then remembered."""
	asked: list[dict] = []

	def fake(path: str, **params: str) -> dict:
		asked.append(params)
		return {'artist-credit': [{'name': 'An Other', 'artist': {'sort-name': 'Other, An'}}]}

	monkeypatch.setattr(tagwright, 'musicbrainz', fake)
	r = client.get('/api/musicbrainz/sort', params={'id': MB_ID.upper()})
	assert r.json() == {'artist_sort': 'Other, An'}
	assert asked == [{'inc': 'artist-credits'}]
	assert known_sorts[MB_ID] == 'Other, An'
	assert (
		client.get('/api/musicbrainz/sort', params={'id': MB_ID}).json()['artist_sort']
		== 'Other, An'
	)
	assert len(asked) == 1
	assert client.get('/api/musicbrainz/sort', params={'id': 'nope'}).status_code == 400


def test_the_sort_endpoint_answers_empty_for_an_unknown_release(
	client: TestClient, monkeypatch: pytest.MonkeyPatch, known_sorts: dict[str, str]
) -> None:
	def gone(path: str, **params: str) -> dict:
		raise tagwright.HTTPException(404, 'Not Found')

	monkeypatch.setattr(tagwright, 'musicbrainz', gone)
	assert client.get('/api/musicbrainz/sort', params={'id': MB_ID}).json() == {'artist_sort': ''}
	assert known_sorts[MB_ID] == ''
