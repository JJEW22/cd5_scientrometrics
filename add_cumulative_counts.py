# %%
import pandas as pd
import os
import numpy as np
import sys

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

COUNT_PREFIX = 'n'
CUM_PREFIX = 'cumulative'
CD_5_POST_FIX = '[48.5,60.5)'

COLUMN_FILING_DATE = 'filing_date'
COLUMN_GRANT_DATE = 'patent_date'
CITATION_COLUMN_FROM = 'patent_id'
COLUMN_NUM_CLAIMS = 'num_claims'
COLUMN_APPLICATION_TYPE = 'patent_application_type'

PATENT_COLUMNS = [CITATION_COLUMN_FROM, COLUMN_GRANT_DATE, COLUMN_FILING_DATE, COLUMN_NUM_CLAIMS, COLUMN_APPLICATION_TYPE]


CIRCLES = 'circles'
SQUARES = 'squares'
TRIANGLES = 'triangles'
KEYS = [SQUARES, CIRCLES, TRIANGLES]

CITATION_COLUMN_FROM = 'patent_id'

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
patent_data_file_path = './results/merged_application_granted.csv'

# %%
location_directory = './cd5_results/final_results'
if output_scratch:
    location_directory = '/scratch/j.wilkins/final_results'
directory = os.path.join(location_directory, 'just_counts')
output_directory = os.path.join(location_directory, 'all_values')

file_names_path = directory 
if output_scratch:
    file_names_path = '/scratch/j.wilkins/final_results/final_results'

# %%
patent_data = pd.read_csv(patent_data_file_path, usecols=PATENT_COLUMNS, index_col=0, dtype={CITATION_COLUMN_FROM:str})
print(patent_data)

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
allowed_labels = []
for key in KEYS:
    for number_range in BREAKPOINT_LABELS[1:-1]:
        column_name = f'{COUNT_PREFIX}_{key}_{number_range}'
        allowed_labels.append(column_name)
print(allowed_labels)

# %%
def increment_counts(column_data, column_name, current_counts):
    type = None
    if SQUARES in column_name:
        type = SQUARES
    elif CIRCLES in column_name:
        type = CIRCLES
    elif TRIANGLES in column_name:
        type = TRIANGLES
    else:
        raise ValueError(f'got ill formatted column {column_name}')
    new_counts = current_counts[type] + column_data
    # if type == TRIANGLES and sum(column_data) != 0:
    #     print(column_name)
    #     raise ValueError('got here test')
    current_counts[type] = new_counts

    return new_counts.copy()

# %%
def one_of_mine(file_name, myfiles):
    for file in myfiles:
        if file_name.endswith(file):
            print(file_name)
            return True
        
    return False

# %%
for filename in os.listdir(directory):
    if not one_of_mine(filename, my_files):
        continue

    curr_data = pd.read_csv(os.path.join(directory, filename), index_col=0, dtype={CITATION_COLUMN_FROM: str})

    # calculate the cumulative values
    current_counts = {
        CIRCLES: pd.Series([0] * len(curr_data), index=curr_data.index),
        SQUARES: pd.Series([0] * len(curr_data), index=curr_data.index), 
        TRIANGLES: pd.Series([0] * len(curr_data), index=curr_data.index)
    }
    result_dict = dict()
    for curr_column in allowed_labels:
        result = increment_counts(curr_data[curr_column], curr_column, current_counts,)
        result_dict[f'cumulative_{curr_column[2:]}'] = result

    cumulative_counts = pd.DataFrame(result_dict)


    # get the other data from patent data

    rest_of_data = patent_data.loc[curr_data.index]

    # set_values = set(curr_data.index)
    # print_indices = []
    # if '4242757' in set_values: # CD_5 2/3 # I got 2 0 0 -> 1
    #     print_indices.append('4242757')
    # if '4242760' in set_values: # CD_5 -0.238806 # I got 1 17 48 -> -0.2424
    #      print_indices.append('4242760')
    # if '4247953' in set_values: # CD_5 0.38888889 # I got 8 1 8 -> 0.41176
    #     print_indices.append('4247953')

    # for print_index in print_indices:
    #     print(print_index, cumulative_counts.loc[print_index][f'{CUM_PREFIX}_{CIRCLES}_{CD_5_POST_FIX}'], cumulative_counts.loc[print_index][f'{CUM_PREFIX}_{SQUARES}_{CD_5_POST_FIX}'], cumulative_counts.loc[print_index][f'{CUM_PREFIX}_{TRIANGLES}_{CD_5_POST_FIX}'])

    result_df = pd.concat([curr_data, cumulative_counts, rest_of_data], axis=1)

    result_df.to_csv(os.path.join(output_directory, f'all_{filename[12:]}'))



    


# %%
'4242757' # CD_5 2/3
'4242760' # CD_5 -0.238806
'4247953' # CD_5 0.38888889

# compute the cd for each of these value
# [Jan 1st 1981 - December 31st 1985]


