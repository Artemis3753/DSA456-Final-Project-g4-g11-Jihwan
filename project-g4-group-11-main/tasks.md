# Tasks

## Team Members
- Member 1: Anton Samofalov
- Member 2: Anna Sokol
- Member 3: Dipesh Neupane
- Member 4: Jihwan Oh

# Project Tasks Breakdown 

## Task 0: io_and_integration — CSV input/output and project structure

**Member 4 — Jihwan Oh**  
*(CSV Input/Output & Pipeline Integration)*

### Overview
My responsibility is to build robust CSV loading/writing and ensure that `project.py → main()` runs the full pipeline end‑to‑end, returning timing metrics safely.

- **Scope:** Read all base CSVs, load Paris folder data, write `new_*.csv` outputs using provided utilities, and integrate error‑safe I/O into `main()`.

### Input loading
- **Base files (lists of dictionaries):**  
  - `olympic_athlete_bio.csv`  
  - `olympic_athlete_event_results.csv`  
  - `olympics_country.csv`  
  - `olympic_games.csv`
- **Paris folder:**  
  - Load all Paris CSVs from `paris/` (e.g., `athletes.csv`, `medallists.csv`, `nocs.csv`).

### Output writing
- Use provided write utilities (unchanged) to emit:  
  - `new_olympic_athlete_bio.csv`  
  - `new_olympic_athlete_event_results.csv`  
  - `new_olympics_country.csv`  
  - `new_medal_tally.csv`  
- Preserve header order, handle encodings, skip empty rows.

### Pipeline integration
- **main():**  
  - Orchestrate steps: load → clean → integrate Paris → enrich → generate summaries → write outputs.  
  - Return timing metrics.  
  - Validate non‑empty critical datasets before downstream steps.

### Error handling and safety
- **File errors:** graceful fallback with warnings.  
- **Encoding:** try `utf-8`, fallback to `utf-8-sig`.  
- **Row hygiene:** skip empty lines, normalize types.  
- **Schema checks:** verify required columns exist.

### Deliverables
- Fully working `project.py` with `main()`.  
- Complete I/O layer.  
- Integration ready for downstream tasks.

## Task 1: `integrate_paris_data` – Add Paris 2024 Olympic Data

**Member 1 — Anton Samofalov**  
*(Paris Data Integration & ID Matching)*

### Overview

My responsibility is to integrate all Paris 2024 data into the main datasets while preventing duplicates and ensuring consistent athlete IDs across:

* `olympic_athlete_bio.csv`
* `olympic_athlete_event_results.csv`
* `olympics_country.csv`

I implemented three merge functions:

* `merge_paris_bio()`
* `merge_paris_event_results()`
* `merge_paris_countries()`

Only Python built-in data structures (list, dict, set, tuple) and the CSV library were used, following project restrictions.

---
## 1. `merge_paris_bio()` — Advanced Athlete Matching & Integration

This is the most challenging component of the project. I implemented:

###  A Two-Layer Athlete Matching System

To avoid accidental merging of different athletes (same name, same NOC), I built:

#### ** Strong Key Dictionary (with birth year)**

```python
name_clean + "_" + NOC + "_" + sex + "_" + birth_year
```

#### **(B) Fuzzy Key Dictionary (name + NOC + sex only)**

Used when Paris birthdate conflicts with original formatting.

---

### Diacritic Removal

I wrote `_strip_diacritics()` to normalize names like:
- **José** / Jose
- **René** / Rene
- **Łukasz** / Lukasz

---

###  Name Reformatting for Paris Data

Paris CSV stores names as:

```
SURNAME FIRSTNAME
```

Sometimes even:

```
SURNAME1 SURNAME2 FIRSTNAME MIDDLENAME
```

I implemented logic to detect where the surname ends and given names begin, converting everything into:

```
Firstname Middlename Surname
```

---

###  Birthdate Normalization

Because Paris uses `YYYY-MM-DD`, and original uses `dd-Mon-yyyy`, I created:

- **Full date matching**
- **Fallback matching** using 2-digit year → 4-digit conversion
- **Logic to correct century mistakes** caused by `%y` formatting

---

###  ID Assignment

- **Existing athletes** keep their ID
- **New Paris athletes** get a monotonically increasing ID (max+1)

---

###  Output Summary

| Metric | Count |
|--------|-------|
| Original athletes | 155,861 |
| Paris athletes | 11,113 |
| New athletes added | ≈ 11,000 |
| Exact duplicates matched & skipped | 224 |
| **Final merged dataset** | **166,967 rows** |

**Output file:** `new_olympic_athlete_bio.csv`

---

##  2. `merge_paris_event_results()` — Full Paris 2024 Event Integration

This function merges all Paris events using:
- `paris/athletes.csv`
- `paris/medallists.csv`
- `paris/events.csv`
- `paris/teams.csv`

---

###  Key Features I Implemented

#### **Athlete Matching**

Every event result uses the ID generated in `merge_paris_bio()`.

#### **Event Name Normalization**

Using `normalize_event_name()` to remove:
- quotes
- stray spaces
- inconsistent formatting

#### **Duplicate Prevention Strategy**

Two types of duplicates are eliminated:

##### **1. Existing Data Duplicates**

If an event row already exists in the original dataset for edition 63:

```python
(athlete_id, event_name)
```

→ skip it

##### **2. Prevent Double Insertion During Merging**

```python
seen_pairs = set()
```

---

#### **Medal Mapping Logic**

Paris stores medals inconsistently; I unified them:

| Paris format | Converted to |
|--------------|--------------|
| Gold Medal / 1 | Gold |
| Silver Medal / 2 | Silver |
| Bronze Medal / 3 | Bronze |

---

#### **Team Sport Detection Using 3 Mechanisms**

- team codes (`code_team`)
- events listed in `teams.csv`
- presence of words `"Team"` or `"Relay"`

---

#### **Result ID Generation**

Starts from **10,000,000** (far above original dataset)

---

###  Output Summary

| Metric | Count |
|--------|-------|
| Original event rows | 316,834 |
| Paris entries | 2,315 |
| Added events | ≈ 2,195 |
| Duplicates skipped | ≈ 119 |
| **Final merged** | **≈ 319,030 rows** |

**Output file:** `new_olympic_athlete_event_results.csv`

---

##  3. `merge_paris_countries()` — NOC Integration & Deduplication

###  Steps I Implemented

1. **Build a set of existing NOCs** → O(1) lookup
2. **Remove duplicates** from original data (rare but possible)
3. **Add missing NOCs** from Paris dataset
4. **Alphabetical sorting** by country name

---

###  Output Summary

| Metric | Count |
|--------|-------|
| Original countries | 235 |
| Paris NOCs | 224 |
| New additions | 224 |
| **Final merged** | **459** |

**Output file:** `new_olympics_country.csv`

---


## Task 2: `clean_data_formatting` – Clean and Standardize Data Formats

- **`clean_athlete_birthdate`** – Clean and standardize the "born" field in the athlete file to the format `dd-Mon-yyyy`.  
- **`convert_single_date`** – Takes one date string and converts it into a clean format. 
- **`clean_olympics_games_date`** – Reformats start_date, end_date, completion_date to the standard format.  

---

## Task 3: `enrich_data_and_generate_summary` – Enrich Dataset & Generate Medal Summary

- **`add_athlete_age_column`** – Calculate and add athlete age during each Olympic edition.  
- **`add_upcoming_olympics`** – Add entries for Paris 2024 and Milano-Cortina 2026 to olympic_games.csv.  
- **`generate_medal_tally`** – Create `new_medal_tally.csv` with columns:
  
  `edition, edition_id, Country, NOC, number_of_athletes, gold_medal_count, silver_medal_count, bronze_medal_count, total_medals`  

---

## Task Assignment Table

| Member   | Assigned Subtasks                                                                 |
|----------|-------------------------------------------------------------------------------------|
| Anton Samofalov |-`merge_paris_bio` <br> -`merge_paris_event_results` <br>- `merge_paris_countries` <br> -`check_duplicates` <br> -`name_normalization (normalize_name, surname handling)` <br> -`event_normalization (normalize_event_name)` <br> -`matching_logic (birth-year / birthdate fuzzy matching)` <br>|
| Anna Sokol | - `clean_athlete_birthdate`  <br> - `convert_single_date` <br> - `clean_olympics_games_date` <br>             |
| Dipesh Neupane | - `generate_new_medal_tally` <br> -`calculate_age_at_event` <br> -`attach_age_to_event_results` <br> -`data_generation_pipeline` <br> - `medal_aggregation_logic` <br> -`games_level_summary_production` <br> |
| Jihwan Oh | - `csv_input_loading` <br> - `csv_output_writing` <br> - `paris_folder_loading` <br> - `main_pipeline_and_metrics`<br> - `io_error_handling_and_row_hygiene` |

---
