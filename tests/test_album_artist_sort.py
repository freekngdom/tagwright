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
