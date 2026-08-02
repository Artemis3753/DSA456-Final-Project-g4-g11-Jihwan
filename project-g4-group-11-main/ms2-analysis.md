# Milestone 2 Analysis
# Task 1: Adding the Paris Data Olypics data
## 1. Assumtions and Decisions Made

### 1.1 Reconciling Paris Data with Existing Data

Since Paris 2024 datasets contain formats that do not match the original Olympic datasets, the following assumtions and decisions were made:

The find duplicates in existing athletes the following key was used:

```
key = normalized_name + "_" + noc + "_" + sex
```

- Dates are not cleaned in Paris dataset
- Mirth year cannot be used reliably to match

If the key already exists - athlete is not added   
If not - new athlete_id is assinged and stored.

#### Handling Missing or Incomplete Data

Several fields in Paris datasets are incomplete:
- height/weight may be empty

#### Event Results Decisions
- result_id is generated starting at 10,000,000

Medal-type strings were normalized:
- "Gold Medal" - Gold
- "Silver Medal" - Silver
- "Bronze Medal" - Bronze

#### Team Sports Handling

Paris datasets contain team sports in two different forms:
- athletes.csv → events per athlete
- medallists.csv → code_team per athlete
- teams.csv → list of team event codes

## 2. Data Structures Used

### 2.1. Dictionary (dict)
Used  for:
- athlete lookup 
- medal lookup
- mapping event and sport
- mapping Paris "code_athlete" and new athlete IDs
- duplicate detection (seen_pairs, old_pairs)

**Reason:**  
Fast O(1) lookup is essential because datasets exceed 300,000 rows.

### 2.2. Set (set)

Sets were used for:
- quick duplicate detection
- ensuring no duplicate (athlete_id, result_id) is added
- storing team events
- storing existing Paris results to avoid re-inserting duplicates

**Reason:**  
Membership checks in sets are O(1), unlike lists which are O(n).

### 2.3. Lists

Used for:
- storing merged CSV rows
- preserving dataset order
- representing events and disciplines from Paris datasets

### 2.4. ast.literal_eval

Used to parse string lists like:

```python
"['Cycling Road', 'Track']"
```

Safer than eval() and handles nested structures.

## 3. General Data Processing Flow

The program consists of three major pipelines:

### 3.1. Cleaning Pipeline (Task 2)

Executed before merging, only on original datasets:
- clean_athlete_birthdate normalizes date formats
- clean_olympics_games_date normalizes Olympic event dates
- All dates converted to dd-Mon-yyyy

Handles:
- year-only
- year+month
- ambiguous formats
- ranges like "12–25 July"

This ensures consistent data for Task 3 (age calculation).

### 3.2. Paris Data Merging Pipeline (Task 1)

This is the heaviest part:

#### 3.2.1. merge_paris_bio

- Match and merge Paris athlete data with original bio
- Create new athlete IDs for unmatched athletes
- Build two lookup dictionaries (with and without birth year)

#### Function Overview

```python
def merge_paris_bio(original_bio, paris_bio):
    # Merges Paris athlete data into olympic_athlete_bio.csv
    # Handles duplicates using name + NOC + sex + birth year
    # Returns merged dataset, code→athlete_id map, and operation log
```
#### Variable Definitions

Let **a** - number of rows in `olympic_athlete_bio.csv`
Let **p** - number of rows in `paris/athletes.csv`
Let **L** - average character length of a name
Let **T(a, p, L)** - number of operations performed

```python
merged = original_bio[:]                         # 1 
log = []                                         # 1 

header = original_bio[0]                         # 1 
id_idx = header.index("athlete_id")              # a + 1
name_idx = header.index("name")                  # a + 1
sex_idx = header.index("sex")                    # a + 1
noc_idx = header.index("country_noc")            # a + 1
born_idx = header.index("born")                  # a + 1

athlete_dict = {}                                # 1 
athlete_dict_no_year = {}                        # 1 
code_to_id = {}                                  # 1 
max_id = 0                                       # 1 
```

**Subtotal:**
```
T₁ = 1 + 1 + 1 + 5a + 9 = 5a + 12
```

```python
for row in original_bio[1:]:                      # (a - 1) 
    name_clean = normalize_name(row[name_idx])    #  O(L)
    noc = row[noc_idx].strip().upper()            # 3 
    sex = row[sex_idx].strip().upper()            # 3 
    birth = row[born_idx].strip()                 # 2 

    parts = birth.split("-")                      # 1 
    if len(parts) == 3: birth_year = parts[2]     # 3

    key_with_year = name_clean + "_" + noc + "_" + sex + "_" + birth_year   # 7
    key_no_year   = name_clean + "_" + noc + "_" + sex                       # 5 

    athlete_dict[key_with_year] = athlete_id       # 1

    if key_no_year not in athlete_dict_no_year:    # O(1)
         athlete_dict_no_year[key_no_year] = []    # 1 
    athlete_dict_no_year[key_no_year].append(...)  # 1 

    athlete_id_val = int(athlete_id)               # 1 
     if athlete_id_val > max_id:       # 1
         max_id = athlete_id_val       # 1 
```
**Subtotal:**
```
T₂ = (a-1)(O(L)+30) = O(aL) + 30a - 30
```
```python
p = paris_bio[0]                                   # 1 
p_name = p.index("name")                           # p + 1
p_sex = p.index("gender")                          # p + 1 
p_born = p.index("birth_date")                     # p + 1 
p_noc = p.index("country_code")                    # p + 1 
p_height = p.index("height")                       # p + 1 
p_weight = p.index("weight")                       # p + 1 
p_country = p.index("country")                     # p + 1 
p_code = p.index("code")                           # p + 1 
```

**Subtotal:**

```
T₃ = 9 + 8p
```
```python
for r in paris_bio[1:]:                             # (p - 1) 
```

```python
    name_raw = r[p_name].strip()                    # O(L)
    if '(' in name_raw and ')' in name_raw:         # O(L)
        remove suffix                               # O(L)
    
    name_parts = name_raw.split()                   # O(L)
```

**Subtotal:** `O(L)`

---

```python
    for part in name_parts:                          # ≤ ~8 parts (constant)
        uppercase_ratio = ...                        # O(len(part)) ≤ O(L)
```

**Worst-case:** Loop through small constant number of parts, each with length ≤ L

**Subtotal:** `O(L)`

---


```python
    rebuild name                                     # O(L)
```
**Subtotal:** `O(L)`

---


```python
    name_clean = normalize_name(name)                # O(L)
```

**Subtotal:** `O(L)`

---

**Total name processing block:**

```
T_name_block = O(L) + O(L) + O(L) + O(L) = O(L)
```

---


```python
    sex_raw = r[p_sex].strip()                       # 2 
    sex = ...                                        # 1 
    noc = r[p_noc].strip().upper()                   # 3 
    born = r[p_born].strip()                         # 2 
```

**Subtotal:** `8 operations (constant)`

---


```python
    parts = born.split("-")                          # O(L)
    birth_year = parts[0]                            # 1 operation
```

**Subtotal:** `O(L)`

---


##### **Attempt 1: Strict Match**

```python
    key_with_year in athlete_dict                    # O(1)
```


```python
    key_no_year in athlete_dict_no_year              # O(1)
    for candidate in candidate_list:                 # worst case: O(a)
        normalized_paris = convert_single_date       # O(L)
        compare with candidate birth                 # O(L)
        maybe parse 2-digit year                     # O(L)
```

**Worst-case per candidate:** `O(L) + O(L) + O(L) = O(L)`

**Worst-case number of candidates:** `O(a)`

**Fuzzy match total:**

```
T_fuzzy_match = O(a) · O(L) = O(aL)
```

---

```python
    new_id = str(next_id)                            # 1 
    athlete_dict[key_with_year] = new_id             # 1 
    athlete_dict_no_year[key_no_year].append(...)    # 1 
    code_to_id[...] = new_id                         # 1 
    
    height = r[p_height].strip(); if "0": ""         # 2 
    weight = r[p_weight].strip(); if "0": ""         # 2 
    
    merged.append(new_row)                           # 1 
    log.append(...)                                  # 1 
```

**Subtotal:** `≈ 10 operations (constant)`

---

### **Per Paris Row Total**

```
T_Paris_row = O(L) + O(L) + O(aL) + O(1)
```

```
T_Paris_row = O(aL)
```

### **Loop of p Rows**

```
T₄ = (p-1) O(aL) = O(apL)
```

---


```python
missing_codes = [...]                                # p - 1
log.append(f"Missing codes: {missing_codes}")      # 1 
```

**Subtotal:**

```
T₅ = p - 1 + 1 = p
```

---

#### Total Runtime Function

##### Sum All Components:

```
T(a, p, L) = T₁ + T₂ + T₃ + T₄ + T₅
```

```
T(a, p, L) = (5a + 12) + (O(aL) + 30a - 30) + (8p + 9) + O(apL) + p
```

#### Simplify:

```
T(a, p, L) = O(apL) + O(aL) + 35a + 9p - 9
T(a, p, L) = O(apL) + O(aL) + O(a) + O(p)
```

#### Dominant Term:

```
T(a, p, L) = O(apL)
```

---

##  Final Complexity Conclusion

> **`merge_paris_bio` runs in O(apL) time**

### Because:

Each of the **p** Paris athletes may need to compare birthdates against up to **a** original athletes, and each comparison performs **O(L)** character operations (removing diacritics, Unicode category checks, string normalization).

---

#### 3.2.2. merge_paris_event_results

This function integrates Paris 2024 event results into the existing `olympic_athlete_event_results.csv`.  
It combines information from multiple Paris datasets:

- **paris/athletes.csv** → provides athlete codes, names, NOCs, and listed events/disciplines  
- **paris/medallists.csv** → provides medal type, medal position, and team codes  
- **paris/teams.csv** → identifies team events and team codes  
- **paris/events.csv** → maps event names to sports  
- **athlete_dict** → ensures consistent athlete_id assignment from `merge_paris_bio`

Per athlete:
- Collect all declared events from `athletes.csv`  
- Add medal-derived events from `medallists.csv` to avoid missing medal-only entries  
- Resolve event → sport using `event_to_sports`, intersect with disciplines if multiple candidates, otherwise fallback to first discipline  
- Determine medal and position:
  - Convert `medal_code` values like `1.0` → `"1"`  
  - If missing, infer position from medal type (`Gold=1`, `Silver=2`, `Bronze=3`)  
- Determine `isTeamSport`:
  - True if event is in `team_events` (parsed from `teams.csv`), or contains `"Team"`/`"Relay"`, or has valid `code_team`  
- Generate unique `result_id` starting at `10_000_000`  
- Deduplicate using:
  - **existing_paris_events** (already present in edition_id=63)  
  - **seen_pairs** (added during current merge)  
  - **old_pairs** (global uniqueness of result_id)


#### Data structures used (built-in Python)
- **Dictionary:**
  - **event_to_sports:** key = normalized event name; value = list of possible sports.
    - Fast O(1) mapping from event to sport; supports ambiguous events with multiple sports.
  - **medal_lookup:** key = `code_athlete + "|||" + event`; value = `(medal, team_code, position)`.
    - Direct O(1) retrieval of medal info per athlete-event; avoids repeated scans of medallists.
  - **medals_by_athlete:** key = `code_athlete`; value = list of `(event, medal, team_code, position)`.
    - Grouped access O(1) for all medals of one athlete; simplifies merging when events list is incomplete.
- **Set:**
  - **team_events:** normalized event names considered team sports.
    - O(1) membership check for team classification; built from teams.csv (including parsed lists).
  - **existing_paris_events:** tuple `(athlete_id, event)` for rows already present with `edition_id="63"`.
    - O(1) duplicate detection against original results; prevents re-inserting Paris rows.
  - **seen_pairs:** tuple `(athlete_id, event)` created during current merge.
    - O(1) protection against intra-run duplicates.
  - **old_pairs:** string `"athlete_id_result_id"` tracks used result IDs.
    - Ensures uniqueness of `result_id` across the entire file without linear searches.
- **List:**
  - **merged:** final list-of-lists representing the output CSV rows.
    - Preserves order and remains compatible with CSV writer; append is amortized O(1).



#### General data manipulation flow
- **Normalize and index:** build constant-time lookup tables from `events.csv`, `medallists.csv`, and `teams.csv`.
- **Iterate athletes:** for each Paris athlete (from `athletes.csv`), parse `events` and `disciplines` (string lists) and normalize event names.
- **Combine sources:** union the athlete’s declared events with medal-derived events to avoid missing medal-only events.
- **Resolve sport:** use `event_to_sports`; if multiple candidates, intersect with `disciplines`; otherwise fall back to first discipline.
- **Name resolution:** athlete names are taken from `merged_bio` if available, ensuring consistent formatting across datasets.
- **Medal/position:** pull from `medal_lookup`; convert `medal_code` like `1.0` to `"1"`, or infer position from medal type. Invalid or non-numeric `medal_code` values are safely ignored.
- **Team flag:** mark true if event is in `team_events`, contains `"Team"`/`"Relay"`, or has valid `code_team`. Team sports are also confirmed if `code_team` exists in `team_lookup`.
- **Deduplicate:** skip if `(athlete_id, event)` is in `existing_paris_events` or `seen_pairs`.
- **Result ID uniqueness:** `old_pairs` tracks composite keys `(athlete_id_result_id)` to guarantee global uniqueness across all results.
- **Emit row:** append a fully-populated result with a unique `result_id` starting from `10_000_000`.

#### Duplicate Handling
- **existing_paris_events** → prevents re-adding athlete-event pairs already present in edition_id 63  
- **seen_pairs** → ensures no duplicate athlete-event pairs are added during the merge  
- **old_pairs** → ensures unique result_id assignment across all results

### Function Time Complexity Analysis

Let **n** represent the number of rows in `olympic_athlete_event_results.csv`  
Let **p** represent the number of rows in `paris/athletes.csv`  
Let **m** represent the number of rows in `paris/medallists.csv`  
Let **t** represent the number of rows in `paris/teams.csv`  
Let **e** represent the number of rows in `paris/events.csv`  

Let **T(n, p, m, t, e)** represent the number of operations performed by `merge_paris_event_results` when given lists of length *n*, *p*, *m*, *t*, and *e* respectively.

```python
def merge_paris_event_results(original_results, paris_athletes, paris_medallists, athlete_dict, teams, events_file):
    merged = original_results[:] # 1
    header = original_results[0] # 1

    # Build athlete_id → name lookup
    athlete_id_to_name = {} # 1
    if merged_bio: # 1
        bio_header = merged_bio[0] # 1
        bio_id_idx = bio_header.index("athlete_id") # 2
        bio_name_idx = bio_header.index("name") # 2
        for row in merged_bio[1:]: # b - 1
            athlete_id_to_name[row[bio_id_idx]] = row[bio_name_idx] # 1

    res_athlete_id = header.index("athlete_id") # 2
    res_result_id  = header.index("result_id") # 2
    res_event      = header.index("event") # 2
    res_edition_id = header.index("edition_id") # 2

    old_pairs = {f"{r[res_athlete_id]}_{r[res_result_id]}" for r in original_results[1:]} # 3n

    existing_paris_events = set() # 1
    for r in original_results[1:]: # n - 1
        if r[res_edition_id].strip() == "63": # 3
            athlete_id = r[res_athlete_id].strip() # 2
            event = normalize_event_name(r[res_event]) # 3
            if athlete_id and event: # 2
                existing_paris_events.add((athlete_id, event)) # 1

    event_to_sports = {} # 1
    if events_file: # 1
        e_header = events_file[0] # 1
        e_event = e_header.index("event") # 2
        e_sport = e_header.index("sport") # 2
        for row in events_file[1:]: # e - 1
            event_name = normalize_event_name(row[e_event]) # 3
            sport_name = row[e_sport].strip() # 2
            if event_name and sport_name: # 2
                if event_name not in event_to_sports: # 1
                    event_to_sports[event_name] = [] # 1
                if sport_name not in event_to_sports[event_name]: # 1
                    event_to_sports[event_name].append(sport_name) # 1

    team_lookup = set() # 1
    team_events = set() # 1
    if teams: # 1
        t_header = teams[0] # 1
        t_code = t_header.index("code") # 2
        t_events = t_header.index("events") # 2
        for row in teams[1:]: # t - 1
            team_lookup.add(row[t_code].strip()) # 2
            event_name_raw = row[t_events].strip() # 2
            if event_name_raw: # 1
                try:
                    event_list_from_team = ast.literal_eval(event_name_raw) # k_t
                    for event_item in event_list_from_team: # k_t
                        team_events.add(normalize_event_name(event_item)) # 2
                except (ValueError, SyntaxError):
                    team_events.add(normalize_event_name(event_name_raw)) # 2

    medal_lookup = {} # 1
    medals_by_athlete = {} # 1
    medal_to_position = {"Gold": "1", "Silver": "2", "Bronze": "3"} # 1
    if paris_medallists: # 1
        m = paris_medallists[0] # 1
        m_code = m.index("code_athlete") # 2
        m_event = m.index("event") # 2
        m_medal = m.index("medal_type") # 2
        m_team = m.index("code_team") # 2
        m_medal_code = m.index("medal_code") # 2
        for row in paris_medallists[1:]: # m - 1
            code = row[m_code].strip() # 2
            event = normalize_event_name(row[m_event]) # 2
            medal_raw = row[m_medal].strip().lower() # 3
            team_code = row[m_team].strip() # 2
            position = row[m_medal_code].strip() # 2
            # Medal mapping ~3
            if medal_raw.startswith("gold"): medal = "Gold"
            elif medal_raw.startswith("silver"): medal = "Silver"
            elif medal_raw.startswith("bronze"): medal = "Bronze"
            else: medal = ""
            key = code + "|||" + event # 1
            medal_lookup[key] = (medal, team_code, position) # 1
            if code not in medals_by_athlete: # 1
                medals_by_athlete[code] = [] # 1
            medals_by_athlete[code].append((event, medal, team_code, position)) # 1

    next_result_id = 10_000_000 # 1

    a = paris_athletes[0] # 1
    a_code = a.index("code") # 2
    a_name = a.index("name") # 2
    a_noc = a.index("country_code") # 2
    a_events = a.index("events") # 2
    a_disciplines = a.index("disciplines") # 2

    seen_pairs = set() # 1

    for row in paris_athletes[1:]: # p - 1
        code_athlete = row[a_code].strip() # 2
        if not code_athlete or code_athlete not in athlete_dict: # 1
            continue
        athlete_id = athlete_dict[code_athlete] # 1
        noc = row[a_noc].strip().upper() # 3
        name = athlete_id_to_name.get(athlete_id, row[a_name].strip()) # 2

        events_str = row[a_events].strip() # 2
        disciplines_str = row[a_disciplines].strip() # 2

        events_list = [] # 1
        disciplines_list = [] # 1
        if events_str: # 1
            try: events_list = ast.literal_eval(events_str) # k_e
            except: pass
        if disciplines_str: # 1
            try: disciplines_list = ast.literal_eval(disciplines_str) # d
            except: pass

        fallback_sport = disciplines_list[0].strip() if disciplines_list and disciplines_list[0] else "" # 3
        disciplines_set = set(d.strip() for d in disciplines_list if d.strip()) # d

        athlete_medals = medals_by_athlete.get(code_athlete, []) # 1
        athlete_events_with_medals = {normalize_event_name(evt):(med,tm,pos) for evt,med,tm,pos in athlete_medals} # r

        all_events = set() # 1
        for e in events_list: # k_e
            normalized = normalize_event_name(str(e)) # 3
            if normalized: all_events.add(normalized) # 1
        all_events.update(athlete_events_with_medals.keys()) # r

        for event_name in all_events: # k_e + r
            if not event_name: # 1
                continue
            pair_key = (athlete_id, event_name) # 1
            if pair_key in existing_paris_events: # 1
                continue
            if pair_key in seen_pairs: # 1
                continue
            seen_pairs.add(pair_key) # 1

            sport = fallback_sport # 1
            if event_name in event_to_sports: # 1
                possible_sports = event_to_sports[event_name] # 1
                if len(possible_sports) == 1: sport = possible_sports[0] # 1
                elif possible_sports: # 1
                    matching = disciplines_set & set(possible_sports) # d
                    sport = matching.pop() if matching else possible_sports[0] # 1

            if not sport and disciplines_list: # 1
                sport = disciplines_list[0].strip() if disciplines_list[0] else "" # 1

            medal = "" # 1
            position = "" # 1
            is_team_sport = event_name in team_events or "Team" in event_name or "Relay" in event_name # 1

            if event_name in athlete_events_with_medals: # 1
                medal, team_code, position = athlete_events_with_medals[event_name] # 1
                if team_code and team_code in team_lookup: # 1
                    is_team_sport = True # 1
                if position: # 1
                    try:
                        position = str(int(float(position))) # 1
                    except:
                        position = "" # 1
                if not position and medal: # 1
                    position = medal_to_position.get(medal, "") # 1

            result_id = str(next_result_id) # 1
            next_result_id += 1 # 1

            dup_key = f"{athlete_id}_{result_id}" # 1
            if dup_key in old_pairs: # 1
                continue
            old_pairs.add(dup_key) # 1

            if event_name and sport: # 1
                new_row = [
                    "2024 Summer Olympics", # 1
                    "63", # 1
                    noc, # 1
                    sport, # 1
                    event_name, # 1
                    result_id, # 1
                    name, # 1
                    athlete_id, # 1
                    position, # 1
                    medal, # 1
                    "True" if is_team_sport else "False" # 1
                ] # ~11

                merged.append(new_row) # 1

    return merged, [] # 1

```
Header setup: (1 + 1 + 4×2) = 10

Build old_pairs: 3n

Build existing_paris_events: ~ (n - 1) × (3 + 2 + 3 + 2 + 1) ≈ 11n

Build event_to_sports: ~ (e - 1) × (3 + 2 + 2 + 1 + 1) ≈ 9e

Build team_lookup and team_events: ~ (t - 1) × (2 + 2 + 1 + 2k) ≈ 7t + 2tk

Build medal_lookup and medals_by_athlete: ~ (m - 1) × (2 + 2 + 3 + 2 + 2 + 3 + 1 + 1 + 1) ≈ 17m

Athlete loop: ~ (p - 1) × (2 + 3 + 2 + 2 + 2 + 2 + 1 + 1 + k_e×(3+1+1) + r×(…)) ≈ Cp + (k_e + r)p

$$
T(n, p, m, t, e) = 3n + 11n + 9e + (7t + 2tk) + 17m + Cp + (k_e + r)p
$$

$$
T(n, p, m, t, e) = 14n + 9e + 17m + (7t + 2tk) + (C + k_e + r)p
$$

Since $k, k_e, r$ are small bounded constants (few events per team/athlete, few medals per athlete), they fold into coefficients. Therefore:

$$
T(n, p, m, t, e) = O(n + p + m + t + e)
$$

#### 3.2.3. merge_paris_countries

- Deduplicate old countries
- Add new NOC entries
- Sort alphabetically by country name

### Function Overview
```python
def merge_paris_countries(original_countries, paris_nocs):
    # Merges and deduplicates country data from two sources
    # Returns merged list and operation log
```
Let **c** represent number of rows in `olympics_country.csv`   
Let **pc** represent number of rown in `paris/nocs.csv`   
Let T(c,pc) represent the number of operation performed by merge_paris_countries when given a list of length c and a list of length pc

```python
header = original_countries[0]              # 1 
noc_idx = header.index("noc")               # c
name_idx = header.index("country")          # c
log = []                                    # 1 
countriesSet = set()                        # 1 
deduplicated = [header]                     # 1

for country in original_countries[1:]:          # (c - 1) 
    key = country[noc_idx].strip().upper()      # 4 
    if key not in countriesSet:                 # O(1) 
        deduplicated.append(...)                # 1 
        countriesSet.add(key)                   # 1 
    else:
        log.append(...)                         # 1
paris_header = paris_nocs[0]                # 1 operation
paris_nocs_idx = paris_header.index("code") # pc
paris_nocs_name = paris_header.index("country") # pc

for row in paris_nocs[1:]:                  # pc - 1 
    noc = row[paris_nocs_idx].strip().upper()                # 2
    name = row[paris_nocs_name].strip()                       # 1 
    if noc in countriesSet:                 # O(1) 
        continue
    new_country = [noc, name]               # 1 
    merged_nocs.append(new_country)         # 1 
    countriesSet.add(noc)                   # 1 
    log.append("ADDED NOC ..."  + noc)       # 1
merged_nocs = [merged_nocs[0]] + sorted(merged_nocs[1:], key=lambda x: x[name_idx])  # (c+pc) log(c + pc)
```

```
T(c, pc) = (2c + 4) + 7(c - 1) + 2pc + 1 + 8(pc - 1) + (c + pc) log(c + pc) =  9c + 10pc - 10 + (c+pc) log(c+pc)
```
The dominating term is (c+pc) log(c+pc)
Therefore:
T(c,pc) is O((c+pc) log(c+pc))

# Task 2: Cleaning the data
## 1. Assumptions and Decisions Made

### 1.1 Dates
All dates in all files have to have the same date format, in my case (DD-Mon-YYYY). In order to complete this, I have created a separate function convert_single_date(), that fixes a date in a different format of even, incomplete date. The way I fixed incomlete date is the following: 
* year only – day is set to 01 and month to Jan
* month and year only – day is set to 01
* day and year only – month is set to Jan
* data includes words such as: 'Spring' – month is set to the first of season
* unprecise date that includes 'eary' or 'late' – extracts the year, day set to 01 and month to Jan.

### 1.2 Paris Olympics with Other data
Paris 2024 data looked different from older data, I fixed the date, by calling convert_single_date. Moreover, I manually correct start and end dates. 

### 1.3 Missing Data
If a data for a specific field was missing or said "uknown"/"N/A"/"none", I changes the missing data to the empty string. In case of a raw having a completion date, I filled up start_date and end_date from the completion_date. 

## 2. Data Structures (Python’s built-in structures)

### 2.1 Lists
Used for:
* all CSV rows
* merged Paris data
* event and athlete records
#### Reason:
Lists match the structure of the CSV files and keep the original order.

### 2.3 Dictionaries (dict)
Used for:
* caching converted dates
* mapping month names to numbers
* fixing Paris data by edition_id
#### Reason:
Fast O(1) lookup is essential because datasets exceed 300,000 rows.

## 3. General Data Processing Flow
My program cleans and standardizes dates before merging data. It goes through each row, strips extra spaces, and converts dates to a single format: DD-Mon-YYYY.
* Lists hold the rows from CSV files. They are easy to loop through and let me access columns quickly.
* Dictionaries are used to cache already cleaned dates. The key is the original date string, and the value is the cleaned date. This makes lookups super fast (O(1)) and avoids re-parsing the same date many times.
* Strings are processed to fix incomplete dates like year-only (1904 → 01-Jan-1904) or month + year (July 1904 → 01-Jul-1904).
The program works row by row: it cleans dates, checks the cache, and updates the dataset. Using dictionaries saves a lot of time, while lists keep the data in the same order as the CSVs.

## 4. Function Time Complexity Analysis
Let n represent the number of rows in olympic_athlete_event_results.csv
Let p represent the number of rows in paris/athletes.csv
Let m represent the number of rows in paris/medallists.csv
Let t represent the number of rows in paris/teams.csv
Let e represent the number of rows in paris/events.csv
### convert_single_date
Let T(1) represent the number of operations to parse a single date string.
```python
def convert_single_date(s, edition_year=None, is_birthdate=False):
    if not s:                               # 1
        return ''                            # 1
    s = s.strip()                           # 1
    if not s:                               # 1
        return ''                            # 1

    if s.lower() in {"unknown", "n/a", "na", "none"}:  # 1
        return ''                            # 1

    import re                               # 1
    s = re.sub(r"\s+", " ", s)             # O(1)

    cache_key = (s, edition_year, is_birthdate)  # 1
    if cache_key in _date_cache:            # O(1)
        return _date_cache[cache_key]       # 1

    if len(s) == 11 and s[2] == '-' and s[6] == '-':  # 1
        try:
            datetime.strptime(s, "%d-%b-%Y")   # O(1)
            _date_cache[cache_key] = s         # 1
            return s                           # 1
        except:
            pass                               # 1

    if len(s) == 9 and s[2] == '-' and s[6] == '-':   # 1
        try:
            date = datetime.strptime(s, "%d-%b-%y")  # O(1)
            year = date.year                          # 1
            if is_birthdate and year > 2009:         # 1
                year -= 100                           # 1
            elif not is_birthdate and year > 2025:   # 1
                year -= 100                           # 1
            if year != date.year:                     # 1
                date = date.replace(year=year)       # 1
            result = date.strftime('%d-%b-%Y')       # 1
            _date_cache[cache_key] = result          # 1
            return result                             # 1
        except:
            pass                                      # 1

    if len(s) == 10 and s[4] == '-' and s[7] == '-':  # 1
        try:
            date = datetime.strptime(s, "%Y-%m-%d")   # O(1)
            result = date.strftime('%d-%b-%Y')        # 1
            _date_cache[cache_key] = result           # 1
            return result                             # 1
        except:
            pass                                      # 1

    if len(s) == 7 and s[4] == '-':                  # 1
        try:
            date = datetime.strptime(s + "-01", "%Y-%m-%d")  # O(1)
            result = date.strftime('%d-%b-%Y')                 # 1
            _date_cache[cache_key] = result                    # 1
            return result                                      # 1
        except:
            pass                                                 # 1

    if s.isdigit() and len(s) == 4:                  # 1
        result = f"01-Jan-{s}"                        # 1
        _date_cache[cache_key] = result               # 1
        return result                                 # 1

    s_lower = s.lower()                               # 1
    if 'circa' in s_lower or 'c.' in s_lower or 'approx' in s_lower or 'about' in s_lower:  # 1
        year_match = re.search(r'\b(1[89]\d{2}|20[0-2]\d)\b', s)  # O(1)
        if year_match:                               # 1
            result = f"01-Jan-{year_match.group(1)}" # 1
            _date_cache[cache_key] = result          # 1
            return result                             # 1

    or_match = re.search(r'\(?(1[89]\d{2}|20[0-2]\d)\s+or\s+(1[89]\d{2}|20[0-2]\d)\)?', s_lower)  # O(1)
    if or_match:                                     # 1
        result = f"01-Jan-{or_match.group(1)}"      # 1
        _date_cache[cache_key] = result             # 1
        return result                                # 1

    parts = s.split()                                # O(1)
    if len(parts) == 2:                              # 1
        m, y = parts                                 # 1
        if y.isdigit() and len(y) == 4 and m.lower() in MONTHS:  # 1
            mon = datetime(2000, MONTHS[m.lower()], 1).strftime("%b")  # O(1)
            result = f"01-{mon}-{y}"                # 1
            _date_cache[cache_key] = result         # 1
            return result                             # 1

    for fmt in DATE_FORMATS:                          # O(F) depends on format constants
        try:
            date = datetime.strptime(s, fmt)          # O(1)
            year = date.year                           # 1
            if is_birthdate and '%y' in fmt:         # 1
                if year > 2010:                       # 1
                    year -= 100                       # 1
            elif not is_birthdate:                    # 1
                if year > 2025:                       # 1
                    year -= 100                       # 1
                elif edition_year and edition_year < 2000 and 2000 <= year < edition_year + 30:  # 1
                    year -= 100                       # 1
            if year != date.year:                      # 1
                date = date.replace(year=year)        # 1
            result = date.strftime('%d-%b-%Y')        # 1
            _date_cache[cache_key] = result           # 1
            return result                             # 1
        except:
            continue                                   # 1

    month_year = re.search(r"\b(January|February|...)\b.*?(1[89]\d{2}|20[0-2]\d)", s, re.IGNORECASE)  # O(1)
    if month_year:                                     # 1
        m = month_year.group(1).lower()               # 1
        y = month_year.group(2)                       # 1
        mon = datetime(2000, MONTHS[m], 1).strftime("%b")  # O(1)
        result = f"01-{mon}-{y}"                      # 1
        _date_cache[cache_key] = result               # 1
        return result                                 # 1

    if s.isdigit() and len(s) == 4:                  # 1
        result = f"01-Jan-{s}"                        # 1
        _date_cache[cache_key] = result               # 1
        return result                                 # 1

    _date_cache[cache_key] = ""                       # 1
    return ""                                         # 1
```
Since almost all operations are constant, T(1) = O(1). 
### clean_athlete_birthdate
Let T(a) represent the number of operations performed by clean_athlete_birthdate given a as athlete records.
```python
def clean_athlete_birthdate(data):
    log = []                                          # 1
    header = data[0]                                  # 1
    born_idx = header.index("born")                  # 1

    for athlete in data[1:]:                          # O(a)
        original = athlete[born_idx]                 # 1
        if original:                                  # 1
            original_stripped = original.strip()      # 1
            new_date = convert_single_date(original_stripped, is_birthdate=True)  # O(1)
            if new_date == '' and original_stripped != '':  # 1
                log.append(f'Error parsing date: {original_stripped}')  # O(1)
            athlete[born_idx] = new_date             # 1
        else:
            athlete[born_idx] = ""                   # 1
    return data, log                                 # 1
```
T(a) = 4a = O(a), where 4 is number operations per athlete.
### clean_olympics_games_date
Let T(n) represent the number of operations performed for n game records.
```python
clean_olympics_games_date: # 1
    cleaned_data = data[:] # O(g)
    log = [] # 1
    header = cleaned_data[0] # 1
    start_idx = header.index("start_date") # O(h) - header size
    end_idx = header.index("end_date") # O(h)
    comp_idx = header.index("competition_date") # O(h)
    year_idx = header.index("year") # O(h)
    edition_id_idx = header.index("edition_id") # O(h)

    def fix_date(date, year): # 1
        if not date or not date.strip(): # 1
            return '' # 1
        date = date.strip() # O(1) 
        parts = date.split() # O(1)
        has_year = False # 1
        if parts and parts[-1].isdigit() and len(parts[-1]) == 4: # 1
            has_year = True # 1
        else: # 1
            for part in parts: # O(1)
                if part.isdigit() and len(part) == 4: # 1
                    has_year = True # 1
                    break # 1
        if not has_year: # 1
            date = f'{date} {year}' # 1
        year_int = int(year) if year.isdigit() else None # 1
        result = convert_single_date(date, year_int) # O(1) 
        return result # 1
    for row in cleaned_data[1:]: # g - 1
        year = row[year_idx].strip() # O(1)
        row[start_idx] = fix_date(row[start_idx], year) # O(1)
        row[end_idx] = fix_date(row[end_idx], year) # O(1)
        comp = row[comp_idx].strip() # O(1)
        if comp in ['', '—', '–']: # O(1)
            if row[start_idx] and row[end_idx]: # O(1)
                row[comp_idx] = f"{row[start_idx]} to {row[end_idx]}" # O(1)
            else: # 1
                row[comp_idx] = '' # 1
        elif '–' in comp or '-' in comp or ' to ' in comp.lower(): # O(1)
            comp_clean = comp.replace('–', '-').replace('—', '-') # O(1)
            if ' to ' in comp_clean.lower(): # O(1)
                chunks = comp_clean.lower().split(' to ', 1) # O(1)
            else: # 1
                chunks = comp_clean.split('-', 1) # O(1)
            chunks = [p.strip() for p in chunks if p.strip()] # O(1)
            if len(chunks) == 2: # 1
                start_str = chunks[0] # 1
                end_str = chunks[1] # 1
                end_parts = end_str.split() # O(1)
                end_year = None # 1
                for part in end_parts: # O(1)
                    if part.isdigit() and len(part) == 4: # 1
                        end_year = part # 1
                        break # 1
                effective_year = end_year if end_year else year # 1
                if start_str.isdigit() and not any(c.isalpha() for c in start_str): # O(1)
                    month_found = None # 1
                    for part in end_parts: # O(1)
                        if any(month.lower() in part.lower() for month in ["january","february","march","april","may","june","july","august","september","october","november","december","jan","feb","mar","apr","may","jun","jul","aug","sep","sept","oct","nov","dec"]): # O(1)
                            month_found = part # 1
                            break # 1
                    if month_found: # 1
                        start_str = f'{start_str} {month_found}' # 1
                start = fix_date(start_str, effective_year) # O(1)
                end = fix_date(end_str, effective_year) # O(1)
                if start and end: # 1
                    row[comp_idx] = f'{start} to {end}' # O(1)
                elif start: # 1
                    row[comp_idx] = start # 1
                elif end: # 1
                    row[comp_idx] = end # 1
                else: # 1
                    row[comp_idx] = '' # 1
            else: # 1
                row[comp_idx] = fix_date(comp, year) # O(1)
        else: # 1
            row[comp_idx] = fix_date(comp, year) # O(1)

    for row in cleaned_data[1:]: # g - 1
        comp = row[comp_idx].strip() # O(1)
        if " to " in comp: # O(1)
            start_range, end_range = comp.split(" to ", 1) # O(1)
            if row[start_idx].strip() == "": # O(1)
                row[start_idx] = start_range # O(1)
            if row[end_idx].strip() == "": # O(1)
                row[end_idx] = end_range # O(1)

    updates = { # 1
        "63": {"start_date": "26-Jul-2024", "end_date": "11-Aug-2024", "competition_date": "26-Jul-2024 to 11-Aug-2024"}, # 1
        "72": {"start_date": "06-Feb-2026", "end_date": "22-Feb-2026", "competition_date": "06-Feb-2026 to 22-Feb-2026"}, # 1
    } # 1
    for row in cleaned_data[1:]: # g - 1
        eid = row[edition_id_idx].strip() # O(1)
        if eid in updates: # O(1)
            row[start_idx] = updates[eid]["start_date"] # O(1)
            row[end_idx] = updates[eid]["end_date"] # O(1)
            row[comp_idx] = updates[eid]["competition_date"] # O(1)

    return cleaned_data, log # 1
T(n) = (15 + 10 + 2 + 3) × n = 30n = O(n)
```
### strip_all_fields
```python
Let r represent the number of rows in data, and c represent the number of columns per row.
def strip_all_fields(data):
    if not data:                       # 1
        return data                     # 1
    
    for row in data:                    # r 
        for i in range(len(row)):       # c 
            if isinstance(row[i], str): # 1
                row[i] = row[i].strip() # 1
    
    return data                         # 1
```
T(r,c) = r × c × O(1) = O(r× c) = 
T(r) = O(r)

Since extra operations inside loops are small constant multiples, except for each convert_single_date call O(1), loops over athletes O(a), loops over games, strip all fields O(r) O(n): T(a,n,r) = O(a + n + r). 

### New Data Generation & Output Validation (Participant: Dipesh Neupane)
### 3.3. New Data Generation (Task 3)

The cleaned and merged datasets are then used to:
- calculate athlete age during each Olympics
- generate "new_medal_tally.csv"
- include 2024 and 2026 Olympics in olympics_games.csv



## Validation

- In `validation.py`, we added checks to help confirm that the final datasets are consistent:
  - **Orphan event rows**: we detect event results whose `athlete_id` does not appear in the merged bio file. Our final run shows 7 such rows, which likely correspond to missing or incomplete external data.
  - **Unparsable birthdates**: we attempt to parse all `born` values after cleaning; the final result shows 0 unparsable birthdates.
  - **Unparsable games dates**: we check that `start_date` and `end_date` in the games file match the expected format. A small number of historical rows (9) remain unparsable and are documented as limitations.
  - **Missing IDs**: we verify that all NOCs used in the event results exist in the country file and that all `edition_id` values in results exist in the games file. Our final validation reports no missing NOCs and no missing edition IDs.

***Assumptions and Decisions Made**
1.1 Medal Tally Generation

**Task 3** required producing a unified medal tally file (new_medal_tally.csv) after all Paris and historical results were merged.

***Key decisions:***
    Medals are counted based on normalized medal types: "Gold", "Silver", "Bronze".
    If the medal field is empty, the row does not contribute to the tally.
    NOC (country code) is the grouping key for tallying.
    Team medals are counted once per athlete, consistent with the structure of the existing dataset.

***1.2 Age Calculation***
    Age must be calculated for each athlete at the start of each Olympic Games.
    Assumptions:
    All dates cleaned in Task 2 follow the DD-Mon-YYYY format.
    Age is calculated as:
    age = floor((games_start_date - athlete_birthdate).days / 365.25)
    Missing birthdates result in an empty age field.
    Only the cleaned start_date column is used for age calculation.

***1.3 Output File Consistency***
    All new output files preserve:
    The same column order as the original CSVs.
    The same naming conventions required by the project pipeline.
    Only explicitly required new fields (such as age) were added.
    No additional schema modifications were introduced to avoid breaking the grader.

**2. Data Structures Used**
    2.1 Dictionaries (dict)
        Dictionaries were used for fast lookups:
        birth_lookup = { athlete_id: birthdate }
        game_start_lookup = { edition_id: start_date }
        medal_tally = { noc: {"Gold": 0, "Silver": 0, "Bronze": 0} }
    Reason: O(1) lookup time is required for efficient medal counting and age computation.

    2.2 Lists
        Lists were used to:
        store cleaned bio rows
        store event results with appended age values
        store final medal tally rows
        Reason: lists preserve row order and work directly with the provided CSV writer.
**3. General Data Processing Flow**
        ***3.1 Age Calculation***
        The age calculation pipeline performs the following steps:
        Load cleaned athlete bio and olympics games datasets.
        Build lookup dictionaries for birthdates and start dates.
        For each row in the merged event results:
        Retrieve birthdate and start_date.
        Compute age if both fields are valid
        Append the computed age to the final event results output.
        This depends entirely on the date normalization performed in Task 2.
    ***3.2 Medal Tally Calculation***
        Steps:
        Initialize a medal tally dictionary for all NOCs.
        Loop through all merged event results.
        Extract the medal value.
        If medal is one of {"Gold", "Silver", "Bronze"}, increment the respective counter.
        Skip rows with missing NOCs or missing medal values.
        Sort the final tally by:
       - Gold (descending)
       - Silver (descending)
       - Bronze (descending)
       -Country name (ascending)
    Write results to new_medal_tally.csv.

***3.3 Output Assembly***
    Task 3 produces the following final outputs:
    Event results with age column added.
    Cleaned athlete bio file (from earlier stages).
    Updated countries file.
    Updated games file.
    Final medal tally file.
    All output filenames match required conventions for the grading script.
**4. Time Complexity Analysis**
Let:
r = number of event results rows
a = number of athlete rows
g = number of Olympic games rows

4.1 Age Calculation Complexity
Each event result performs constant-time operations:
from datetime import datetime
from math import floor
```python
def calculate_age(event_results, birth_lookup, game_start_lookup):
    """
    Adds an 'age' column to event result rows using:
    age = floor((games_start_date - athlete_birthdate).days / 365.25)

    Time Complexity: O(r)
    where r = number of event result rows
    """

    updated_results = [] #1
    header = event_results[0] + ["age"] #2
    updated_results.append(header) #1

    # Pre-calculate indices for speed (O(1))
    idx_athlete_id = header.index("athlete_id") #1
    idx_edition_id = header.index("edition_id")#1

    for row in event_results[1:]:  # r-1
        athlete_id = row[idx_athlete_id] #1
        edition_id = row[idx_edition_id] #1

        birthdate = birth_lookup.get(athlete_id, "") #1
        start_date = game_start_lookup.get(edition_id, "") #1

        age_value = "" #1

        # Only compute if both dates exist
        if birthdate and start_date: #1
            try:
                d1 = datetime.strptime(birthdate, "%d-%b-%Y") #1
                d2 = datetime.strptime(start_date, "%d-%b-%Y") #1
                age_value = str(floor((d2 - d1).days / 365.25)) #1
            except Exception: #1
                age_value = ""

        updated_results.append(row + [age_value]) #3

    return updated_results #1
```

birth_lookup[id]            # O(1)
game_start_lookup[eid]      # O(1)
age computation             # O(1)
Total:r-1+1+2+1+12 : (r)
So each iteration is O(1), and the total loop cost is O(r).
Therefore, the overall time complexity is:
***T(r) = O(r).***

4.2 Medal Tally Calculation Complexity
Let:

r = number of rows in results_with_age (including header)

c = number of rows in countries (including header)

S = number of distinct (edition, edition_id, noc, country) combinations → size of stats (so S ≤ r)
Each result row increments a medal counter in constant time:
```python
def build_medal_tally(results_with_age, countries):
    header = ["edition", "edition_id", "Country", "NOC",
              "number_of_athletes", "gold_medal_count",
              "silver_medal_count", "bronze_medal_count", "total_medals"]

    # build noc → country name
    country_dict = {
        row[countries[0].index("noc")]: row[countries[0].index("country")] c
        for row in countries[1:] #c-1
    } 
#Loop runs for each country row → about (c − 1) iterations.
#countries[0].index("noc") and countries[0].index("country") each scan the header row.
    # indexes in results_with_age
    res_h = results_with_age[0] #1
    ed_idx = res_h.index("edition") #1
    id_idx = res_h.index("edition_id") #1
    noc_idx = res_h.index("country_noc")#1
    ath_idx = res_h.index("athlete_id")#1
    medal_idx = res_h.index("medal")#1
    result_id_idx = res_h.index("result_id")  # needed to dedupe team medals #1

    # stats[(edition, edition_id, noc, country)] = {...}
    stats = {}
    # to avoid counting the same team medal multiple times
    seen_medal_results = set()  # (edition_id, noc, result_id, medal_norm)

    def norm_medal(m):
        if not m: #n
            return ""
        m = m.strip().lower() #s
        # remove common suffixes/notes
        for suffix in [" medal", " (tie)", "(tie)", " (team)", "(team)"]:#s
            if m.endswith(suffix):#s
                m = m[: -len(suffix)]#s
        # unify plurals / spacing
        m = m.replace("\t", " ").replace("  ", " ")#s
        if m in {"gold", "silver", "bronze"}:#s
            return m #1
        return m #1

    for row in results_with_age[1:]:#r-1
        edition = row[ed_idx] #1
        edition_id = row[id_idx]#1
        noc = row[noc_idx]#1
        country = country_dict.get(noc, noc)#1  # fallback to NOC if unknown
        athlete = row[ath_idx]#1
        medal_raw = row[medal_idx]#1
        medal_norm = norm_medal(medal_raw)#1
        result_id = row[result_id_idx]#1

        key = (edition, edition_id, noc, country)#1

        if key not in stats:#1
            stats[key] = {
                "athletes": set(),
                "gold": 0,
                "silver": 0,
                "bronze": 0
            }

        # count unique athletes per edition+NOC
        stats[key]["athletes"].add(athlete)#r

        # count medals once per (edition_id, NOC, result_id, medal)
        if medal_norm in {"gold", "silver", "bronze"}:#r
            medal_key = (edition_id, noc, result_id, medal_norm)
            if medal_key not in seen_medal_results:
                stats[key][medal_norm] += 1
                seen_medal_results.add(medal_key)

    # build output rows
    rows = [header] #1

    # sort by edition_id (numeric if possible), then NOC for stable output
    def sort_key(item):#s
        (ed, ed_id, noc, country) = item[0]
        try:
            return (int(ed_id), noc) #s
        except ValueError:
            # extract trailing digits if any, else very high
            import re
            m = re.search(r"(\d+)", ed_id) #1
            num = int(m.group(1)) if m else 999999 #S log S
            return (num, noc)

    for (ed, ed_id, noc, country), s in sorted(stats.items(), key=sort_key): #S log S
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

```
Putting everything together:

Build country_dict: O(c)

Header index lookups: O(1)

Main loop over results: O(r)

Sorting stats and building final rows: O(S log S) with S ≤ r
T(r, c, S) = O(c) + O(r) + O(S log S)
           ≈ O(c + r + S log S)
           Since S ≤ r, we can bound it as:

T(r, c) = O(c + r log r)
T(r) = O(r log r)
**5. Validation Summary**

After completing Task 3, the validation script was used to confirm data quality:

    ***=== VALIDATION REPORT ===***

        Orphan event rows (missing athlete_id): 7

        Unparsable birthdates: 0

        Unparsable games dates: 0

        NOC codes missing from country list: []

        Edition IDs missing from games list: []

        [INFO] Rows - bio:163404 results:331740 countries:240 games:65

        EXECUTION_TIME: 9.308
