"""Tests for BandcampParsers."""

import pytest

from bandcamp_async_api import (
    BCArtist,
    FanItem,
    FeedResponse,
    FeedStory,
    FeedTrack,
    FollowingItem,
    SearchResultAlbum,
    SearchResultArtist,
    SearchResultTrack,
)
from bandcamp_async_api.parsers import BandcampParsers


class TestBandcampParsers:
    """Test BandcampParsers functionality."""

    @pytest.fixture
    def parsers(self):
        """Create a BandcampParsers instance."""
        return BandcampParsers()

    def test_parse_search_result_item_artist(self, parsers):
        """Test parsing artist search result."""
        data = {
            "type": "b",
            "id": 123,
            "name": "Test Artist",
            "url": "https://testartist.bandcamp.com",
            "location": "Test City",
            "is_label": False,
            "tag_names": ["electronic", "ambient"],
            "img_id": 456,
            "genre_name": "Electronic",
        }

        # noinspection PyTypeChecker
        result: SearchResultArtist = parsers.parse_search_result_item(data)

        assert result.type == "artist"
        assert result.id == data['id']
        assert result.name == data['name']
        assert result.url == data['url']
        assert result.location == data['location']
        assert result.is_label is data['is_label']
        assert result.tags == data['tag_names']
        assert (
            result.image_url == f"https://f4.bcbits.com/img/000{data['img_id']}_0.png"
        )
        assert result.genre == data['genre_name']

    def test_parse_search_result_item_album(self, parsers):
        """Test parsing album search result."""
        data = {
            "type": "a",
            "id": 789,
            "name": "Test Album",
            "url": "https://testartist.bandcamp.comhttps://testartist.bandcamp.com/album/test-album",
            "band_id": 123,
            "band_name": "Test Artist",
            "art_id": 101112,
        }

        # noinspection PyTypeChecker,DuplicatedCode
        result: SearchResultAlbum = parsers.parse_search_result_item(data)

        assert result.type == "album"
        assert result.id == data['id']
        assert result.name == data['name']
        assert result.url == "https://testartist.bandcamp.com/album/test-album"
        assert result.artist_id == data['band_id']
        assert result.artist_name == data['band_name']
        assert result.artist_url == "https://testartist.bandcamp.com"
        assert result.image_url == f"https://f4.bcbits.com/img/a{data['art_id']}_0.png"

    def test_parse_search_result_item_track(self, parsers):
        """Test parsing track search result."""
        data = {
            "type": "t",
            "id": 131415,
            "name": "Test Track",
            "url": "https://testartist.bandcamp.comhttps://testartist.bandcamp.com/track/test-track",
            "band_id": 123,
            "band_name": "Test Artist",
            "album_name": "Test Album",
            "album_id": 789,
            "art_id": 101112,
        }

        # noinspection PyTypeChecker,DuplicatedCode
        result: SearchResultTrack = parsers.parse_search_result_item(data)

        assert result.type == "track"
        assert result.id == data['id']
        assert result.name == data['name']
        assert result.url == "https://testartist.bandcamp.com/track/test-track"
        assert result.artist_id == data['band_id']
        assert result.artist_name == data['band_name']
        assert result.album_name == data['album_name']
        assert result.album_id == data['album_id']
        assert result.artist_url == "https://testartist.bandcamp.com"
        assert result.image_url == f"https://f4.bcbits.com/img/a{data['art_id']}_0.png"

    @pytest.mark.parametrize(
        ("item_type", "image_key"),
        [("b", "img_id"), ("a", "art_id"), ("t", "art_id")],
    )
    @pytest.mark.parametrize(
        "image_id",
        [
            pytest.param(None, id="key-none"),
            pytest.param(0, id="zero"),
            pytest.param(..., id="no-key"),
        ],
    )
    def test_parse_search_result_without_image(
        self, parsers, item_type, image_key, image_id
    ):
        """A search result without an image gets None, not a URL that answers 404."""
        data = {
            "type": item_type,
            "id": 999,
            "name": "No Image",
            "url": "https://noimage.bandcamp.comhttps://noimage.bandcamp.com/album/x",
            "band_id": 123,
            "band_name": "No Image",
        }
        if image_id is not ...:
            data[image_key] = image_id

        result = parsers.parse_search_result_item(data)

        assert result.image_url is None

    def test_parse_search_result_item_unknown_type(self, parsers):
        """Test parsing unknown search result type."""
        data = {
            "type": "x",
            "id": 999,
            "name": "Unknown Item",
            "url": "https://example.com",
        }
        result: None = parsers.parse_search_result_item(data)
        assert result is None

    def test_parse_artist(self, parsers):
        """Test parsing artist data."""
        data = {
            "id": 123,
            "name": "Test Artist",
            "bandcamp_url": "https://testartist.bandcamp.com",
            "location_text": "Test City, Country",
            "bio_image_id": 456,
            "bio": "Test artist biography",
            "tags": [{"name": "electronic"}, {"name": "ambient"}],
            "genre_name": "Electronic",
            "band": {"is_label": False},
        }

        artist: BCArtist = parsers.parse_artist(data)

        assert artist.id == data['id']
        assert artist.name == data['name']
        assert artist.url == data['bandcamp_url']
        assert artist.location == data['location_text']
        assert (
            artist.image_url
            == f"https://f4.bcbits.com/img/000{data['bio_image_id']}_0.png"
        )
        assert artist.is_label is data['band']['is_label']  # ty:ignore[invalid-argument-type, non-subscriptable]
        assert artist.bio == data['bio']
        assert artist.tags == [tag['name'] for tag in data['tags']]  # ty:ignore[non-subscriptable, not-iterable, invalid-argument-type]
        assert artist.genre == data['genre_name']

    def test_parse_album(self, parsers):
        """Test parsing album data."""
        # noinspection DuplicatedCode
        data = {
            "id": 789,
            "title": "Test Album",
            "bandcamp_url": "https://testartist.bandcamp.com/album/test-album",
            "art_id": 101112,
            "release_date": 1640995200,
            "price": 10.0,
            "currency": "USD",
            "is_preorder": False,
            "is_purchasable": True,
            "is_set_price": True,
            "about": "Test album description",
            "credits": "Test credits",
            "tags": [{"name": "electronic"}, {"name": "ambient"}],
            "num_downloadable_tracks": 10,
            "tracks": [
                {
                    "track_id": 131415,
                    "title": "Test Track 1",
                    "duration": 180,
                    "track_num": 1,
                    "streaming_url": {"mp3-128": "https://example.com/track1.mp3"},
                    "has_lyrics": True,
                    "is_streamable": True,
                },
                {
                    "track_id": 161718,
                    "title": "Test Track 2",
                    "duration": 200,
                    "track_num": 2,
                    "streaming_url": {"mp3-128": "https://example.com/track2.mp3"},
                    "is_streamable": True,
                },
            ],
            "band": {"band_id": 123, "name": "Test Artist", "location": "Test City"},
            "tralbum_artist": "Test Artist",
        }

        album = parsers.parse_album(data)

        assert album.id == data['id']
        assert album.title == data['title']
        # `artist` always represents the page-owning band — never the
        # per-album performer credit. When the API's `tralbum_artist`
        # equals the band's name (album by the band itself) both
        # `artist.name` and `tralbum_artist` carry the same string.
        assert album.artist.name == "Test Artist"
        assert album.tralbum_artist == "Test Artist"
        assert album.url == data['bandcamp_url']
        assert album.art_url == f"https://f4.bcbits.com/img/a{data['art_id']}_0.jpg"
        assert album.release_date == data['release_date']
        assert album.price == {"currency": data['currency'], "amount": data['price']}
        assert album.is_free is (data['price'] == 0)
        assert album.is_preorder is data['is_preorder']
        assert album.is_purchasable is data['is_purchasable']
        assert album.is_set_price is data['is_set_price']
        assert album.about == data['about']
        assert album.credits == data['credits']
        # noinspection PyTypeChecker
        assert album.tags == [tag['name'] for tag in data['tags']]  # ty:ignore[non-subscriptable, invalid-argument-type, not-iterable]
        assert album.total_tracks == data['num_downloadable_tracks']
        assert len(album.tracks) == len(data['tracks'])  # ty:ignore[invalid-argument-type]
        assert album.tracks[0].has_lyrics is True
        assert album.tracks[1].has_lyrics is False
        # noinspection PyTypeChecker
        assert album.tracks[0].title == data['tracks'][0]['title']  # ty:ignore[non-subscriptable, invalid-argument-type]
        # noinspection PyTypeChecker
        assert album.tracks[1].title == data['tracks'][1]['title']  # ty:ignore[non-subscriptable, invalid-argument-type]
        assert album.type == "album"

    def test_parse_album_label_release_distinguishes_band_from_performer(self, parsers):
        """Label release: artist = page owner, tralbum_artist = performer."""
        data = {
            "id": 1938115920,
            "title": "Combined Minds",
            "bandcamp_url": "https://audiophob.bandcamp.com/album/combined-minds",
            "art_id": 2825942492,
            # The Bandcamp page belongs to the label "audiophob", but the
            # actual performer of this release is the artist "Mortaja".
            "band": {"band_id": 441379041, "name": "audiophob", "is_label": False},
            "tralbum_artist": "Mortaja",
            "tracks": [],
        }

        album = parsers.parse_album(data)

        assert album.artist.name == "audiophob"
        assert album.artist.id == 441379041
        assert album.tralbum_artist == "Mortaja"

    def test_parse_album_no_tralbum_artist(self, parsers):
        """When the API didn't set tralbum_artist, the field is None."""
        data = {
            "id": 1,
            "title": "Bare Album",
            "band": {"band_id": 7, "name": "Solo Performer"},
            "tracks": [],
        }

        album = parsers.parse_album(data)

        assert album.artist.name == "Solo Performer"
        assert album.tralbum_artist is None

    def test_parse_track(self, parsers):
        """Test parsing track data."""
        data = {
            "id": 131415,
            "title": "Test Track",
            "bandcamp_url": "https://testartist.bandcamp.com/track/test-track",
            "tracks": [
                {
                    "title": "Test Track",
                    "duration": 180,
                    "track_num": 1,
                    "streaming_url": {"mp3-128": "https://example.com/track.mp3"},
                    "has_lyrics": True,
                }
            ],
            "band": {"band_id": 123, "name": "Test Artist"},
            "tralbum_artist": "Test Artist",
        }

        track = parsers.parse_track(data)

        assert track.id == data['id']
        assert track.title == data['title']
        assert track.album is None  # Single tracks don't have album context
        assert track.url == data['bandcamp_url']
        assert track.duration == data['tracks'][0]['duration']  # ty:ignore[non-subscriptable, invalid-argument-type]
        assert track.streaming_url == data['tracks'][0]['streaming_url']  # ty:ignore[non-subscriptable, invalid-argument-type]
        assert track.track_number == data['tracks'][0]['track_num']  # ty:ignore[non-subscriptable, invalid-argument-type]
        assert track.has_lyrics is True
        assert track.lyrics is None  # the API never sends the text itself
        assert track.type == "track"
        # `artist` is the page-owning band; `tralbum_artist` is the
        # explicit performer credit. They happen to match here because
        # this fixture is by the band itself.
        assert track.artist.name == "Test Artist"
        assert track.tralbum_artist == "Test Artist"

    def test_parse_track_carries_its_album(self, parsers):
        """A track fetched on its own names its album and art from the payload."""
        data = {
            "id": 2895943041,
            "title": "Metsubushi",
            "album_id": 1897282681,
            "album_title": "Mecha Cuts Vol.1",
            "art_id": 3585401589,
            "band": {"band_id": 468094912, "name": "MICROMECHA"},
        }

        track = parsers.parse_track(data)

        assert track.album is None
        assert track.album_id == 1897282681
        assert track.album_title == "Mecha Cuts Vol.1"
        assert track.art_url == "https://f4.bcbits.com/img/a3585401589_0.jpg"

    def test_parse_track_single_has_no_album(self, parsers):
        """A standalone single keeps its art but names no album."""
        data = {
            "id": 1160829490,
            "title": "Baby Teeth (Single)",
            "album_id": None,
            "album_title": None,
            "art_id": 2403990676,
            "band": {"band_id": 123, "name": "Test Artist"},
        }

        track = parsers.parse_track(data)

        assert track.album_id is None
        assert track.album_title is None
        assert track.art_url == "https://f4.bcbits.com/img/a2403990676_0.jpg"

    @pytest.mark.parametrize(
        "inline_album_id",
        [
            pytest.param(789, id="payload-names-the-album"),
            pytest.param(None, id="no-key"),
        ],
    )
    def test_parse_album_tracks_carry_the_album(self, parsers, inline_album_id):
        """Tracks inside an album take its id, title and art."""
        track_data = {"track_id": 131415, "title": "Test Track 1", "track_num": 1}
        if inline_album_id is not None:
            track_data["album_id"] = inline_album_id
        album = parsers.parse_album(
            {
                "id": 789,
                "title": "Test Album",
                "art_id": 101112,
                "band": {"band_id": 123, "name": "Test Artist"},
                "tracks": [track_data, {"track_id": 161718, "title": "Test Track 2"}],
            }
        )

        for track in album.tracks:
            assert track.album_id == 789
            assert track.album_title == "Test Album"
            assert (
                track.art_url
                == album.art_url
                == "https://f4.bcbits.com/img/a101112_0.jpg"
            )

    def test_parse_album_track_of_another_album_gets_no_title(self, parsers):
        """A track whose payload names another album keeps that id and no title."""
        album = parsers.parse_album(
            {
                "id": 789,
                "title": "Test Album",
                "band": {"band_id": 123, "name": "Test Artist"},
                "tracks": [{"track_id": 131415, "title": "Other", "album_id": 999}],
            }
        )

        assert album.tracks[0].album_id == 999
        assert album.tracks[0].album_title is None

    def test_parse_album_track_with_its_own_cover(self, parsers):
        """A track with its own cover keeps it, and the other tracks take the album's."""
        album = parsers.parse_album(
            {
                "id": 789,
                "title": "Test Album",
                "art_id": 101112,
                "band": {"band_id": 123, "name": "Test Artist"},
                "tracks": [
                    {"track_id": 131415, "title": "Own Cover", "art_id": 192021},
                    {"track_id": 161718, "title": "Album Cover", "art_id": None},
                ],
            }
        )

        assert album.tracks[0].art_url == "https://f4.bcbits.com/img/a192021_0.jpg"
        assert album.tracks[1].art_url == "https://f4.bcbits.com/img/a101112_0.jpg"

    @pytest.mark.parametrize(
        ("track_url", "expected"),
        [
            pytest.param(
                "https://testartist.bandcamp.com/track/own-page",
                "https://testartist.bandcamp.com/track/own-page",
                id="own-page",
            ),
            pytest.param(
                None, "https://testartist.bandcamp.com/album/test-album", id="no-key"
            ),
        ],
    )
    def test_parse_album_track_url(self, parsers, track_url, expected):
        """A track inside an album links to its own page when the payload has one."""
        track_data = {"track_id": 131415, "title": "Test Track 1"}
        if track_url:
            track_data["track_url"] = track_url
        album = parsers.parse_album(
            {
                "id": 789,
                "title": "Test Album",
                "bandcamp_url": "https://testartist.bandcamp.com/album/test-album",
                "band": {"band_id": 123, "name": "Test Artist"},
                "tracks": [track_data],
            }
        )

        assert album.tracks[0].url == expected

    def test_parse_album_single_fallback_names_no_album(self, parsers):
        """A single read through the track fallback does not claim itself as its album."""
        album = parsers.parse_album(
            {
                "id": 1160829490,
                "title": "Baby Teeth (Single)",
                "album_id": None,
                "art_id": 2403990676,
                "band": {"band_id": 123, "name": "Test Artist"},
                "tracks": [
                    {"track_id": 1160829490, "title": "Baby Teeth", "album_id": None}
                ],
            }
        )

        assert album.type == "track"
        assert album.tracks[0].album_id is None
        assert album.tracks[0].album_title is None
        assert album.tracks[0].art_url == "https://f4.bcbits.com/img/a2403990676_0.jpg"

    @pytest.mark.parametrize(
        ("is_preorder", "streamable"),
        [
            pytest.param(False, [True, False, True], id="some-hidden"),
            pytest.param(False, [False, False], id="all-hidden"),
            pytest.param(True, [False, True, False], id="preorder"),
        ],
    )
    def test_parse_album_keeps_hidden_tracks(self, parsers, is_preorder, streamable):
        """Tracks the artist hid from streaming stay in the album, without a stream link."""
        raw_tracks = [
            {
                "track_id": 1000 + num,
                "track_num": num,
                "title": f"Track {num}",
                "duration": 200.5 + num,
                "track_url": f"https://testartist.bandcamp.com/track/track-{num}",
                "is_streamable": is_streamable,
                "streaming_url": (
                    {"mp3-128": f"https://example.com/track{num}.mp3"}
                    if is_streamable
                    else None
                ),
            }
            for num, is_streamable in enumerate(streamable, start=1)
        ]
        album = parsers.parse_album(
            {
                "id": 789,
                "title": "Test Album",
                "is_preorder": is_preorder,
                "band": {"band_id": 123, "name": "Test Artist"},
                "tracks": raw_tracks,
            }
        )

        assert album.is_preorder is is_preorder
        assert [track.id for track in album.tracks] == [
            raw["track_id"] for raw in raw_tracks
        ]
        for track, raw in zip(album.tracks, raw_tracks, strict=True):
            assert track.streaming_url == raw["streaming_url"]
            assert track.track_number == raw["track_num"]
            assert track.duration == raw["duration"]
            assert track.url == raw["track_url"]

    @pytest.mark.parametrize(
        ("bandcamp_url", "artist_url"),
        [
            pytest.param(
                "https://testartist.bandcamp.com/track/test-track",
                "https://testartist.bandcamp.com",
                id="plain-host",
            ),
            pytest.param(
                "https://albumfan.bandcamp.com/track/test-track",
                "https://albumfan.bandcamp.com",
                id="album-prefixed-host",
            ),
        ],
    )
    def test_parse_track_artist_url_is_artist_page(
        self, parsers, bandcamp_url, artist_url
    ):
        """Track artist URL is the artist page, not the track page."""
        data = {
            "id": 131415,
            "title": "Test Track",
            "bandcamp_url": bandcamp_url,
            "band": {"band_id": 123, "name": "Test Artist"},
        }

        track = parsers.parse_track(data)

        assert track.artist.url == artist_url

    @pytest.mark.parametrize(
        ("bandcamp_url", "artist_url"),
        [
            pytest.param(
                "https://testartist.bandcamp.com/album/test-album",
                "https://testartist.bandcamp.com",
                id="plain-host",
            ),
            pytest.param(
                "https://albumfan.bandcamp.com/album/test-album",
                "https://albumfan.bandcamp.com",
                id="album-prefixed-host",
            ),
            # get_album falls back to a track response for a standalone track.
            pytest.param(
                "https://testartist.bandcamp.com/track/test-track",
                "https://testartist.bandcamp.com",
                id="track-fallback",
            ),
        ],
    )
    def test_parse_album_artist_url_is_artist_page(
        self, parsers, bandcamp_url, artist_url
    ):
        """Album artist URL is the artist page, even on an album* host."""
        data = {
            "id": 789,
            "title": "Test Album",
            "bandcamp_url": bandcamp_url,
            "band": {"band_id": 123, "name": "Test Artist"},
        }

        album = parsers.parse_album(data)

        assert album.artist.url == artist_url

    def test_parse_track_without_has_lyrics_key(self, parsers):
        """Older payloads may omit has_lyrics, which then defaults to False."""
        data = {
            "id": 4242,
            "title": "Quiet Cut",
            "tracks": [{"title": "Quiet Cut", "track_num": 1}],
            "band": {"band_id": 123, "name": "Test Artist"},
        }

        track = parsers.parse_track(data)

        assert track.has_lyrics is False

    def test_parse_track_label_release_keeps_both_credits(self, parsers):
        """Standalone label-released tracks: artist = label, tralbum_artist = performer."""
        data = {
            "id": 4242,
            "title": "Single Cut",
            "bandcamp_url": "https://audiophob.bandcamp.com/track/single-cut",
            "tracks": [
                {
                    "title": "Single Cut",
                    "duration": 220,
                    "track_num": 1,
                    "streaming_url": {"mp3-128": "https://example.com/single.mp3"},
                }
            ],
            "band": {"band_id": 441379041, "name": "audiophob", "is_label": False},
            "tralbum_artist": "Mortaja",
        }

        track = parsers.parse_track(data)

        assert track.artist.name == "audiophob"
        assert track.artist.id == 441379041
        assert track.tralbum_artist == "Mortaja"

    def test_parse_collection_item(self, parsers):
        """Test parsing collection item data."""
        data = {
            "item_type": "album",
            "item_id": 789,
            "band_id": 123,
            "tralbum_type": "a",
            "band_name": "Test Artist",
            "item_title": "Test Album",
            "item_url": "https://testartist.bandcamp.com/album/test-album",
            "item_art_id": 101112,
            "num_streamable_tracks": 10,
            "is_purchasable": True,
            "price": {"currency": "USD", "amount": 10.0},
            "token": "1234567890:789",
        }

        item = parsers.parse_collection_item(data)

        assert item.item_type == data['item_type']
        assert item.item_id == data['item_id']
        assert item.band_id == data['band_id']
        assert item.tralbum_type == data['tralbum_type']
        assert item.band_name == data['band_name']
        assert item.item_title == data['item_title']
        assert item.item_url == data['item_url']
        assert item.art_id == data['item_art_id']
        assert item.num_streamable_tracks == data['num_streamable_tracks']
        assert item.is_purchasable is data['is_purchasable']
        assert item.price == data['price']
        assert item.token == data['token']

    def test_parse_collection_item_package(self, parsers):
        """A vinyl or CD purchase names its album apart from its own item_id."""
        data = {
            "item_type": "package",
            "tralbum_type": "a",
            "item_id": 4197129855,
            "tralbum_id": 3846833501,
            "album_id": 3846833501,
            "album_title": "Stand in the Star. A Verse and a Chorus",
            "item_title": "Stand in the Star. A Verse and a Chorus",
            "band_id": 1772311897,
            "band_name": "The Wow! Scenario",
            "band_url": "https://jamesacaster.bandcamp.com",
            "item_art_id": 294895968,
            "featured_track": 1617016206,
            "featured_track_title": "Zacuti!",
            "featured_track_duration": 263.767,
            "featured_track_number": 7,
            "is_preorder": True,
        }

        item = parsers.parse_collection_item(data)

        assert item.item_id == 4197129855
        assert item.tralbum_id == 3846833501
        assert item.album_id == 3846833501
        assert item.album_title == "Stand in the Star. A Verse and a Chorus"
        assert item.art_id == 294895968
        assert item.art_url == "https://f4.bcbits.com/img/a294895968_0.jpg"
        assert item.band_url == "https://jamesacaster.bandcamp.com"
        assert item.is_preorder is True
        assert item.featured_track == 1617016206
        assert item.featured_track_title == "Zacuti!"
        assert item.featured_track_duration == 263.767
        assert item.featured_track_number == 7

    def test_parse_collection_item_single_track(self, parsers):
        """A standalone track in a collection names no album."""
        data = {
            "item_type": "track",
            "tralbum_type": "t",
            "item_id": 3105067265,
            "tralbum_id": 3105067265,
            "album_id": None,
            "album_title": None,
            "band_id": 1942662887,
            "item_art_id": 3133764461,
            "is_preorder": None,
        }

        item = parsers.parse_collection_item(data)

        assert item.tralbum_id == item.item_id
        assert item.album_id is None
        assert item.album_title is None
        assert item.art_url == "https://f4.bcbits.com/img/a3133764461_0.jpg"
        assert item.is_preorder is False

    def test_parse_collection_item_without_token(self, parsers):
        """Test parsing collection item without token field."""
        data = {
            "item_type": "track",
            "item_id": 456,
            "band_id": 123,
            "band_name": "Test Artist",
            "item_title": "Test Track",
        }

        item = parsers.parse_collection_item(data)

        assert item.token is None

    def test_parse_bandcamp_urls(self, parsers):
        """Test parsing Bandcamp URL format."""
        raw_url = (
            "https://artist.bandcamp.comhttps://artist.bandcamp.com/album/album-name"
        )

        artist_url, item_url = parsers._parse_bandcamp_urls(raw_url)

        assert artist_url == "https://artist.bandcamp.com"
        assert item_url == "https://artist.bandcamp.com/album/album-name"

    def test_determine_album_type_album(self, parsers):
        """Test determining album type for regular album."""
        data = {
            "tracks": [
                {"track_id": 1, "is_streamable": True},
                {"track_id": 2, "is_streamable": True},
            ]
        }

        album_type = parsers._determine_album_type(data, is_single_track=False)
        assert album_type == "album"

    def test_determine_album_type_single_track(self, parsers):
        """Test determining album type for single track."""
        data = {"tracks": [{"track_id": 789, "is_streamable": True}], "id": 789}

        album_type = parsers._determine_album_type(data, is_single_track=True)
        assert album_type == "track"

    def test_determine_album_type_album_single(self, parsers):
        """Test determining album type for album-single."""
        data = {
            "item_type": "track",
            "tracks": [{"track_id": 1, "is_streamable": True}],
        }

        album_type = parsers._determine_album_type(data, is_single_track=False)
        assert album_type == "album-single"

    def test_parse_price_info(self, parsers):
        """Test parsing price information."""
        data = {"currency": "USD", "price": 15.99}

        price_info = parsers._parse_price_info(data)
        assert price_info == {"currency": data['currency'], "amount": data['price']}

    def test_parse_price_info_missing(self, parsers):
        """Test parsing price info when fields are missing."""
        data = {}

        price_info = parsers._parse_price_info(data)
        assert price_info is None

    def test_build_art_url_album(self, parsers):
        """Test building art URL for album."""
        art_id = 12345
        expected_url = f"https://f4.bcbits.com/img/a{art_id}_0.jpg"

        url = parsers._build_art_url(art_id, "album")
        assert url == expected_url

    def test_build_art_url_artist(self, parsers):
        """Test building art URL for artist."""
        art_id = 12345
        expected_url = f"https://f4.bcbits.com/img/000{art_id}_0.png"

        url = parsers._build_art_url(art_id, "artist")
        assert url == expected_url

    def test_build_art_url_none(self, parsers):
        """Test building art URL with None art_id."""
        art_id = None

        url = parsers._build_art_url(art_id, "album")
        assert url is None

    def test_parse_artist_from_album(self, parsers):
        """`_parse_artist_from_album` always returns the page-owning band.

        The per-album performer credit (``tralbum_artist``) is exposed
        separately on BCAlbum/BCTrack — see ``test_parse_album_label_release_*``
        for the case where the two diverge.
        """
        data = {
            "band": {"band_id": 123, "name": "audiophob", "location": "Germany"},
            "tralbum_artist": "Mortaja",
        }

        artist = parsers._parse_artist_from_album(data)

        assert artist.id == data['band']['band_id']  # ty:ignore[invalid-argument-type]
        assert artist.name == "audiophob"
        assert artist.location == data['band']['location']  # ty:ignore[invalid-argument-type]

    def test_parse_track_from_album(self, parsers):
        """Test parsing track from album context."""
        album = parsers.parse_album(
            {
                "id": 789,
                "title": "Test Album",
                "band": {"band_id": 123, "name": "Test Artist"},
                "tralbum_artist": "Test Artist",
            }
        )

        track_data = {
            "track_id": 131415,
            "title": "Test Track",
            "duration": 180,
            "track_num": 1,
            "streaming_url": {"mp3-128": "https://example.com/track.mp3"},
        }

        track = parsers._parse_track_from_album(track_data, album)

        assert track.id == track_data['track_id']
        assert track.title == track_data['title']
        assert track.artist == album.artist
        assert track.album == album
        assert track.duration == track_data['duration']
        assert track.track_number == track_data['track_num']
        # Inline tracks inherit the per-album performer credit so consumers
        # serializing tracks standalone don't lose it.
        assert track.tralbum_artist == "Test Artist"

    def test_parse_track_from_album_label_release(self, parsers):
        """Inline tracks on a label release inherit the performer credit.

        Regression guard for the `BCAlbum.tralbum_artist` →
        `BCTrack.tralbum_artist` propagation: previously the inline-track
        path left ``tralbum_artist=None`` even when the album carried an
        explicit performer credit, creating an asymmetry with
        :meth:`Parsers.parse_track` for standalone tracks.
        """
        album = parsers.parse_album(
            {
                "id": 1938115920,
                "title": "Combined Minds",
                "band": {"band_id": 441379041, "name": "audiophob"},
                "tralbum_artist": "Mortaja",
            }
        )

        track_data = {
            "track_id": 555,
            "title": "Combined Minds (intro)",
            "duration": 60,
            "track_num": 1,
            "streaming_url": {"mp3-128": "https://example.com/intro.mp3"},
        }

        track = parsers._parse_track_from_album(track_data, album)

        # `artist` follows the album (the page-owning label).
        assert track.artist.name == "audiophob"
        # `tralbum_artist` carries the actual performer.
        assert track.tralbum_artist == "Mortaja"

    def test_parse_track_from_album_no_tralbum_artist(self, parsers):
        """Inline tracks stay None when the parent album has no credit."""
        album = parsers.parse_album(
            {
                "id": 1,
                "title": "Bare Album",
                "band": {"band_id": 7, "name": "Solo Performer"},
            }
        )

        track_data = {
            "track_id": 8,
            "title": "Bare Track",
            "duration": 30,
            "track_num": 1,
            "streaming_url": {"mp3-128": "https://example.com/bare.mp3"},
        }

        track = parsers._parse_track_from_album(track_data, album)

        assert track.tralbum_artist is None

    def test_parse_following_item(self, parsers):
        """Test parsing a followed band from following_bands response."""
        data = {
            "band_id": 111,
            "name": "Followed Artist",
            "url_hints": {"subdomain": "followedartist", "custom_domain": None},
            "image_id": 222,
            "location": "Portland, OR",
            "date_followed": "18 Dec 2013 07:53:53 GMT",
            "is_label": False,
            "token": "1387353233:111",
        }

        item = parsers.parse_following_item(data)

        assert isinstance(item, FollowingItem)
        assert item.band_id == 111
        assert item.name == "Followed Artist"
        assert item.url == "https://followedartist.bandcamp.com"
        assert item.image_url == "https://f4.bcbits.com/img/222_0.jpg"
        assert item.location == "Portland, OR"
        assert item.date_followed == "18 Dec 2013 07:53:53 GMT"
        assert item.is_label is False
        assert item.token == "1387353233:111"

    def test_parse_following_item_minimal(self, parsers):
        """Test parsing a followed band with minimal data."""
        data = {
            "band_id": 999,
        }

        item = parsers.parse_following_item(data)

        assert item.band_id == 999
        assert item.name == ""
        assert item.url is None
        assert item.image_url is None
        assert item.location is None

    def test_parse_following_item_label(self, parsers):
        """Test parsing a followed label."""
        data = {
            "band_id": 333,
            "name": "Cool Label",
            "url_hints": {"subdomain": "coollabel"},
            "is_label": True,
        }

        item = parsers.parse_following_item(data)

        assert item.band_id == 333
        assert item.name == "Cool Label"
        assert item.url == "https://coollabel.bandcamp.com"
        assert item.is_label is True

    def test_parse_fan_item(self, parsers):
        """Test parsing a followed fan from following_fans response."""
        data = {
            "fan_id": 3477641,
            "band_id": None,
            "fan_url": None,
            "image_id": 29851498,
            "trackpipe_url": "https://bandcamp.com/teancom",
            "name": "David Bishop",
            "is_following": True,
            "location": "Portland, OR",
            "date_followed": "10 Sep 2019 20:44:07 GMT",
            "token": "1568148247:3477641",
        }

        item = parsers.parse_fan_item(data)

        assert isinstance(item, FanItem)
        assert item.fan_id == 3477641
        assert item.name == "David Bishop"
        assert item.url == "https://bandcamp.com/teancom"
        assert item.image_url == "https://f4.bcbits.com/img/29851498_0.jpg"
        assert item.location == "Portland, OR"
        assert item.date_followed == "10 Sep 2019 20:44:07 GMT"
        assert item.is_following is True
        assert item.token == "1568148247:3477641"

    def test_parse_fan_item_minimal(self, parsers):
        """Test parsing a followed fan with minimal data."""
        data = {
            "fan_id": 999,
        }

        item = parsers.parse_fan_item(data)

        assert item.fan_id == 999
        assert item.name == ""
        assert item.url is None
        assert item.image_url is None
        assert item.location is None
        assert item.is_following is False

    def test_parse_following_item_missing_band_id(self, parsers):
        """Test that missing band_id raises ValueError."""
        data = {"name": "No Band ID"}

        with pytest.raises(ValueError, match="Missing required field 'band_id'"):
            parsers.parse_following_item(data)

    def test_parse_fan_item_missing_fan_id(self, parsers):
        """Test that missing fan_id raises ValueError."""
        data = {"name": "No Fan ID"}

        with pytest.raises(ValueError, match="Missing required field 'fan_id'"):
            parsers.parse_fan_item(data)

    def test_parse_following_item_invalid_subdomain(self, parsers):
        """Test that invalid subdomain is rejected."""
        data = {
            "band_id": 111,
            "url_hints": {"subdomain": "evil.com/path?foo="},
        }

        item = parsers.parse_following_item(data)
        assert item.url is None

    def test_parse_following_item_subdomain_none_in_url_hints(self, parsers):
        """Test url_hints present but subdomain is None."""
        data = {
            "band_id": 111,
            "url_hints": {"subdomain": None},
        }

        item = parsers.parse_following_item(data)
        assert item.url is None

    def test_build_image_url_with_int(self, parsers):
        """Test _build_image_url with valid integer."""
        assert parsers._build_image_url(222) == "https://f4.bcbits.com/img/222_0.jpg"

    def test_build_image_url_with_zero(self, parsers):
        """Test _build_image_url with zero (valid int, should produce URL)."""
        assert parsers._build_image_url(0) == "https://f4.bcbits.com/img/0_0.jpg"

    def test_build_image_url_with_none(self, parsers):
        """Test _build_image_url with None."""
        assert parsers._build_image_url(None) is None

    def test_build_image_url_with_string(self, parsers):
        """Test _build_image_url with non-int type."""
        assert parsers._build_image_url("not_an_int") is None

    def test_parse_feed_story_tralbum_id_fallback(self, parsers):
        """Test that tralbum_id falls back to item_id when missing."""
        data = {
            "fan_id": 123,
            "item_id": 456,
            "story_type": "np",
        }

        story = parsers.parse_feed_story(data)

        assert isinstance(story, FeedStory)
        assert story.tralbum_id == 456  # fell back to item_id

    def test_parse_feed_story_sparse_data(self, parsers):
        """Test parser doesn't crash on sparse data and fills defaults."""
        data = {
            "fan_id": 123,
            "item_id": 456,
        }

        story = parsers.parse_feed_story(data)

        assert story.fan_id == 123
        assert story.item_id == 456
        assert story.story_type == ""
        assert story.item_title == ""
        assert story.is_purchasable is False
        assert story.also_collected_count == 0

    def test_parse_feed_story_missing_fan_id(self, parsers):
        """Test that a story without fan_id gets 0 instead of a KeyError."""
        data = {
            "item_id": 456,
            "story_type": "nr",
        }

        story = parsers.parse_feed_story(data)

        assert story.fan_id == 0
        assert story.item_id == 456

    def test_parse_feed_story_missing_item_id(self, parsers):
        """Test that a story without an item gets item_id 0 instead of a KeyError."""
        data = {
            "story_type": "sm",
            "band_id": 789,
            "band_name": "Test Artist",
        }

        story = parsers.parse_feed_story(data)

        assert story.item_id == 0
        assert story.tralbum_id == 0
        assert story.story_type == "sm"
        assert story.band_id == 789

    def test_parse_feed_response_with_itemless_story(self, parsers, sample_feed_data):
        """Test that a story without an item does not cost the rest of the feed."""
        sample_feed_data["stories"]["entries"].insert(
            0, {"story_type": "sm", "band_id": 1942662887}
        )

        feed = parsers.parse_feed_response(sample_feed_data)

        assert [story.item_id for story in feed.stories] == [0, 3105067265, 4182926504]
        assert len(feed.track_list) == 2

    def test_parse_feed_track_streaming_url_preserved(self, parsers):
        """Test that streaming_url dict structure is preserved through parsing."""
        data = {
            "track_id": 3105067265,
            "streaming_url": {
                "mp3-128": "https://bandcamp.com/stream_redirect?track_id=3105067265"
            },
        }

        track = parsers.parse_feed_track(data)

        assert isinstance(track, FeedTrack)
        assert track.streaming_url == data["streaming_url"]

    def test_parse_feed_response(self, parsers, sample_feed_data):
        """Test orchestration: nested structures are decomposed correctly."""
        feed = parsers.parse_feed_response(sample_feed_data)

        assert isinstance(feed, FeedResponse)
        assert len(feed.stories) == 2
        assert len(feed.track_list) == 2
        assert len(feed.fan_info) == 1
        assert len(feed.band_info) == 1
        assert feed.oldest_story_date == 1769576630
        assert feed.newest_story_date == 1773426445
        assert feed.has_more is True

    def test_parse_feed_response_empty(self, parsers, sample_feed_empty_data):
        """Test empty feed doesn't crash and has_more is False."""
        feed = parsers.parse_feed_response(sample_feed_empty_data)

        assert len(feed.stories) == 0
        assert feed.oldest_story_date is None
        assert feed.has_more is False
