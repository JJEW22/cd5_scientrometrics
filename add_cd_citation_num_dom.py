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
NUMERATOR_PREFIX = 'numerator'
DENOMINATOR_PREFIX = 'denominator'
CD_PREFIX = 'CD'
CITATION_PREFIX = 'citations'


CD_5_POST_FIX = '[48.5,60.5)'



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
location_directory = './cd5_results/final_results'
if output_scratch:
    location_directory = '/scratch/j.wilkins/final_results'
directory = os.path.join(location_directory, 'all_values')
output_directory = os.path.join(location_directory, 'all++_values')

file_names_path = directory 
if output_scratch:
    file_names_path = '/scratch/j.wilkins/final_results/final_results'

# %%
allowed_labels = []
for number_range in BREAKPOINT_LABELS[1:-1]:
    column_name = f'{number_range}'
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
def calc_numerator(circles, squares):
    new_counts = circles - squares
    return new_counts

# %%
def calc_citations(circles, squares):
    new_counts = circles + squares
    return new_counts

# %%
def calc_denominator(circles, squares, triangles):
    new_counts = circles + squares + triangles
    return new_counts

# %%
def calc_cd(numerator: pd.Series, denominator: pd.Series):
    new_counts = numerator.div(denominator)
    return new_counts

# %%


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
for filename in os.listdir(directory):
    if not one_of_mine(filename, my_files):
        continue
    print(filename)

    curr_data = pd.read_csv(os.path.join(directory, filename), index_col=0, dtype={CITATION_COLUMN_FROM: str})

    # calculate the cumulative values
    result_dict = dict()
    for curr_column in allowed_labels:
        triangle_col = curr_data[f'{CUM_PREFIX}_{TRIANGLES}_{curr_column}']
        square_col = curr_data[f'{CUM_PREFIX}_{SQUARES}_{curr_column}']
        circle_col = curr_data[f'{CUM_PREFIX}_{CIRCLES}_{curr_column}']

        numerators = calc_numerator(circle_col, square_col)
        result_dict[f'{NUMERATOR_PREFIX}_{curr_column}'] = numerators

        denominators = calc_denominator(circle_col, square_col, triangle_col)
        result_dict[f'{DENOMINATOR_PREFIX}_{curr_column}'] = denominators

        cd = calc_cd(numerators, denominators)
        result_dict[f'{CD_PREFIX}_{curr_column}'] = cd

        citations = calc_citations(circle_col, square_col)
        result_dict[f'{CITATION_PREFIX}_{curr_column}'] = citations


    cumulative_counts = pd.DataFrame(result_dict)

    result_df = pd.concat([curr_data, cumulative_counts], axis=1)


    result_df.to_csv(os.path.join(output_directory, f'all++_{filename[4:]}'))



    


# %%
'4242757' # CD_5 2/3
'4242760' # CD_5 -0.238806
'4247953' # CD_5 0.38888889

# compute the cd for each of these value
# [Jan 1st 1981 - December 31st 1985]


