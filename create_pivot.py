# %%
import pandas as pd
import numpy as np
from bisect import bisect
import os
import sys

CITATION_COLUMN_FROM = 'patent_id'
CITATION_COLUMN_TO = 'citation_patent_id'
COLUMN_GRANT_DATE = 'patent_date'
COLUMN_TO_DATE_OFFICIAL_GRANTED = f'{CITATION_COLUMN_TO}_OFFICIAL_{COLUMN_GRANT_DATE}'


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

# %%
patent_path = './results/merged_application_granted.csv'
citation_path = './results/twice_filtered_citation_data_with_dates2.csv'

# %%
low_range = 0
high_range = 1000
num_args = len(sys.argv)
output_scratch = False
if num_args > 2:
    id_num = int(sys.argv[1])
    number_chunks = int(sys.argv[2])
    total_count = int(sys.argv[3])
    low_range = int((id_num - 1) / number_chunks * total_count)
    high_range = int(id_num  / number_chunks * total_count)
    output_scratch = True
print('low-high', low_range, high_range)
os.system(f'echo range_{low_range}_{high_range}')

# %%
location_directory = './cd5_results/final_results'
if output_scratch:
    location_directory = '/scratch/j.wilkins/final_results'
directory = os.path.join(location_directory, 'all++_values')
output_directory = os.path.join(location_directory, 'pivots')

file_names_path = directory 
if output_scratch:
    file_names_path = '/scratch/j.wilkins/final_results/final_results'

# %% [markdown]
# ## values that are desired
# - number of references
# - average age of references
# - age of reference by age (up to 45 years)
# - pivot that values

# %%
def cut_columns(columns, breakpoint_label):
    new_columns = []
    for column in columns:
        new_columns.append(f'pivot_{column.removesuffix(f'_{breakpoint_label}')}')

    return new_columns

# %%
def label_to_month(label):
    if '[' in label:
        label = label[1:-1]
    months = label.split(',')
    return months[-1]

# %%
files = []
for filename in os.listdir(file_names_path):
    files.append(filename)
files = sorted(files)

# %%
high_range = min(high_range, len(files))
my_files = files[low_range:high_range]
print(files)

# %%
def one_of_mine(file_name, myfiles):
    for file in myfiles:
        if file_name.endswith(file):
            print(file_name)
            return True
        
    return False

# %%
base_columns = []
print(directory)
for filename in os.listdir(directory):
    if not one_of_mine(filename, my_files):
        continue
    curr_data = pd.read_csv(os.path.join(directory, filename), index_col=0, dtype={CITATION_COLUMN_FROM: str})
    # calculate the cumulative values

    if len(base_columns) == 0:
        for curr_column in curr_data:
            is_in = False
            for breakpoint_label in BREAKPOINT_LABELS:
                if breakpoint_label in curr_column:
                    is_in = True
                    break
            if not is_in:
                base_columns.append(curr_column)

    base_values = curr_data[base_columns]
    results = []
    for breakpoint_label in BREAKPOINT_LABELS:
        filtered = curr_data.filter(regex=(f".*{breakpoint_label}.*".replace('[', r'\[').replace(')', r'\)')))
        break_point_label_df = pd.DataFrame([label_to_month(breakpoint_label)] * len(filtered), columns=['pivot_months'], index=filtered.index)
        # print(break_point_label_df)
        filtered.columns = cut_columns(filtered.columns, breakpoint_label)
        result = pd.concat([filtered, base_values, break_point_label_df], axis=1)
        results.append(result)
        # print('the result\n', result)

    result_df = pd.concat(results, axis=0)
    result_df.to_csv(os.path.join(output_directory, f'pivot_{filename[6:]}'))



    



