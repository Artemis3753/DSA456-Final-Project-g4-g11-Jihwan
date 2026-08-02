# Milestone 1 Problem Identification

- What unknown wrong data is there?
olympics_games.csv – missing start_date and end_date; competition_date formats are inconsistent; inconsistent blank values (some marked as “-” and some completely empty); some city names not written in English.
olympics_country.csv – country names are not standardized; country names are not up to date.
olympic_athlete_event_results.csv – pos includes both letters and numbers, which is ambiguous; medal field not marked as null if it is empty.
olympic_athlete_bio.csv – missing height and weight; inconsistent born date formats; athlete_id not in correct order; using non-existent English letters for the names.
paris/athletes.csv – inconsistent data formats; non-English letters; duplicate country columns; mismatched quotations; some values are missing (e.g., birth_place, birth_country – need to be marked as null).
paris/events.csv – using lowercase for tag column values and uppercase for sport column values; using 100m or 400m in the event name – these should be stored in a separate column for the quantity values.
paris/medallists.csv – inconsistent date formats; missing data not marked as null; country and country_long are repeated fields; medal_code is repetitive.
paris/nocs.csv – country and country_long fields are repetitive.
paris/teams.csv – country and country_long fields are repetitive; code values are inconsistent.



How will wrong/unknown data be handled?
olympics_games.csv – add start_date and end_date; make all competition_date formats consistent (ex. DD Month – DD Month); mark empty blanks as “-”; ensure city names are written in English.
olympics_country.csv – standardize country names; update outdated country names.
olympic_athlete_event_results.csv – make pos include only letters or numbers; mark medal fields as null if empty.
olympic_athlete_bio.csv – add height and weight for all; use consistent born date format (ex. DD-Mon-YY); reorder records by athlete_id; replace non-English letters with English letters in names.
paris/athletes.csv – make data formats consistent; use only English letters; remove duplicate country columns; match quotation marks (use either "" or ''); mark missing data as null.
paris/events.csv – use uppercase for sport tag column values; create a separate column for quantity values.
paris/medallists.csv – use consistent date formats; mark missing data as null; remove country_long; make medal_code non-repetitive.
paris/nocs.csv – remove country_long.
paris/teams.csv – remove country_long; make code values consistent.

How will Paris data organized? How does this relate to the original data file? how will you determine the duplicate athlete entries?
Paris data will be organized in a way that empty fields will be marked as null, only English letter will be used, consistent date formats will be used. It will inlclude the same data from the original data file, but it will be cleaned. Duplicate athlete entries will be determined by having the same name, birth date and country. 

How will you be able to tell if your application was working?
Are there specfic records that you can check?
I can be sure that my application is working if it loads all the data files correctly, handles missing data properly, links the data files properly. 
I can take a known athlete and check their record to verify data linking (with events for example).
