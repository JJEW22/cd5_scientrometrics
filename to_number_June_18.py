# %%
import pandas as pd
import os
import numpy as np
import sys

CITATION_COLUMN_FROM = 'patent_id'


# %%
directory = './cd5_results/final_results/final_results'
output_directory = './cd5_results/final_results/just_counts/'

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
location_directory = '/scratch/j.wilkins/final_results'
directory = os.path.join(location_directory, 'final_results')
output_directory = os.path.join(location_directory, 'just_counts')
patent_data_file_path = './results/merged_application_granted.csv'

# %%
location_directory = './cd5_results/final_results'
if output_scratch:
    location_directory = '/scratch/j.wilkins/final_results'
directory = os.path.join(location_directory, 'final_results')
output_directory = os.path.join(location_directory, 'just_counts')

file_names_path = directory 
if output_scratch:
    file_names_path = '/scratch/j.wilkins/final_results/final_results'

# %%
def get_counts(string):
    if (string == 'set()') or (string == '[]'):
        return 0
    result = string[1:-1]
    split = result.split(', ')
    return len(split)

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
    print(file_name)
    for file in myfiles:
        if file_name.endswith(file):
            return True
        
    return False

# %%
combined_df = None
for filename in os.listdir(directory):
    if not one_of_mine(filename, my_files):
        continue
    print(filename)
    data = pd.read_csv(os.path.join(directory, filename), index_col=0)
    results = []
    for column in data:
        result = None
        if 'AVG' in column:
            result = data[column]
        else:
            result = data[column].apply(get_counts)
        results.append(np.array(result))
    results = np.array(results)
    results = results.transpose()

    count_names = []
    for column_name in data.columns:
        count_names.append(f'n_{column_name}')

    count_dataframe = pd.DataFrame(results, columns=count_names, index=data.index)
    print(len(count_dataframe))


    file = './cd5_results/final_results/final_results/combined_counts_June_12.csv'
    count_dataframe.to_csv(os.path.join(output_directory, f'just_counts_{filename}'))
    


