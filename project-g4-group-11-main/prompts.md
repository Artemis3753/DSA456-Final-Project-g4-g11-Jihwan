# Prompts log

This file logs the tool/prompts you used and the results.  A small note on whether it was successful, choices you made and what was used.

## Team-Member1-Anton Samofalov


|AI tool name|prompt | result | alterations |
|---|---|---|---|
| chatgpt  | how to remove leading and trailing characters from a string  | strip() function usage  | - |
| chatgpt  |  is there a function to find max value in python? | Explained Python’s built-in max() function  | Applied to find max athlete_id in ```merge_paris_bio()```  |
| chatgpt  |  How to use set() and dictionary in python? |  Provided explanation of O(1) lookup and uniqueness |  Used sets for deduplication in all merge functions |
|  chatgpt | How can I find maximum number in a list of dictionaries?  | Provided ```max(list, key=lambda x: x['field'])```  |  Adapted logic to CSV rows |
|  chatgpt | get function in dictionaries  | Explained ```dict.get(key, default)```  |  Used in medal lookup and optional dictionary access |
| chatgpt  | how to check if array includes value  |  Explained Python membership operator ```in``` (e.g., ```if value in list:```) |  Used in event merging to check if event name is already in events_list and in sets for duplicates |
|  github copilot |  How to build a dictionary key from multiple fields? |  Explained concatenating fields like ```name + "_" + noc + "_" + gender``` |  Used exactly in athlete_dict construction |
|  github copilot | How to normalize names in Python ignoring middle names or order?  | Suggested splitting, lowercasing, filtering alphabetic tokens, sorting, joining  | Used idea to build normalize_name() with sorted list of alphabetic parts  |
|  github copilot  | How to find max value in CSV column loaded as list of lists?  |  ```max(int(row[idx]) for row in data[1:])``` | Used in computing next_id  |
|   github copilot |  How to copy a list of lists without modifying original data? |  Explained slicing ```original[:]``` vs deep copy |  Used in ```merged = original_bio[:]``` |
|  github copilot  | How to detect duplicates when merging two CSV files? |  Suggested using dictionary for O(1) duplicate lookup |  Used athlete_dict for dedupe |
| github copilot  | How to do fast lookup between two CSVs for 100k+ rows?  |  Suggested using dictionaries and sets instead of nested loops |   |
| github copilot  |  How do I detect which rows in a CSV have missing required fields and log their names? |  Explained checking empty values inside a list comprehension, e.g.: ```[row[idx] for row in data if row[idx] == ""]``` |  Used this to create ```missing_codes = [r[p_name].strip() for r in paris_bio[1:] if r[p_code].strip() == ""]``` and log a warning with total missing Paris athlete codes |
| github copilot   |  How do I check if a row already exists in a CSV based on two columns? |  Suggested storing composite keys in a ```set()```, e.g., ```(athlete_id, event)``` |  Used to build ```existing_paris_events = set()``` and skip duplicates from edition 63 |
|  github copilot  | How can I normalize string values that contain quotes or extra whitespace?  |  Provided approach using .strip() and .strip('"') | Implemented normalize_event_name(event) to fix inconsistent Paris event formatting  |
|  github copilot  |  How do I parse a Python list stored inside a CSV cell safely? |  Provided ast.literal_eval() example |  Implemented parsing of events and disciplines fields with try/except |
|  github copilot  | How do I detect team sports based on Paris team file values?  |  Recommended loading team codes into a lookup set |  Applied using team_lookup and inferred team sports via team_events |
|  github copilot   | How do I combine event lists with medals for the same athlete and avoid duplicates?  | Suggestion: unify events using a single ```set()``` | Implemented: ```all_events = set(events_list) + medals_by_athlete keys```  |
|  github copilot   | How do I prevent adding duplicate athlete-event rows while merging?  | Told to track seen combinations using a set  | Used seen_pairs = set() during generation  |
|   github copilot  |  How can I ensure event names are identical across files when merging? | Suggested normalizing casing and quotes  |  Added ```normalize_event_name()``` and used it everywhere |
|   github copilot | How do I sort a list of CSV rows by a specific column in Python? |  Suggested using ```sorted(list, key=lambda row: row[index])``` to sort by column |  Implemented: ```merged_nocs = [merged_nocs[0]] + sorted(merged_nocs[1:], key=lambda x: x[name_idx])``` to keep header at top and sort the rest alphabetically |
| github copilot | How to remove accents / diacritics from a string in Python? | Suggested using unicodedata.normalize('NFD', s) and filtering out characters with category "Mn" | Implemented: return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn') Used unchanged except wrapped into helper _strip_diacritics() |
## Team-Member2-Anna Sokol


|AI tool name|prompt | result | alterations |
|---|---|---|---|
| chat gpt  | Give me all possible data formats in Python  | Provided all possible data formats in Python  |  Adapted all given data formats |
| chat gpt | How to work with date strings in Python, if there is any build-in library, if so how to use them | Suggested using datetime and described key things about datetime | Added datetime at the very top of my data_cleaning.py |
| chat gpt | I need to create a function, called 'convert_single_date', which string operations can be useful | Suggested using string operations, such as s.strip(), s.lower(), re.sub(r"\s+", " ", s), len(s), indexing characters (s[2], s[6], etc.), isdigit(), split(), in operator for substring checks, regular expressions: re.search(), string concatenation, replace() | Adapted the usage of the suggested string operation to 'convert_single_date' |
| chat gpt | What is regex? | Provided an explanation of redex | added re.sub(r"\s+", " ", s) |
| chat gpt | What can I use with datetime? | Suggested using datetime.strptime and datetime.strptime in order to covert string to a datetime object | Added datetime.strptime and datetime.strptime|
| chat gpt | Help me with re.search | Gave a string that can be be used with re.search - such as \b(1[89... | Added the proposed re.search strings |
| chat gpt | How to iterate over all rows except the header? | Suggested using for athlete in data[1:]: | Applied the suggestion
| github copilot | Should i use log.append, if yes how to use in my code? | Suggested using  if new_date == '' and original_stripped != '': log.append(f'Error parsing date: {original_stripped}') | Applied the suggestion |
| github copilot | Now I am iterating, including a header, how to iterate execluding the header | Suggested using:  for athlete in data[1:]: | Applied the suggestion |
| github copilot | How to embed expressions inside string literals? | Explained how to use:  date = f'{date} {year}' for my code | Applied the logic
| github copilot | Look for possible range separators in completion date | Suggested using : comp_clean = comp.replace('–', '-').replace('—', '-') | Applied the suggestion |
| github copilot | How to normalize separators | Suggested to use : comp_clean = comp.replace('–', '-').replace('—', '-') | Applied the suggestion |
| github copilot | If start_str only has a number (day) but no month | Advised using if start_str.isdigit() and not any(c.isalpha() for c in start_str): | Applied the suggestion |
| github copilot | If I can not cannot split the range, what should I do? | Suggested to try to clean the whole thing by row[comp_idx] = fix_date(comp, year) | Applied the suggestion |
| github copilot | If I have a missing start or end, how to handle it? | Advised using a separated completion date | Applied the suggestion |
| github copilot | How to do manual ovveride for manual overrides for known Olympic editions in my code? | Suggested using: updates = { "63": {...}, "72": {...}} | Applied the suggestion |
| github copilot | If I am good now or should I add anything else? | Suggested adding strip_all_fields(data) for removing spaces from every field in the dataset | Added a new function strip_all_fields(data) |
| github copilot | How to use isinstance? | Explained the usage of isinstance and how to apply to my code | Applied the suggestion |
 
 
 
      

## Team-Member3-Dipesh Neupane


| AI tool name   | prompt                                                                                                   | result                                                                                                                       | alterations                                                                                                                                           |
| -------------- | -------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| ChatGPT        | “Help me design the CSV input/output layer and ensure main() executes the entire pipeline step-by-step.” | Provided a full breakdown of CSV reading, safe parsing, encoding handling, and pipeline flow.                                | Used prompt guidance to build a reliable CSV loader and structured main() so all cleaning, merging, and output steps execute in the correct sequence. |
| ChatGPT        | “How do I structure README.md for a complex multi-stage data pipeline project?”                          | Provided a standard template with project overview, dataset descriptions, pipeline stages, run instructions, and team roles. | Adapted the structure for our Olympic dataset project and used it as a base for final documentation.                                                  |
| ChatGPT        | “How can I describe participant contributions clearly in documentation?”                                 | Suggested using a table format listing each participant's responsibilities and primary deliverables.                         | Added participant role descriptions into README.md and prepared layout for final presentation slides.                                                 |
| GitHub Copilot | “How to log important warnings during CSV processing (e.g., missing IDs, unparsable dates)?”             | Showed how to append strings to a shared log list and return logs from functions.                                            | Integrated logging inside main() and prepared documentation sections summarizing data issues.                                                         |
| GitHub Copilot | “How to summarize validation results for documentation?”                                                 | Recommended grouping error categories (e.g., orphan rows, missing NOCs, unparsable dates) and presenting totals.             | Added validation section summaries to ms2-analysis.md and prepared wording for final report.                                                          |
| ChatGPT        | “How do I create a clean explanation of data flow for a technical audience?”                             | Produced a data-flow diagram explanation: input → cleaning → merging → normalization → final outputs.                        | Used this model to describe the workflow in documentation and align with team’s code structure.                                                       |


## Team-Member4-Jihwan Oh

| AI tool name   | prompt                                                                 | result                                                                 | alterations                                                                 |
|----------------|------------------------------------------------------------------------|------------------------------------------------------------------------|------------------------------------------------------------------------------|
| github copilot | How can I keep the header row intact when concatenating results in main()? | Suggested slicing and appending with `[header] + rows` pattern          | Applied to maintain headers consistently across merged outputs              |
| github copilot | How can I pass all required datasets into main() cleanly?              | Suggested loading CSVs once and passing them as arguments               | Structured main() to read files at start and reuse them                      |
| github copilot | What’s the time complexity of merge_paris_event_results?               | Produced analysis with n, p, m, t, e variables                          | Added detailed O(n+p+m+t+e) analysis to ms2-analysis.md                      |
| github copilot | How can I detect if an event is a team sport during merging?           | Recommended building a lookup set from teams.csv and checking event names | Added team_lookup and team_events logic with Relay/Team keywords             |
| github copilot | How can I ensure medals are mapped to positions correctly?             | Suggested dictionary mapping Gold→1, Silver→2, Bronze→3                 | Implemented medal_to_position fallback logic                                 |
| github copilot | What’s the best way to log errors or skipped rows in main()?           | Recommended collecting warnings in a list and printing summary at end   | Added logging of missing codes and skipped events                            |
| github copilot | How do I ensure main() returns both merged data and logs?              | Explained returning a tuple (merged, log) from each merge function      | Adjusted main() to capture logs and combine them                             |
| github copilot | How do I measure runtime performance of main()?                        | Recommended timing start and end with `time.time()`                     | Added simple runtime logging for performance check                           |
| github copilot | How can I ensure event_to_sports mapping works when multiple sports are listed? | Suggested intersecting disciplines with possible sports to choose correct one | Implemented intersection logic to select correct sport when multiple options |

