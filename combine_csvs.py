# %%
import pandas as pd
import os

# %%
# directory = './cd5_results/final_results/all++_values'
directory = '/scratch/j.wilkins/final_results/pivots'

# %%
# combined_df = None
# for filename in os.listdir(directory):
#     print(filename)
#     df = pd.read_csv(os.path.join(directory, filename), index_col=0)
#     if combined_df is None:
#         combined_df = df
#     else:
#         combined_df = pd.concat([combined_df, df])


# %%
# combined_df.to_csv(os.path.join(directory, 'combined_data_june_12.csv'))

# %%
# print(len(combined_df))

# %% [markdown]
# # V2 combine into 1

# %%
is_first = True
output_filename = os.path.join('..', "combined_data_june_19.csv")
till_0 = 2
for filename in os.listdir(directory):
    print(filename)
    # df = pd.read_csv(os.path.join(directory, filename), index_col=0)
    curr_f = open(os.path.join(directory, filename), "r")
    if is_first:
        is_first = False
        f = open(os.path.join(directory, output_filename), "w")
        f.write(curr_f.read())
    else:
        next(curr_f)
        f = open(os.path.join(directory, output_filename), "a")
        f.write(curr_f.read())

    f.close()
    curr_f.close()

    # till_0 -= 1
    # if till_0 <= 0:
    #     raise ValueError('stupid test')


