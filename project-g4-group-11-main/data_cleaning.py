from datetime import datetime

# ---- CONSTANTS moved out of function ----
# Date parsing cache to avoid re-parsing same dates
_date_cache = {}

# Reordered by frequency: most common formats first for faster parsing
DATE_FORMATS = [
    "%d-%b-%Y",          # already clean rows - MOST COMMON
    "%Y-%m-%d",          # ISO format - Paris data
    "%m/%d/%Y", "%d/%m/%Y",  # common full year slash formats
    "%d %B %Y", "%d %b %Y",  # "23 July 2021", "23 Jul 2021"
    "%B %d, %Y", "%b %d, %Y",  # "July 23, 2021"
    "%B %d %Y", "%b %d %Y",    # "July 23 2021" (no comma)
    "%d.%m.%Y",                  # European dotted format
    "%m/%d/%y", "%d/%m/%y",
    "%d-%b-%y",
    "%b-%d-%Y",
    "%y/%m/%d", "%m%d%y", "%d%m%y", "%y%m%d",
    "%Y, %B %d", "%Y, %b %d",
    "%b-%y", "%b %y", "%B %Y", "%b %Y",
    "%Y-%d-%m", "%Y-%b-%d", "%Y-%d-%b"
]

MONTHS = {
    "january": 1, "jan": 1,
    "february": 2, "feb": 2,
    "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5,
    "june": 6, "jun": 6,
    "july": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10,
    "november": 11, "nov": 11,
    "december": 12, "dec": 12
}


def convert_single_date(s, edition_year=None, is_birthdate=False):
    if not s:
        return ''
    s = s.strip()
    if not s:
        return ''

    # Normalize common placeholders
    if s.lower() in {"unknown", "n/a", "na", "none"}:
        return ''

    import re
    # Normalize multiple spaces first
    s = re.sub(r"\s+", " ", s)

    # Check cache first (after all normalization)
    cache_key = (s, edition_year, is_birthdate)
    if cache_key in _date_cache:
        return _date_cache[cache_key]

    # Quick check: if already in correct format, return as-is
    if len(s) == 11 and s[2] == '-' and s[6] == '-':
        try:
            datetime.strptime(s, "%d-%b-%Y")
            _date_cache[cache_key] = s
            return s
        except:
            pass

    # Handle 2-digit year formats (dd-Mon-yy)
    if len(s) == 9 and s[2] == '-' and s[6] == '-':
        try:
            date = datetime.strptime(s, "%d-%b-%y")
            year = date.year
            # Python's %y maps 00-68 to 2000-2068, 69-99 to 1969-1999
            # For birthdates: if year > 2009, it's likely historical (1900s)
            if is_birthdate and year > 2009:
                year -= 100
            elif not is_birthdate and year > 2025:
                # For games dates after 2025, likely historical
                year -= 100
            
            if year != date.year:
                date = date.replace(year=year)
            
            result = date.strftime('%d-%b-%Y')
            _date_cache[cache_key] = result
            return result
        except:
            pass

    # Try ISO format (YYYY-MM-DD) first as it's common in Paris data
    if len(s) == 10 and s[4] == '-' and s[7] == '-':
        try:
            date = datetime.strptime(s, "%Y-%m-%d")
            result = date.strftime('%d-%b-%Y')
            _date_cache[cache_key] = result
            return result
        except:
            pass

    # Handle YYYY-MM (assume first day of month)
    if len(s) == 7 and s[4] == '-':
        try:
            date = datetime.strptime(s + "-01", "%Y-%m-%d")
            result = date.strftime('%d-%b-%Y')
            _date_cache[cache_key] = result
            return result
        except:
            pass

    # Year only → 01-Jan-YYYY (check early for common case)
    if s.isdigit() and len(s) == 4:
        result = f"01-Jan-{s}"
        _date_cache[cache_key] = result
        return result

    # Handle circa YYYY, circa YYYY, c. YYYY
    s_lower = s.lower()
    if 'circa' in s_lower or 'c.' in s_lower or 'approx' in s_lower or 'about' in s_lower:
        year_match = re.search(r'\b(1[89]\d{2}|20[0-2]\d)\b', s)
        if year_match:
            result = f"01-Jan-{year_match.group(1)}"
            _date_cache[cache_key] = result
            return result

    # Handle YYYY or YYYY by taking the first year
    or_match = re.search(
        r'\(?(1[89]\d{2}|20[0-2]\d)\s+or\s+(1[89]\d{2}|20[0-2]\d)\)?', s_lower)
    if or_match:
        result = f"01-Jan-{or_match.group(1)}"
        _date_cache[cache_key] = result
        return result

    # Month + Year → 01-Mon-YYYY  (e.g., "April 1904")
    parts = s.split()
    if len(parts) == 2:
        m, y = parts
        if y.isdigit() and len(y) == 4 and m.lower() in MONTHS:
            mon = datetime(2000, MONTHS[m.lower()], 1).strftime("%b")
            result = f"01-{mon}-{y}"
            _date_cache[cache_key] = result
            return result

    # Try known formats (prioritize common ones)
    for fmt in DATE_FORMATS:
        try:
            date = datetime.strptime(s, fmt)
            year = date.year
            # Year correction with improved logic
            if is_birthdate and '%y' in fmt:
                # For 2-digit year birthdates in formats like %m/%d/%y
                # Python's %y maps 00-68 to 2000-2068, 69-99 to 1969-1999
                # For Olympic historical data, assume years > 2010 should be 1900s
                if year > 2010:
                    year -= 100
            elif not is_birthdate:
                # For games dates, only correct if clearly wrong
                if year > 2025:
                    year -= 100
                elif edition_year and edition_year < 2000 and 2000 <= year < edition_year + 30:
                    year -= 100
            
            if year != date.year:
                date = date.replace(year=year)
            result = date.strftime('%d-%b-%Y')
            _date_cache[cache_key] = result
            return result
        except:
            continue

    # Fallback: detect month name + 4-digit year anywhere
    month_year = re.search(r"\b(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\b.*?(1[89]\d{2}|20[0-2]\d)", s, re.IGNORECASE)
    if month_year:
        m = month_year.group(1).lower()
        y = month_year.group(2)
        mon = datetime(2000, MONTHS[m], 1).strftime("%b")
        result = f"01-{mon}-{y}"
        _date_cache[cache_key] = result
        return result

    # Fallback: year-like string
    if s.isdigit() and len(s) == 4:
        result = f"01-Jan-{s}"
        _date_cache[cache_key] = result
        return result

    _date_cache[cache_key] = ""
    return ""


def clean_athlete_birthdate(data):
    # work in-place: no need to copy big list
    log = []
    header = data[0]
    born_idx = header.index("born")

    for athlete in data[1:]:
        original = athlete[born_idx]
        if original:  # Only process non-empty
            original_stripped = original.strip()
            new_date = convert_single_date(
                original_stripped, is_birthdate=True)
            if new_date == '' and original_stripped != '':
                log.append(f'Error parsing date: {original_stripped}')
            athlete[born_idx] = new_date
        else:
            athlete[born_idx] = ""

    return data, log


def clean_olympics_games_date(data):
    cleaned_data = data[:]   # shallow copy of list-of-lists
    log = []

    header = cleaned_data[0]
    start_idx = header.index("start_date")
    end_idx = header.index("end_date")
    comp_idx = header.index("competition_date")
    year_idx = header.index("year")
    edition_id_idx = header.index("edition_id")

    def fix_date(date, year):
        if not date or not date.strip():
            return ''
        date = date.strip()
        # Quick check for 4-digit year (check last word first, most common case)
        parts = date.split()
        has_year = False
        if parts and parts[-1].isdigit() and len(parts[-1]) == 4:
            has_year = True
        else:
            for part in parts:
                if part.isdigit() and len(part) == 4:
                    has_year = True
                    break
        if not has_year:
            date = f'{date} {year}'
        year_int = int(year) if year.isdigit() else None
        result = convert_single_date(date, year_int)
        return result

    # 1) Clean start_date, end_date, competition_date
    for row in cleaned_data[1:]:
        year = row[year_idx].strip()
        row[start_idx] = fix_date(row[start_idx], year)
        row[end_idx] = fix_date(row[end_idx], year)
        comp = row[comp_idx].strip()
        if comp in ['', '—', '–']:
            # If competition_date missing but start/end present, fill
            if row[start_idx] and row[end_idx]:
                row[comp_idx] = f"{row[start_idx]} to {row[end_idx]}"
            else:
                row[comp_idx] = ''
        elif '–' in comp or '-' in comp or ' to ' in comp.lower():
            comp_clean = comp.replace('–', '-').replace('—', '-')
            if ' to ' in comp_clean.lower():
                chunks = comp_clean.lower().split(' to ', 1)
            else:
                chunks = comp_clean.split('-', 1)
            chunks = [p.strip() for p in chunks if p.strip()]
            if len(chunks) == 2:
                start_str = chunks[0]
                end_str = chunks[1]
                end_parts = end_str.split()
                end_year = None
                for part in end_parts:
                    if part.isdigit() and len(part) == 4:
                        end_year = part
                        break
                effective_year = end_year if end_year else year
                if start_str.isdigit() and not any(c.isalpha() for c in start_str):
                    month_found = None
                    for part in end_parts:
                        if any(month.lower() in part.lower() for month in ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december", "jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "sept", "oct", "nov", "dec"]):
                            month_found = part
                            break
                    if month_found:
                        start_str = f'{start_str} {month_found}'
                start = fix_date(start_str, effective_year)
                end = fix_date(end_str, effective_year)
                if start and end:
                    row[comp_idx] = f'{start} to {end}'
                elif start:
                    row[comp_idx] = start
                elif end:
                    row[comp_idx] = end
                else:
                    row[comp_idx] = ''
            else:
                row[comp_idx] = fix_date(comp, year)
        else:
            row[comp_idx] = fix_date(comp, year)

    # 2) Use competition_date range to fill missing start/end if possible
    for row in cleaned_data[1:]:
        comp = row[comp_idx].strip()
        if " to " in comp:
            start_range, end_range = comp.split(" to ", 1)
            if row[start_idx].strip() == "":
                row[start_idx] = start_range
            if row[end_idx].strip() == "":
                row[end_idx] = end_range

    # 3) Patch Paris 2024 & Milano-Cortina 2026 explicitly
    updates = {
        "63": {
            "start_date": "26-Jul-2024",
            "end_date": "11-Aug-2024",
            "competition_date": "26-Jul-2024 to 11-Aug-2024",
        },
        "72": {
            "start_date": "06-Feb-2026",
            "end_date": "22-Feb-2026",
            "competition_date": "06-Feb-2026 to 22-Feb-2026",
        },
    }

    for row in cleaned_data[1:]:
        eid = row[edition_id_idx].strip()
        if eid in updates:
            row[start_idx] = updates[eid]["start_date"]
            row[end_idx] = updates[eid]["end_date"]
            row[comp_idx] = updates[eid]["competition_date"]

    return cleaned_data, log


def strip_all_fields(data):
    """Strip leading and trailing whitespace from all fields in the data."""
    if not data:
        return data
    
    # Process all rows including header
    for row in data:
        for i in range(len(row)):
            if isinstance(row[i], str):
                row[i] = row[i].strip()
    
    return data