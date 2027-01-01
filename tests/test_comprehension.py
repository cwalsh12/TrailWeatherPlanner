import trailcast
from drills.comprehension import (
    alias_canonical,
    all_in_range,
    any_missing,
    canonical_aliases,
    cleaned_state_codes,
    count_by_difficulty,
    farenheit_to_celcius,
    filter_sentinels,
    flatten_trails,
    index_missing_values,
    keep_nonzero_precip,
    lat_long_grid,
    parse_km_distance,
    replace_sentinels,
    sort_trails,
    trail_id_to_name,
    zip_to_dict,
)

# Example data used in tests

PRECIPITATION_READINGS = [
    {"precipitation": 0},
    {"precipitation": 5},
    {"precipitation": -9999},
    {"precipitation": None},
    {"precipitation": "M"},
    {"precipitation": ""},
    {"precipitation": 10},
]

TRAILS = [
    {"trail_id": 1, "name": "Trail A", "length": 5, "segments": ["A", "B"], "difficulty": "easy"},
    {
        "trail_id": 2,
        "name": "Trail B",
        "length": 10,
        "segments": ["C", "D"],
        "difficulty": "medium",
    },
    {"trail_id": 3, "name": "Trail C", "length": 7, "segments": ["E", "F"], "difficulty": "hard"},
]

STATE_CODES = [" NY ", "ca", "Tx", "ny", "CA"]

DISTANCES = [
    "5.6 mi",
    "9 km",
    "3.2mi",
    "3 miles",
    "2 kilometers",
    "5280 ft",
    "5.6 MI",
    "5.6min",
    "abc mi",
    "",
]

ALIASES_BY_UNIT = {"mi": ["miles", "mi"], "km": ["kilometers", "km"], "ft": ["feet", "ft"]}
# produces same order
UNIT_BY_ALIAS = {
    "miles": "mi",
    "mi": "mi",
    "kilometers": "km",
    "km": "km",
    "feet": "ft",
    "ft": "ft",
}

LAT_LONG_GRID = [
    (40.0, -75.0),
    (40.0, -74.5),
    (40.0, -74.0),
    (40.5, -75.0),
    (40.5, -74.5),
    (40.5, -74.0),
    (41.0, -75.0),
    (41.0, -74.5),
    (41.0, -74.0),
]

EXAMPLE_TS = [1, 2, 3, 4, 5]
EXAMPLE_VALUES = [20, 30, 40, 50, 800]


# Trailcast tests


def test_trailcast_name():
    assert trailcast.__name__ == "trailcast"


# Comprehension py list function tests


def test_fc_converters():
    assert farenheit_to_celcius(32) == 0


def test_keep_nonzero_precip():
    result = keep_nonzero_precip(PRECIPITATION_READINGS)
    assert len(result) == 2
    assert result[0]["precipitation"] == 5
    assert result[1]["precipitation"] == 10


def test_trailid_to_name():
    result = trail_id_to_name(TRAILS)
    assert result == {1: "Trail A", 2: "Trail B", 3: "Trail C"}


def test_cleaned_state_codes():
    result = cleaned_state_codes(STATE_CODES)
    assert result == {"NY", "CA", "TX"}


# Expecting list of dicts and returning list of dicts, either filtered or replaced


def test_sentinels_funcs():
    replaced = replace_sentinels(PRECIPITATION_READINGS)
    filtered = filter_sentinels(PRECIPITATION_READINGS)

    assert replaced == [
        {"precipitation": 0},
        {"precipitation": 5},
        {"precipitation": None},
        {"precipitation": None},
        {"precipitation": None},
        {"precipitation": None},
        {"precipitation": 10},
    ]

    assert filtered == [{"precipitation": 0}, {"precipitation": 5}, {"precipitation": 10}]


def test_index_missing_values():
    values = [r["precipitation"] for r in PRECIPITATION_READINGS]
    result = index_missing_values(values)
    assert result == [2, 3, 4, 5]


def test_flatten_trails():
    result = flatten_trails(TRAILS)
    assert result == ["A", "B", "C", "D", "E", "F"]


# canonical alias tests


def test_canonical_aliases():
    result = canonical_aliases(UNIT_BY_ALIAS)
    assert result == ALIASES_BY_UNIT


def test_alias_canonical():
    result = alias_canonical(ALIASES_BY_UNIT)
    assert result == UNIT_BY_ALIAS


# lat lon grid test
def test_lat_long_grid():
    result = lat_long_grid(40.0, 41.0, -75.0, -74.0, step=0.5)
    assert result == LAT_LONG_GRID


def test_parse_km_distance():
    result = parse_km_distance(DISTANCES)
    assert len(result) == 10
    assert result[1] == 9
    assert result[9] is None


def test_sort_trails():
    result = sort_trails(TRAILS)
    assert [trail["name"] for trail in result] == ["Trail B", "Trail C", "Trail A"]


def test_count_by_difficulty():
    result = count_by_difficulty(TRAILS)
    assert result == {"easy": 1, "medium": 1, "hard": 1}


def test_all_in_range():
    assert all_in_range(EXAMPLE_VALUES, 0, 1000)
    assert not all_in_range(EXAMPLE_VALUES, 0, 100)


def test_any_missing():
    assert not any_missing(EXAMPLE_VALUES)
    assert any_missing([20, "M", 40])


def test_zip_to_dict():
    result = zip_to_dict(EXAMPLE_TS, EXAMPLE_VALUES)
    assert result == {1: 20, 2: 30, 3: 40, 4: 50, 5: 800}
