import ast
import unicodedata
from data_cleaning import convert_single_date


def _strip_diacritics(s):
    """Remove diacritics (accents) from string"""
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')


def normalize_name(name):
    """Normalize name by removing diacritics, sorting parts alphabetically.
    This handles name order differences (e.g., 'Smith John' vs 'John Smith' both become 'john smith')"""
    if not name:
        return ""
    # Remove diacritics, split, filter alphabetic+hyphens+apostrophes, lowercase, sort
    name_clean = _strip_diacritics(name)
    # Keep alphabetic characters AND hyphens (Asian names) AND apostrophes (Irish names like O'Brien)
    parts = []
    for p in name_clean.strip().split():
        # Keep part if it contains at least some alphabetic characters
        if any(c.isalpha() for c in p):
            # Remove non-alphanumeric except hyphens and apostrophes
            cleaned = ''.join(c for c in p if c.isalnum() or c in "-'")
            if cleaned:
                parts.append(cleaned.lower())
    parts.sort()
    return " ".join(parts)


def normalize_event_name(event_name):
    """Normalize event name by removing quotes and extra whitespace"""
    if not event_name:
        return ""
    # Remove quotes (both single and double)
    normalized = event_name.strip().strip('"').strip("'").strip()
    return normalized


def merge_paris_bio(original_bio, paris_bio):
    """Merge Paris 2024 athlete bios into original dataset and map Paris `code` → `athlete_id`."""
    merged = original_bio[:]
    log = []

    header = original_bio[0]
    id_idx = header.index("athlete_id")
    name_idx = header.index("name")
    sex_idx = header.index("sex")
    noc_idx = header.index("country_noc")

    # athlete_dict: key with birth year -> athlete_id
    # athlete_dict_no_year: key without birth year -> list of (athlete_id, birth_year, birthdate)
    athlete_dict = {}
    athlete_dict_no_year = {}
    code_to_id = {}
    max_id = 0

    # Build athlete_dict with and without birth year, find max_id in one pass
    born_idx = header.index("born") if "born" in header else None

    for row in original_bio[1:]:
        name_clean = normalize_name(row[name_idx])
        noc = row[noc_idx].strip().upper()
        sex = row[sex_idx].strip().upper()
        birth = row[born_idx].strip() if born_idx is not None else ""
        athlete_id = row[id_idx]
        
        # Extract birth year from date format (dd-Mon-yyyy)
        birth_year = ""
        if birth:
            parts = birth.split("-")
            if len(parts) == 3:
                birth_year = parts[2]  # Year is last part in dd-Mon-yyyy

        # Build both indices
        key_with_year = name_clean + "_" + noc + "_" + sex + "_" + birth_year
        key_no_year = name_clean + "_" + noc + "_" + sex
        
        athlete_dict[key_with_year] = athlete_id
        
        if key_no_year not in athlete_dict_no_year:
            athlete_dict_no_year[key_no_year] = []
        athlete_dict_no_year[key_no_year].append((athlete_id, birth_year, birth))

        # Track max_id during the same loop
        athlete_id_val = int(athlete_id)
        if athlete_id_val > max_id:
            max_id = athlete_id_val

    next_id = max_id + 1

    p = paris_bio[0]
    p_name = p.index("name")
    p_sex = p.index("gender")
    p_born = p.index("birth_date")
    p_noc = p.index("country_code")
    p_height = p.index("height")
    p_weight = p.index("weight")
    p_country = p.index("country")
    p_code = p.index("code")

    for r in paris_bio[1:]:
        name_raw = r[p_name].strip()
        
        # Remove parenthetical suffixes (e.g., "(jr)", "(sr)")
        if '(' in name_raw and ')' in name_raw:
            name_raw = name_raw[:name_raw.index('(')].strip()
        
        # Paris names come in various formats:
        # 1. "SURNAME Firstname" (most common)
        # 2. "SURNAME1 SURNAME2 Firstname Middlename" (compound surnames)
        # 3. "McKENZIE Ashley" (mixed case, still surname-first)
        # Strategy: Find where the proper-case names start (first names), rest is surname
        
        name_parts = name_raw.split()
        if len(name_parts) >= 2:
            # Find the split point: last ALL-CAPS (or mostly caps) word is last surname part
            surname_parts = []
            given_parts = []
            found_given = False
            
            for part in name_parts:
                # Check if this part is mostly uppercase (surname indicator)
                uppercase_ratio = sum(1 for c in part if c.isupper()) / len(part) if part else 0
                
                if not found_given and uppercase_ratio > 0.5:  # More than 50% uppercase = surname
                    surname_parts.append(part.title())
                else:
                    found_given = True
                    given_parts.append(part)
            
            if given_parts and surname_parts:
                name = " ".join(given_parts) + " " + " ".join(surname_parts)
            else:
                # Fallback: use original
                name = name_raw
        else:
            name = name_raw
        
        # Normalize for matching (sorts parts)
        name_clean = normalize_name(name)
        code_athlete = r[p_code].strip()

        if code_athlete == "":
            log.append(f"SKIP ATHLETE with missing code: name={name}")
            continue

        sex_raw = r[p_sex].strip()
        if sex_raw.upper() in ["MALE", "M"]:
            sex = "Male"
        elif sex_raw.upper() in ["FEMALE", "F"]:
            sex = "Female"
        else:
            sex = sex_raw

        noc = r[p_noc].strip().upper()
        born = r[p_born].strip()
        
        # Extract birth year from Paris date (ISO format YYYY-MM-DD)
        birth_year = ""
        if born:
            parts = born.split("-")
            if len(parts) == 3 and len(parts[0]) == 4:
                birth_year = parts[0]  # Year is first part in ISO format

        # Strategy: Match only if we have strong evidence they're the same person
        key_with_year = name_clean + "_" + noc + "_" + sex.upper() + "_" + birth_year
        key_no_year = name_clean + "_" + noc + "_" + sex.upper()
        
        matched_id = None

        # First try: exact match with birth year (4-digit year)
        if key_with_year in athlete_dict:
            matched_id = athlete_dict[key_with_year]
        # Second try: match by birthdate comparison
        # Only normalize the Paris date (ISO format), then compare to original dates
        elif key_no_year in athlete_dict_no_year and born:
            candidates = athlete_dict_no_year[key_no_year]
            
            # Normalize Paris birthdate from ISO (YYYY-MM-DD) to dd-Mon-yyyy format
            normalized_paris = convert_single_date(born, is_birthdate=True)
            
            if normalized_paris:
                for cand_id, cand_year, cand_birth in candidates:
                    if cand_birth:
                        # Compare normalized Paris date with original date
                        # Original might be dd-Mon-yy (2-digit) or dd-Mon-yyyy (4-digit)
                        if normalized_paris == cand_birth:
                            # Exact match (already in 4-digit year format)
                            matched_id = cand_id
                            break
                        # Check if original has 2-digit year that would normalize to same date
                        # e.g., "21-Oct-91" should match "21-Oct-1991"
                        if len(cand_birth) == 9 and cand_birth[2] == '-' and cand_birth[6] == '-':
                            # Original has 2-digit year format (dd-Mon-yy)
                            # Normalize it using the same logic as convert_single_date
                            from datetime import datetime
                            try:
                                date = datetime.strptime(cand_birth, "%d-%b-%y")
                                year = date.year
                                # Python's %y: 00-68 -> 2000-2068, 69-99 -> 1969-1999
                                # For birthdates: if year > 2009, subtract 100
                                if year > 2009:
                                    year -= 100
                                if year != date.year:
                                    date = date.replace(year=year)
                                normalized_orig = date.strftime('%d-%b-%Y')
                                
                                if normalized_paris == normalized_orig:
                                    matched_id = cand_id
                                    break
                            except:
                                pass

        if matched_id:
            code_to_id[code_athlete] = matched_id
            log.append("SKIP ATHLETE " + name + " " + noc +
                       " (already exists as " + matched_id + ")")
            continue

        # New athlete - add to merged data
        new_id = str(next_id)
        next_id += 1

        # Add to both athlete_dict indices
        athlete_dict[key_with_year] = new_id
        if key_no_year not in athlete_dict_no_year:
            athlete_dict_no_year[key_no_year] = []
        athlete_dict_no_year[key_no_year].append((new_id, birth_year, born))
        code_to_id[code_athlete] = new_id

        # Format height/weight: convert "0" to empty string to match original format
        height = r[p_height].strip()
        if height == "0":
            height = ""
        weight = r[p_weight].strip()
        if weight == "0":
            weight = ""

        # Country field - will be stripped later by strip_all_fields()
        country = r[p_country].strip()

        new_row = [
            new_id,
            name,
            sex,
            born,
            height,
            weight,
            country,
            noc
        ]

        merged.append(new_row)
        # Log with the key that will be used for matching
        log.append("ADDED ATHLETE " + name + " " + noc + " → " + new_id)

    missing_codes = [r[p_name].strip()
                     for r in paris_bio[1:] if r[p_code].strip() == ""]
    if missing_codes:
        log.append(
            f"WARNING: {len(missing_codes)} Paris athletes missing code field")

    return merged, code_to_id, log


def merge_paris_event_results(original_results, paris_athletes, paris_medallists, athlete_dict, teams, events_file, merged_bio=None):
    """Merge Paris 2024 event results, dedupe Paris entries, set sport/event/position/medal, and flag team sports."""

    merged = original_results[:]
    header = original_results[0]
    
    # Build athlete_id to name lookup from merged bio (for proper name format)
    athlete_id_to_name = {}
    if merged_bio:
        bio_header = merged_bio[0]
        bio_id_idx = bio_header.index("athlete_id")
        bio_name_idx = bio_header.index("name")
        for row in merged_bio[1:]:
            athlete_id_to_name[row[bio_id_idx]] = row[bio_name_idx]

    res_athlete_id = header.index("athlete_id")
    res_result_id = header.index("result_id")
    res_event = header.index("event")
    res_edition_id = header.index("edition_id")

    old_pairs = {
        f"{r[res_athlete_id]}_{r[res_result_id]}" for r in original_results[1:]}

    # Check for existing athlete+event combinations for Paris 2024 (edition_id 63)
    existing_paris_events = set()
    for r in original_results[1:]:
        if r[res_edition_id].strip() == "63":
            athlete_id = r[res_athlete_id].strip()
            event = normalize_event_name(r[res_event])
            if athlete_id and event:
                existing_paris_events.add((athlete_id, event))

    event_to_sports = {}
    if events_file:
        e_header = events_file[0]
        e_event = e_header.index("event")
        e_sport = e_header.index("sport")
        for row in events_file[1:]:
            event_name = normalize_event_name(row[e_event])
            sport_name = row[e_sport].strip()
            if event_name and sport_name:
                if event_name not in event_to_sports:
                    event_to_sports[event_name] = []
                if sport_name not in event_to_sports[event_name]:
                    event_to_sports[event_name].append(sport_name)

    team_lookup = set()
    team_events = set()
    if teams:
        t_header = teams[0]
        t_code = t_header.index("code")
        t_events = t_header.index("events")
        for row in teams[1:]:
            team_lookup.add(row[t_code].strip())
            event_name_raw = row[t_events].strip()
            if event_name_raw:

                try:
                    event_list_from_team = ast.literal_eval(event_name_raw)
                    for event_item in event_list_from_team:
                        team_events.add(normalize_event_name(event_item))
                except (ValueError, SyntaxError):
                    team_events.add(normalize_event_name(event_name_raw))

    medal_lookup = {}
    medals_by_athlete = {}
    medal_to_position = {"Gold": "1", "Silver": "2", "Bronze": "3"}
    if paris_medallists:
        m = paris_medallists[0]
        m_code = m.index("code_athlete")
        m_event = m.index("event")
        m_medal = m.index("medal_type")
        m_team = m.index("code_team")
        m_medal_code = m.index("medal_code")  # Position (1.0, 2.0, 3.0)

        for row in paris_medallists[1:]:
            code = row[m_code].strip()
            event = normalize_event_name(row[m_event])
            medal_raw = row[m_medal].strip().lower()
            team_code = row[m_team].strip()
            position = row[m_medal_code].strip()

            if medal_raw.startswith("gold"):
                medal = "Gold"
            elif medal_raw.startswith("silver"):
                medal = "Silver"
            elif medal_raw.startswith("bronze"):
                medal = "Bronze"
            else:
                medal = ""

            key = code + "|||" + event
            medal_lookup[key] = (medal, team_code, position)
            if code not in medals_by_athlete:
                medals_by_athlete[code] = []
            medals_by_athlete[code].append((event, medal, team_code, position))

    next_result_id = 10_000_000

    a = paris_athletes[0]
    a_code = a.index("code")
    a_name = a.index("name")
    a_noc = a.index("country_code")
    a_events = a.index("events")
    a_disciplines = a.index("disciplines")

    seen_pairs = set()

    for row in paris_athletes[1:]:
        code_athlete = row[a_code].strip()
        if not code_athlete or code_athlete not in athlete_dict:
            continue

        athlete_id = athlete_dict[code_athlete]
        noc = row[a_noc].strip().upper()
        
        # Get athlete name from merged bio (proper format) instead of Paris format
        name = athlete_id_to_name.get(athlete_id, row[a_name].strip())

        events_str = row[a_events].strip()
        disciplines_str = row[a_disciplines].strip()

        events_list = []
        disciplines_list = []
        if events_str:
            try:
                events_list = ast.literal_eval(events_str)
            except Exception:
                pass
        if disciplines_str:
            try:
                disciplines_list = ast.literal_eval(disciplines_str)
            except Exception:
                pass

        fallback_sport = disciplines_list[0].strip(
        ) if disciplines_list and disciplines_list[0] else ""
        disciplines_set = set(
            d.strip() for d in disciplines_list if d.strip())  # For O(1) lookup

        athlete_medals = medals_by_athlete.get(code_athlete, [])
        athlete_events_with_medals = {normalize_event_name(evt): (
            med, tm, pos) for evt, med, tm, pos in athlete_medals}

        # Normalize all event names and deduplicate
        all_events = set()
        for e in events_list:
            normalized = normalize_event_name(str(e))
            if normalized:
                all_events.add(normalized)
        all_events.update(athlete_events_with_medals.keys())

        for event_name in all_events:
            # event_name is already normalized from all_events set
            if not event_name:
                continue

            pair_key = (athlete_id, event_name)
            # Check if this athlete+event already exists in original results for Paris 2024
            if pair_key in existing_paris_events:
                continue
            # Check if we've already added this combination in current merge
            if pair_key in seen_pairs:
                continue
            seen_pairs.add(pair_key)

            # Determine sport - must have a value
            sport = fallback_sport
            if event_name in event_to_sports:
                possible_sports = event_to_sports[event_name]
                if len(possible_sports) == 1:
                    sport = possible_sports[0]
                elif possible_sports:
                    matching = disciplines_set & set(possible_sports)
                    sport = matching.pop() if matching else possible_sports[0]

            # If still no sport, try to find from disciplines or use first discipline
            if not sport and disciplines_list:
                sport = disciplines_list[0].strip(
                ) if disciplines_list[0] else ""

            medal = ""
            position = ""
            is_team_sport = event_name in team_events or "Team" in event_name or "Relay" in event_name

            if event_name in athlete_events_with_medals:
                medal, team_code, position = athlete_events_with_medals[event_name]
                if team_code and team_code in team_lookup:
                    is_team_sport = True
                # Convert position to integer string (1.0 -> 1)
                if position:
                    try:
                        position = str(int(float(position)))
                    except:
                        position = ""
                if not position and medal:
                    position = medal_to_position.get(medal, "")

            result_id = str(next_result_id)
            next_result_id += 1

            dup_key = f"{athlete_id}_{result_id}"
            if dup_key in old_pairs:
                continue
            old_pairs.add(dup_key)

            # Only add row if we have a valid event name and sport
            if event_name and sport:
                new_row = [
                    "2024 Summer Olympics",
                    "63",
                    noc,
                    sport,
                    event_name,
                    result_id,
                    name,
                    athlete_id,
                    position,
                    medal,
                    "True" if is_team_sport else "False"
                ]

                merged.append(new_row)

    return merged, []


def merge_paris_countries(original_countries, paris_nocs):
    """Merge Paris NOCs into original list, dedupe by `noc`, and sort by country name."""
    header = original_countries[0]
    noc_idx = header.index("noc")
    name_idx = header.index("country")

    log = []

    countriesSet = set()
    deduplicated = [header]

    for country in original_countries[1:]:
        key = country[noc_idx].strip().upper()
        if key not in countriesSet:
            deduplicated.append(country)
            countriesSet.add(key)
        else:
            log.append(f"REMOVED DUPLICATE NOC {key} from original data")

    merged_nocs = deduplicated[:]

    paris_header = paris_nocs[0]
    paris_nocs_idx = paris_header.index("code")
    paris_nocs_name = paris_header.index("country")

    for row in paris_nocs[1:]:
        noc = row[paris_nocs_idx].strip().upper()
        name = row[paris_nocs_name].strip()

        if noc in countriesSet:
            continue

        new_country = [noc, name]
        merged_nocs.append(new_country)
        countriesSet.add(noc)
        log.append("ADDED NOC " + noc)

    merged_nocs = [merged_nocs[0]] + \
        sorted(merged_nocs[1:], key=lambda x: x[name_idx])
    return merged_nocs, log