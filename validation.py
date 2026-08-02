# validation.py
from datetime import datetime

def find_orphans(results, bio):
    # build set of valid athlete IDs
    ath_idx_bio = bio[0].index("athlete_id")
    valid_ids = { row[ath_idx_bio] for row in bio[1:] }

    ath_idx_res = results[0].index("athlete_id")
    orphans = [row for row in results[1:] if row[ath_idx_res] not in valid_ids]

    return orphans


def find_bad_birthdates(bio):
    born_idx = bio[0].index("born")
    bad = []
    for row in bio[1:]:
        born = row[born_idx].strip()
        if born == "":
            continue
        try:
            datetime.strptime(born, "%d-%b-%Y")
        except:
            bad.append(row)
    return bad


def find_bad_game_dates(games):
    s_idx = games[0].index("start_date")
    e_idx = games[0].index("end_date")
    year_idx = games[0].index("year")
    isheld_idx = games[0].index("isHeld") if "isHeld" in games[0] else None

    bad = []
    for row in games[1:]:
        start = row[s_idx].strip()
        end = row[e_idx].strip()
        year_str = row[year_idx].strip()

        # Skip rows where games were not held or are future editions
        skip = False
        if isheld_idx is not None:
            held_val = row[isheld_idx].strip()
            if "Not held" in held_val:
                skip = True

        if year_str.isdigit() and int(year_str) >= 2028:
            skip = True

        if skip:
            # We accept empty or missing dates for these special cases
            continue

        try:
            datetime.strptime(start, "%d-%b-%Y")
            datetime.strptime(end, "%d-%b-%Y")
        except:
            bad.append(row)

    return bad



def check_missing_ids(results, games, countries):
    # NOC
    noc_idx_res = results[0].index("country_noc")
    noc_idx_c = countries[0].index("noc")

    noc_set_res = {row[noc_idx_res] for row in results[1:]}
    noc_set_c = {row[noc_idx_c] for row in countries[1:]}

    missing_noc = sorted(noc_set_res - noc_set_c)

    # edition_id
    ed_idx_res = results[0].index("edition_id")
    ed_idx_g = games[0].index("edition_id")

    ed_set_res = {row[ed_idx_res] for row in results[1:]}
    ed_set_g = {row[ed_idx_g] for row in games[1:]}

    missing_ed = sorted(ed_set_res - ed_set_g)

    return missing_noc, missing_ed


def run_validations(results, bio, games, countries):
    print("\n=== VALIDATION REPORT ===")

    orphans = find_orphans(results, bio)
    print(f"Orphan event rows (missing athlete_id): {len(orphans)}")

    bad_birth = find_bad_birthdates(bio)
    print(f"Unparsable birthdates: {len(bad_birth)}")

    bad_games = find_bad_game_dates(games)
    print(f"Unparsable games dates: {len(bad_games)}")

    missing_noc, missing_ed = check_missing_ids(results, games, countries)
    print(f"NOC codes missing from country list: {missing_noc}")
    print(f"Edition IDs missing from games list: {missing_ed}")
