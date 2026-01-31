# %%
import pandas as pd
import numpy as np
import math
import sys
# import cdindex
# import datetime
from dateutil.relativedelta import relativedelta
import datetime as dt
from bisect import bisect
import os
import sys
import threading
import pickle
from multiprocessing import Process, Manager
from functools import reduce
from random import sample
import re
import time

CITATION_COLUMN_FROM = 'patent_id'
CITATION_COLUMN_TO = 'citation_patent_id'
CITATION_COLUMN_DATE = 'citation_date' # the date of the to
DISSAGREE_COLUMN = 'disagree'
SAVED_COLUMN = 'saved_result'
ACCURATE_DATE_COLUMN = 'accurateDate'
COLUMN_FILING_DATE = 'filing_date'
FOUND_IN_FILING = 'found_in_filing'
THEIR_GRANT_YEAR = 'grant_year'
DATE_OF_CITATION_COLUMN = 'date_of_citation'

COLUMN_WITHDRAWN = 'withdrawn'
COLUMN_PATENT_TYPE = 'patent_type'
COLUMN_ABSTRACT = 'patent_abstract'
COLUMN_TITLE = 'patent_title'
COLUMN_GRANT_DATE = 'patent_date'
COLUMN_YEAR_MONTH_GRANT_DATE = f'year_month_{COLUMN_GRANT_DATE}'
COLUMN_FILING_YEAR = 'filing_year'
COLUMN_GRANT_YEAR = 'grant_year'
COLUMN_CITATION_DATE = 'citation_date'
COLUMN_NUM_CLAIMS = 'num_claims'
COLUMN_APPLICATION_TYPE = 'patent_application_type'
COLUMN_YEAR_MONTH_FILING_DATE = f'year_month_{COLUMN_FILING_DATE}'
COLUMN_FROM_PATENT_GRANT_DATE = f'{CITATION_COLUMN_FROM}_{COLUMN_GRANT_DATE}'
COLUMN_FROM_PATENT_FILING_DATE = f'{CITATION_COLUMN_FROM}_{COLUMN_FILING_DATE}'
COLUMN_TO_PATENT_GRANT_DATE = f'{CITATION_COLUMN_TO}_{COLUMN_GRANT_DATE}'
COLUMN_TO_PATENT_FILING_DATE = f'{CITATION_COLUMN_TO}_{COLUMN_FILING_DATE}'
COLUMN_TO_DATE_OFFICIAL_GRANTED = f'{CITATION_COLUMN_TO}_OFFICIAL_{COLUMN_GRANT_DATE}'


GRANTED_COLUMNS_USED = [CITATION_COLUMN_FROM, COLUMN_PATENT_TYPE, COLUMN_GRANT_DATE, COLUMN_TITLE, COLUMN_NUM_CLAIMS, COLUMN_ABSTRACT, COLUMN_WITHDRAWN]

BREAKPOINTS = [0]
for years in range(1,46):
    BREAKPOINTS.append((years * 12) + 0.5)
BREAKPOINTS.append(10 ** 6)
print('breakpoints', BREAKPOINTS)
BREAKPOINT_LABELS = []
BREAKPOINT_LABELS = ['less than']
for point in range(1, len(BREAKPOINTS[0:-1])):
    BREAKPOINT_LABELS.append(f'[{BREAKPOINTS[point - 1]},{BREAKPOINTS[point]})')
BREAKPOINT_LABELS.append('greater than')
print(BREAKPOINT_LABELS)

FIELDS = [CITATION_COLUMN_FROM, CITATION_COLUMN_TO, CITATION_COLUMN_DATE]
APPLICATION_COLUMNS_USED = [CITATION_COLUMN_FROM, COLUMN_FILING_DATE, COLUMN_APPLICATION_TYPE]

COLUMN_TO_FILING_DATE = 'to_filing_date'
COLUMN_TO_GRANT_DATE = 'to_grant_date'
COLUMN_FROM_FILING_DATE = 'from_filing_date'
COLUMN_FROM_GRANT_DATE = 'from_grant_date'

THEIR_FIELDS=['patent_id', 'grant_year']

# %%
low_range = 0
high_range = 1000
num_args = len(sys.argv)
output_scratch = False
if num_args > 2:
    id_num = sys.argv[1]
    low_range = int((int(id_num) - 1) / int(sys.argv[2]) * int(sys.argv[3]))
    high_range = int(int(id_num)  / int(sys.argv[2]) * int(sys.argv[3]))
    output_scratch = True
print('low-high', low_range, high_range)
os.system(f'echo range_{low_range}_{high_range}')

# %%
patent_merge_path = './results/merged_application_granted.csv'
citation_path = './results/twice_filtered_citation_data_with_dates2.csv'

# %%
# patent_data = pd.read_csv(patent_merge_path, nrows=10, index_col=0, dtype={CITATION_COLUMN_FROM:str})
patent_data = pd.read_csv(patent_merge_path, index_col=0, dtype={CITATION_COLUMN_FROM:str})
print(patent_data)
all_patents = set(patent_data.index)
high_range = min(high_range, len(all_patents))
print(f'update_high_{high_range}')
os.system(f'echo update_high_{high_range}')
os.system(f'echo total_num_patents_{len(all_patents)}')

# %%
# citation_data = pd.read_csv(citation_path, nrows=100000, dtype={CITATION_COLUMN_FROM:str, CITATION_COLUMN_TO:str})
citation_data = pd.read_csv(citation_path, usecols=[CITATION_COLUMN_FROM, CITATION_COLUMN_TO, COLUMN_TO_DATE_OFFICIAL_GRANTED], dtype={CITATION_COLUMN_FROM:str, CITATION_COLUMN_TO:str})
print(citation_data)
os.system(f'echo total_num_citations_{len(citation_data)}')

# %%
# citation_data[COLUMN_FROM_PATENT_FILING_DATE]= pd.to_datetime(citation_data[COLUMN_FROM_PATENT_FILING_DATE], yearfirst=True)
# citation_data[COLUMN_FROM_PATENT_GRANT_DATE]= pd.to_datetime(citation_data[COLUMN_FROM_PATENT_GRANT_DATE], yearfirst=True)

# %%
patent_data[COLUMN_GRANT_DATE]= pd.to_datetime(patent_data[COLUMN_GRANT_DATE], yearfirst=True)
patent_data[COLUMN_FILING_DATE]= pd.to_datetime(patent_data[COLUMN_FILING_DATE], yearfirst=True)
citation_data[COLUMN_TO_DATE_OFFICIAL_GRANTED] = pd.to_datetime(citation_data[COLUMN_TO_DATE_OFFICIAL_GRANTED], yearfirst=True)

# %%
print(patent_data[COLUMN_GRANT_DATE])

# %%
from_to_citation_data = citation_data.groupby(by=[CITATION_COLUMN_FROM])
all_that_cited = set(from_to_citation_data.groups)

# %%
to_from_citation_data = citation_data.groupby(by=[CITATION_COLUMN_TO])
all_that_were_cited = set(to_from_citation_data.groups)

# %%
print('finished loading data')
os.system('echo finished_loading_data')

# %%
def compute_diff_in_months(dates_1: pd.Series, dates_2: pd.Series):
        # dates_1 = pd.to_datetime(pd.Series(["2015-03-24"]), yearfirst=True)
        # dates_2 = pd.to_datetime(pd.Series(["2018-06-19"]), yearfirst=True)
        difference = dates_1 - dates_2
        difference_months = difference / (np.timedelta64(1, 'D') * (365 / 12))
        difference_months_rounded = difference_months.round()
        difference_months_ints = difference_months_rounded.astype(int)


        # print(difference)
        # print(difference_months)
        # print(difference_months_ints)
        # raise ValueError('stupid test')
        return difference_months_ints

        # print((pd.Series([date_1]) - pd.Series([date_2])))
        # print((np.timedelta64(1, 'D') * 30))
        # print((pd.Series([date_1]) - pd.Series([date_2]))/)

        # raise ValueError('stupid test')
        # year_1 = date_1.year
        # month_1 = date_1.month
        # year_2 = date_2.year
        # month_2 = date_2.month
        # return (12 * (year_1 - year_2)) + month_1 - month_2

# %%
def add_to_timer(timer_dict, keys, value):
    cur_dict = timer_dict
    for key in keys[:-1]:
        cur_dict = cur_dict.setdefault(key, [[], dict()])[1]
    
    cur_dict.setdefault(keys[-1], [[], dict()])[0].append(value)

# %%
def add_to_buckets(value, buckets):
    pass

# %%
def break_into_years(patent_id, shapes : set, keep_before=True, keep_after=True):

    patent_date = patent_data.loc[patent_id][COLUMN_GRANT_DATE]
    buckets = dict()
    for breakpoint in BREAKPOINTS:
        buckets[breakpoint] = []

    ordered_shapes = list(shapes)
    
    elements_to_remove = []

    # shape_dates = patent_data[COLUMN_GRANT_DATE].loc[list(ordered_shapes)]
    # date_differences = shape_dates.apply(compute_diff_in_months, args=(patent_date,))

    shape_dates = patent_data[COLUMN_GRANT_DATE].loc[list(ordered_shapes)]
    date_differences = compute_diff_in_months(shape_dates, pd.to_datetime(pd.Series([patent_date] * len(shape_dates),index=shape_dates.index)))


    if not keep_before:
        date_differences = date_differences.where(lambda x: x > BREAKPOINTS[0]).dropna()
    
    if not keep_before:
        date_differences = date_differences.where(lambda x: x <= BREAKPOINTS[-2]).dropna()

    
    for shape_id, difference in date_differences.items():
        buckets.setdefault(BREAKPOINTS[bisect(BREAKPOINTS, difference)], []).append(shape_id)


    assert(len(BREAKPOINT_LABELS) == len(buckets))

    # remove all shapes that where filtered out for the keep_before
    elements_to_remove = shapes.difference(set(date_differences.index))
    shapes.difference_update(elements_to_remove)

    res = dict(map(lambda i,j : (i,j) , BREAKPOINT_LABELS, buckets.values()))

    if not keep_before:
        del res['less than']
    if not keep_after:
        del res['greater than']

    return res

# %%
def fetch_references(patent_id, group_values: pd.DataFrame):
    patent_date = patent_data.loc[patent_id][COLUMN_GRANT_DATE]
    buckets = dict()
    for breakpoint in BREAKPOINTS:
        buckets[breakpoint] = []

    if len(group_values) <= 0:
        return dict(map(lambda i,j : (i,j) , BREAKPOINT_LABELS, buckets.values()))

    shape_dates = group_values[COLUMN_TO_DATE_OFFICIAL_GRANTED]
    shape_dates.index = group_values[CITATION_COLUMN_TO]
    date_differences = compute_diff_in_months(pd.to_datetime(pd.Series([patent_date] * len(shape_dates),index=group_values[CITATION_COLUMN_TO])), shape_dates)

    
    for shape_id, difference in date_differences.items():
        buckets.setdefault(BREAKPOINTS[bisect(BREAKPOINTS, difference)], []).append(shape_id)

    assert(len(BREAKPOINT_LABELS) == len(buckets))

    res = dict(map(lambda i,j : (i,j) , BREAKPOINT_LABELS, buckets.values()))
    res['AVG'] = sum(date_differences) / len(date_differences)
    return res

# %%
print(BREAKPOINTS[0], BREAKPOINTS[-2])

# %%
def count_shapes(row : pd.Series):
    global counter
    global super_count
    patent_id = row.name
    counter += 1
    if counter >= 1000:
        super_count += 1
        counter = 0
        print(super_count)
        os.system(f'echo {super_count}')
    
    # first get all of the focal patents citations
    set_citations = set()
    if patent_id in all_that_were_cited:
        citations = to_from_citation_data.get_group((patent_id,))
        set_citations = set(citations[CITATION_COLUMN_FROM])

    # next get the focal patents references
    set_references = set()
    references = pd.DataFrame([])
    if patent_id in all_that_cited:
        references = from_to_citation_data.get_group((patent_id,))
        set_references = set(references[CITATION_COLUMN_TO])

    # get all citations to the referenced
    citation_references_list = []
    for reference_id in set_references:
        group = to_from_citation_data.get_group((reference_id,))
        citation_references_list.append(set(group[CITATION_COLUMN_FROM]))
    
    set_cited_references = set().union(*citation_references_list)

    if len(set_cited_references) > 0:
        set_cited_references.remove(patent_id)

    # finally perform set operations to get the shapes
    squares = set_cited_references.intersection(set_citations)
    circles = set_citations.difference(squares)
    triangles = set_cited_references.difference(squares)

    year_sorted_squares = break_into_years(patent_id, squares, keep_before=True, keep_after=True)
    year_sorted_circles = break_into_years(patent_id, circles, keep_before=True, keep_after=True)
    year_sorted_triangles = break_into_years(patent_id, triangles, keep_before=False, keep_after=False)
    year_sorted_references = fetch_references(patent_id, references)

    result_dict = {
        'squares': squares,
        'circles': circles,
        'triangles': triangles,
        'references': set_references,
        }
    for key, value, in year_sorted_squares.items():
        result_dict[f'squares_{key}'] = value

    for key, value, in year_sorted_circles.items():
        result_dict[f'circles_{key}'] = value

    for key, value, in year_sorted_triangles.items():
        result_dict[f'triangles_{key}'] = value

    for key, value, in year_sorted_references.items():
        result_dict[f'references_{key}'] = value

    return result_dict


# %%
def complete_chunk(this_low_range, this_high_range, patent_data, results):
    this_high_range = min(this_high_range, len(patent_data))
    fraction_df = patent_data.iloc[this_low_range:this_high_range]
    result_dictionaries = fraction_df.apply(count_shapes, axis=1)
    result = pd.DataFrame(list(result_dictionaries.values), index=patent_data.index[this_low_range:this_high_range])
    results.append(result)

# %%

# for patent_id in patent_data.index[low_range:high_range]:
#     result_dictionaries.append(count_shapes(patent_id))
counter = 0
super_count = 0
num_chunks = 10
iter_low_range = low_range
total_len = len(patent_data)
per_chunk = math.ceil((high_range - low_range) / num_chunks)
threads = []
results = []

for i in range(num_chunks):
    next_range = iter_low_range + per_chunk
    complete_chunk(iter_low_range, next_range, patent_data, results)
    iter_low_range = next_range


print(len(results))

# for i in range(num_chunks):
#     next_range = low_range + per_chunk
#     curr_thread = threading.Thread(target=complete_chunk, args=(low_range, next_range, patent_data, results))
#     low_range = next_range
#     threads.append(curr_thread)


# for thread in threads:
#     thread.start()

# for thread in threads:
#     thread.join()

# print(len(results))



# %%
def print_time_dict(time_dict, current_indent=0):
    total_time = 0
    for information in time_dict.values():
        times = information[0]
        total_time += sum(times)

    for key, information in time_dict.items():
        times = information[0]
        sub_times = information[1]
        try:
            print(current_indent *'\t', key, sum(times), sum(times) / len(times), 100 * sum(times) / total_time)
        except:
            print(current_indent *'\t', key, len(times), len(sub_times), total_time)
        if len(sub_times) > 0:
            print_time_dict(sub_times, current_indent + 1)

# %%
vertical_concat = pd.concat(results, axis=0)
print(vertical_concat)

# %%
print(vertical_concat)

# %%
scratch_prefix = '/scratch/j.wilkins/final_results'

output_path = f'./final_results/basicsCountingTest4_{low_range}_{high_range}.csv'

if output_scratch:
    output_path = os.path.join(scratch_prefix, output_path)

# %%
vertical_concat.to_csv(output_path)


