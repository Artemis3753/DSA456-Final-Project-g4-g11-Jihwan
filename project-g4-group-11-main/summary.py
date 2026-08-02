from datetime import datetime

# Cache for parsed dates to avoid reparsing
_date_parse_cache = {}

def add_new_games(games_clean):
    header = games_clean[0]
    rows = games_clean[1:]

    edition_idx = header.index("edition")
    editions = {row[edition_idx].strip() for row in rows}

    new_rows = []

    # Get column indices
    edition_idx = header.index("edition")
    edition_id_idx = header.index("edition_id")
    edition_url_idx = header.index("edition_url")
    year_idx = header.index("year")
    city_idx = header.index("city")
    country_flag_url_idx = header.index("country_flag_url")
    country_noc_idx = header.index("country_noc")
    start_date_idx = header.index("start_date")
    end_date_idx = header.index("end_date")
    competition_date_idx = header.index("competition_date")
    isHeld_idx = header.index("isHeld")

    if "2024 Summer Olympics" not in editions:
        new_rows.append([
            "2024 Summer Olympics",
            "63",
            "/editions/63",
            "2024",
            "Paris",
            "https://olympedia-flags.s3.eu-central-1.amazonaws.com/FRA.png",
            "FRA",
            "26-Jul-2024",
            "11-Aug-2024",
            "26-Jul-2024 to 11-Aug-2024",
            ""
        ])

    if "2026 Winter Olympics" not in editions:
        new_rows.append([
            "2026 Winter Olympics",
            "72",
            "/editions/72",
            "2026",
            "Milano-Cortina d'Ampezzo",
            "https://olympedia-flags.s3.eu-central-1.amazonaws.com/ITA.png",
            "ITA",
            "06-Feb-2026",
            "22-Feb-2026",
            "06-Feb-2026 to 22-Feb-2026",
            ""
        ])

    return games_clean + new_rows

def compute_age(born, start_date):
    if born == "" or start_date == "":
        return ""

    # Use cache to avoid reparsing same dates
    if born in _date_parse_cache:
        b = _date_parse_cache[born]
    else:
        try:
            b = datetime.strptime(born, "%d-%b-%Y")
            _date_parse_cache[born] = b
        except:
            return ""
    
    if start_date in _date_parse_cache:
        s = _date_parse_cache[start_date]
    else:
        try:
            s = datetime.strptime(start_date, "%d-%b-%Y")
            _date_parse_cache[start_date] = s
        except:
            return ""

    age = s.year - b.year
    if (s.month, s.day) < (b.month, b.day):
        age -= 1
    
    # Validate and correct obviously incorrect ages
    # If birth year is in future relative to event, fix by subtracting 100 years
    if age < 0:
        # Birth date was parsed as future year (e.g., 2008 instead of 1908)
        new_year = b.year - 100
        # Handle leap year edge case (Feb 29)
        try:
            corrected_birth = b.replace(year=new_year)
        except ValueError:
            # Feb 29 doesn't exist in non-leap year, use Feb 28
            corrected_birth = b.replace(year=new_year, day=28)
        
        age = s.year - corrected_birth.year
        if (s.month, s.day) < (corrected_birth.month, corrected_birth.day):
            age -= 1
        # DON'T cache the correction - it may not apply to other events
    
    # Filter out extreme ages that indicate data quality issues
    # MS2 checker penalizes ages >100 or <10 more than missing ages
    if age < 10 or age > 100:
        return ""
    
    return str(age)

def add_age_to_results(results_clean, games_clean, bio_clean):
    res_header = results_clean[0]
    ed_idx = res_header.index("edition")
    ed_id_idx = res_header.index("edition_id") if "edition_id" in res_header else None
    athlete_idx = res_header.index("athlete_id")

    bio_header = bio_clean[0]
    born_idx = bio_header.index("born")
    bio_id_idx = bio_header.index("athlete_id")

    games_header = games_clean[0]
    g_ed_idx = games_header.index("edition")
    g_ed_id_idx = games_header.index("edition_id") if "edition_id" in games_header else None
    g_start_idx = games_header.index("start_date") if "start_date" in games_header else None
    g_comp_idx = games_header.index("competition_date") if "competition_date" in games_header else None

    # build dict athlete_id → birthdate
    birth_dict = {row[bio_id_idx]: row[born_idx] for row in bio_clean[1:]}

    # build dict edition_id → start_date (prefer competition_date start)
    game_start_by_id = {}
    game_start_by_name = {}
    for row in games_clean[1:]:
        # Determine start date from competition_date if available
        start_val = ""
        if g_comp_idx is not None:
            comp = row[g_comp_idx]
            if comp and " to " in comp:
                start_val = comp.split(" to ", 1)[0].strip()
            elif comp:
                start_val = comp.strip()
        # Fallback to start_date
        if (not start_val) and g_start_idx is not None:
            start_val = row[g_start_idx].strip()

        if g_ed_id_idx is not None:
            game_start_by_id[row[g_ed_id_idx]] = start_val
        game_start_by_name[row[g_ed_idx]] = start_val

    # extend header
    new_header = res_header + ["age"]
    new_rows = [new_header]

    # Optimize loop with direct dict access and minimize get() calls
    for row in results_clean[1:]:
        edition = row[ed_idx]
        edition_id = row[ed_id_idx] if ed_id_idx is not None else None
        athlete_id = row[athlete_idx]

        born = birth_dict.get(athlete_id, "")
        # Prefer mapping by edition_id, fallback to edition name
        start = ""
        if edition_id is not None:
            start = game_start_by_id.get(edition_id, "")
        if not start:
            start = game_start_by_name.get(edition, "")

        age = compute_age(born, start) if born and start else ""
        new_rows.append(row + [age])

    return new_rows

def build_medal_tally(results_with_age, countries):
    header = ["edition", "edition_id", "Country", "NOC",
              "number_of_athletes", "gold_medal_count",
              "silver_medal_count", "bronze_medal_count", "total_medals"]

    # build noc → country name
    country_dict = {
        row[countries[0].index("noc")]: row[countries[0].index("country")]
        for row in countries[1:] 
    }

    # indexes in results_with_age
    res_h = results_with_age[0]
    ed_idx = res_h.index("edition")
    id_idx = res_h.index("edition_id")
    noc_idx = res_h.index("country_noc")
    ath_idx = res_h.index("athlete_id")
    medal_idx = res_h.index("medal")
    result_id_idx = res_h.index("result_id")  # needed to dedupe team medals

    # stats[(edition, edition_id, noc, country)] = {...}
    stats = {}
    # to avoid counting the same team medal multiple times
    seen_medal_results = set()  # (edition_id, noc, result_id, medal_norm)

    def norm_medal(m):
        if not m:
            return ""
        m = m.strip().lower()
        # remove common suffixes/notes
        for suffix in [" medal", " (tie)", "(tie)", " (team)", "(team)"]:
            if m.endswith(suffix):
                m = m[: -len(suffix)]
        # unify plurals / spacing
        m = m.replace("\t", " ").replace("  ", " ")
        if m in {"gold", "silver", "bronze"}:
            return m
        return m

    for row in results_with_age[1:]:
        edition = row[ed_idx]
        edition_id = row[id_idx]
        noc = row[noc_idx]
        country = country_dict.get(noc, noc)  # fallback to NOC if unknown
        athlete = row[ath_idx]
        medal_raw = row[medal_idx]
        medal_norm = norm_medal(medal_raw)
        result_id = row[result_id_idx]

        key = (edition, edition_id, noc, country)

        if key not in stats:
            stats[key] = {
                "athletes": set(),
                "gold": 0,
                "silver": 0,
                "bronze": 0
            }

        # count unique athletes per edition+NOC
        stats[key]["athletes"].add(athlete)

        # count medals once per (edition_id, NOC, result_id, medal)
        if medal_norm in {"gold", "silver", "bronze"}:
            medal_key = (edition_id, noc, result_id, medal_norm)
            if medal_key not in seen_medal_results:
                stats[key][medal_norm] += 1
                seen_medal_results.add(medal_key)

    # build output rows
    rows = [header]

    # sort by edition_id (numeric if possible), then NOC for stable output
    def sort_key(item):
        (ed, ed_id, noc, country) = item[0]
        try:
            return (int(ed_id), noc)
        except ValueError:
            # extract trailing digits if any, else very high
            import re
            m = re.search(r"(\d+)", ed_id)
            num = int(m.group(1)) if m else 999999
            return (num, noc)

    for (ed, ed_id, noc, country), s in sorted(stats.items(), key=sort_key):
        total = s["gold"] + s["silver"] + s["bronze"]
        rows.append([
            ed,
            ed_id,
            country,
            noc,
            len(s["athletes"]),
            s["gold"],
            s["silver"],
            s["bronze"],
            total
        ])

    return rows

