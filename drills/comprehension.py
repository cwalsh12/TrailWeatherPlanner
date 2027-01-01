# Number Constants

MILE_TO_KM = 1.60934
FEET_TO_KM = 0.0003048
KM_TO_KM = 1.0

# Conversion dictionaries for units and abbreviations
SENTINELS = {"-9999", -9999, "M", ""}
ABBREVIATIONS = {
    "mi": ["mi", "mile", "miles"],
    "km": ["km", "kilometer", "kilometers"],
    "ft": ["ft", "foot", "feet"],
}
KM_PER_UNIT = {"mi": MILE_TO_KM, "km": KM_TO_KM, "ft": FEET_TO_KM}


# Helper Functions:


# is missing helper/value valls in sentinels
def is_missing(value) -> bool:
    """Return True if a raw reading should be treated as missing."""
    if value is None:
        return True
    if isinstance(value, str):
        value = value.strip().upper()  # " m " -> "M", "   " -> ""
    return value in SENTINELS


# Comprehension Functions


# Farenheit to C converter, rounded whole number answer
# Formula: °C = (°F − 32) × 5/9
def farenheit_to_celcius(farenheit):
    return round((farenheit - 32) * 5 / 9)


# Keep readings where precipitation is not None and > 0
def keep_nonzero_precip(readings):
    # also check to make sure not is missing like an M value since cant be compared to 0
    return [r for r in readings if not is_missing(r["precipitation"]) and r["precipitation"] > 0]


# {trail_id: name} from a list of dicts
def trail_id_to_name(trails):
    return {trail["trail_id"]: trail["name"] for trail in trails}


# Set of unique, uppercased, stripped state codes
def cleaned_state_codes(codes):
    return set(code.strip().upper() for code in codes)


# Expecting a list of dictionaries with a "precipitation" key
# Replace sentinels (-9999, "M", "") with None
def replace_sentinels(readings: list[dict], field: str = "precipitation") -> list[dict]:
    """Return new dicts where a missing `field` value is replaced with None."""
    return [{**r, field: None if is_missing(r[field]) else r[field]} for r in readings]


# Filtering in a list comprehension, expecting a list of dictionaries with a "precipitation" key
# drops the entire reading if the precipitation value is a sentinel
def filter_sentinels(readings: list[dict], field: str = "precipitation") -> list[dict]:
    """Return only the readings whose `field` value is not missing."""
    return [r for r in readings if not is_missing(r[field])]


# Expecting a list of dictionaries with trails and segments keys
# Flatten trails → segments
def flatten_trails(trails):
    return [segment for trail in trails for segment in trail["segments"]]


# Invert {alias: canonical} to {canonical: [aliases]}, then redo with defaultdict
# similar use to unit to conversion dict,
# something like: {"mi": ["miles", "mi"], "km": ["kilometers", "km"]}
# to {"miles": "mi", "mi": "mi", "kilometers": "km", "km": "km"}
def alias_canonical(canonical_aliases):
    result = {}
    for canonical, aliases in canonical_aliases.items():
        for alias in aliases:
            result[alias] = canonical
    return result


# other way around
def canonical_aliases(alias_canonical):
    result = {}
    for alias, canonical in alias_canonical.items():
        if canonical not in result:
            result[canonical] = []
        result[canonical].append(alias)
    return result


# Grid of (lat, lon) every 0.5° in a bounding box
# lat lon belong to a state and a trail gets snapped to different bounding box within state
def lat_long_grid(min_lat, max_lat, min_lon, max_lon, step=0.5):
    latitudes = [round(min_lat + i * step, 6) for i in range(int((max_lat - min_lat) / step) + 1)]
    longitudes = [round(min_lon + j * step, 6) for j in range(int((max_lon - min_lon) / step) + 1)]
    return [(lat, lon) for lat in latitudes for lon in longitudes]


# Parse ["5.6 mi", "9 km", "3.2mi"] to [9.012, 9, 5.149] (all in km)
# Expecting array of distances with units
def parse_km_distance(distances):
    km_values = []

    alias_lookup = alias_canonical(ABBREVIATIONS)  # {"miles": "mi", "mi": "mi", ...}

    unit_to_conversion = {
        "mi": MILE_TO_KM,
        "km": KM_TO_KM,
        "ft": FEET_TO_KM,
    }

    # Try longer spellings first, so a short alias can't match inside a longer one
    aliases_longest_first = sorted(alias_lookup, key=len, reverse=True)

    for distance in distances:
        result = None  # fix 2: reset for every item
        distance = distance.strip().lower()

        # use abbr lookup to convert to canonical unit
        for alias in aliases_longest_first:
            if distance.endswith(alias):
                unit = alias_lookup[alias]  # alias -> canonical unit, O(1)
                number_text = distance.removesuffix(alias).strip()
                try:
                    result = float(number_text) * unit_to_conversion[unit]  # O(1)
                except ValueError:
                    result = None  # e.g. "abc mi"
                break  # stop at the first matching alias

        km_values.append(result)  # fix 3: always append
    return km_values


# Indexes of missing values with enumerate
# expecting array of raw values, where None or a sentinel (-9999, "M", "") means missing
def index_missing_values(readings):
    return [i for i, r in enumerate(readings) if is_missing(r)]


# Expecteing distionary of trails with "length" key, sort by length desc, then name asc
# Sort trails by length desc, then name, in one sorted call
def sort_trails(trails):
    return sorted(trails, key=lambda t: (-t["length"], t["name"]))


# Expecting array of distances with units
# uses parse_km_distance to convert to km, then sums the distances
# Pase km dsitances leaves none so skip over None values in sum
def sum_distances(distances):
    km_values = parse_km_distance(distances)
    return sum(km for km in km_values if km is not None)


# Count by difficulty with a dict comprehension, then Counter
# loop thorugh a trails dict anf look at difficulty attribute
def count_by_difficulty(trails):
    counter = {}
    for trail in trails:
        difficulty = trail.get("difficulty")
        if difficulty:
            counter[difficulty] = counter.get(difficulty, 0) + 1
    return counter


# all in range
# make sure all values in an array fall in between min and max
# returns True if all values are in range, False otherwise
def all_in_range(values, min_value, max_value):
    return all(min_value <= v <= max_value for v in values if v is not None)


# any missing
# return T or F if any values in an array are missing, uses is_missing function
def any_missing(values):
    return any(is_missing(v) for v in values)


# parallell lists of timestamps and temperatures into a dict


def zip_to_dict(keys, values):
    """Return a dict mapping keys to values from parallel lists.

    Edge cases:
    - Different lengths: extra elements beyond the shorter list are dropped;
      a confirmation message is printed.
    - Duplicate timestamps: the dict keeps only the last value for a repeated key;
      to avoid data loss, store times in UTC.
    - Missing temperatures: None values are preserved in the dict.
    - Empty lists: returns an empty dict.
    """
    if len(keys) != len(values):
        print(
            "Note: zip_to_dict called with lists of different length; "
            "extra elements will be dropped."
        )
    return dict(zip(keys, values))
