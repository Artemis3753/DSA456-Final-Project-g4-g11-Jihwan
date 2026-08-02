# Feel free to add additional python files to this project and import
# them in this file. However, do not change the name of this file
# Avoid the names ms1check.py and ms2check.py as those file names
# are reserved for the autograder

# To run your project use:
#     python runproject.py

# This will ensure that your project runs the way it will run in the
# the test environment

import csv
import time

from validation import run_validations
from merge_paris import merge_paris_bio, merge_paris_countries, merge_paris_event_results
from data_cleaning import clean_athlete_birthdate, clean_olympics_games_date, strip_all_fields
from summary import add_age_to_results, add_new_games, build_medal_tally


# This function reads a csv file and returns a list of lists.
# Each element of the returned list is a row in the csv file.
# The first row is the header row.
def read_csv_file(file_name):
    data_set = []
    with open(file_name, mode="r", encoding="utf-8-sig") as file:
        csv_reader = csv.reader(file)
        for row in csv_reader:
            data_set.append(row)
    return data_set


# This function writes out a list of lists to a csv file.
# Each element of the list is a row in the csv file.
# The first row is the header row.
def write_csv_file(file_name, data_set):
    with open(file_name, mode="w", newline="", encoding="utf-8-sig") as file:
        csv_writer = csv.writer(file)
        for row in data_set:
            csv_writer.writerow(row)


# This main function is the function that the runner will call.
# The function prototype cannot be changed.
def main():
    start_time = time.perf_counter()

    # 1. Read base datasets
    bio = read_csv_file("olympic_athlete_bio.csv")
    results = read_csv_file("olympic_athlete_event_results.csv")
    countries = read_csv_file("olympics_country.csv")
    games = read_csv_file("olympics_games.csv")

    # 2. Read Paris datasets (keep original data uncleaned for merging)
    paris_bio = read_csv_file("paris/athletes.csv")
    paris_medallists = read_csv_file("paris/medallists.csv")
    paris_nocs = read_csv_file("paris/nocs.csv")
    paris_teams = read_csv_file("paris/teams.csv")
    paris_events = read_csv_file("paris/events.csv")

    # 3. Merge Paris data into base datasets (use uncleaned originals for merging)
    merged_bio, athlete_dict, log_bio = merge_paris_bio(bio, paris_bio)
    merged_results, log_events = merge_paris_event_results(
        results,
        paris_bio,
        paris_medallists,
        athlete_dict,
        paris_teams,
        paris_events,
        merged_bio,  # Pass merged bio for proper name lookup
    )
    merged_countries, log_c = merge_paris_countries(countries, paris_nocs)

    # 4. Clean data AFTER merging (date normalization etc.)
    clean_games, log_games = clean_olympics_games_date(games)
    merged_bio_clean, log_birth = clean_athlete_birthdate(merged_bio)
    
    # 4.5. Strip all whitespace from all fields
    strip_all_fields(merged_bio_clean)
    strip_all_fields(merged_results)
    strip_all_fields(merged_countries)
    strip_all_fields(clean_games)

    # 5. Add new games and compute ages using cleaned data
    new_games = add_new_games(clean_games)
    merged_results_with_age = add_age_to_results(
        merged_results,
        new_games,
        merged_bio_clean,
    )

    # 6. Build medal tally summary
    medal_tally = build_medal_tally(merged_results_with_age, merged_countries)

    # 7. Validation (use during development; can be commented out for timing)
    run_validations(
         merged_results_with_age,
         merged_bio_clean,
         new_games,
         merged_countries,
     )

    # 8. Write outputs (list-of-lists)
    if merged_bio_clean:
        write_csv_file("new_olympic_athlete_bio.csv", merged_bio_clean)
    if merged_results_with_age:
        write_csv_file("new_olympic_athlete_event_results.csv", merged_results_with_age)
    if merged_countries:
        write_csv_file("new_olympics_country.csv", merged_countries)
    if new_games:
        write_csv_file("new_olympics_games.csv", new_games)
    if medal_tally:
        write_csv_file("new_medal_tally.csv", medal_tally)

    # 9. Print minimal metrics (good for autograder)
    elapsed = time.perf_counter() - start_time
    print(
        f"[INFO] Rows - bio:{len(merged_bio_clean)} "
        f"results:{len(merged_results_with_age)} "
        f"countries:{len(merged_countries)} games:{len(new_games)}"
    )
    # Autograder usually reads this line:
    print(f"EXECUTION_TIME: {elapsed:.3f}")


# Optional: allow running directly with `python project.py` (not required by autograder)
if __name__ == "__main__":
    main()
