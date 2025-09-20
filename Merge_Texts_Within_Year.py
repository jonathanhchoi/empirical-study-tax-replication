# Takes multiple .txt files delineated by year-number.txt (e.g., 2008-1.txt) and combines them into a single
# file, year.txt (e.g., 2008.txt).

import os


# PARAMETERS
param_source_folder = "C:/Users/thech/Data/IRB Texts"
param_dest_folder = "C:/Users/thech/Data/IRB Texts - Merged"

# Generates file_array, which is an array of the names of every file
for fileList in os.walk(param_source_folder):
    file_array = fileList[2]

last_year = 0
current_year_string = ""
is_utf = False

# Steps through, opening each file in folder
for oneFile in file_array:

    print(oneFile)
    year = oneFile.split("-")[0].split(".")[0]
    my_file = open(param_source_folder + "/" + oneFile)

    try:
        plain_text = my_file.read()
    except:
        is_utf = True
        my_file = open(param_source_folder + "/" + oneFile, encoding="utf-8")
        plain_text = my_file.read()

    if year == last_year:
        current_year_string = current_year_string + plain_text
    elif last_year == 0:
        current_year_string = plain_text
    else:
        output_file_name = param_dest_folder + "/" + str(last_year) + ".txt"
        if is_utf:
            output_file = open(output_file_name, "w", encoding="utf-8")
        else:
            output_file = open(output_file_name, "w")
        output_file.write(current_year_string)
        current_year_string = plain_text

    last_year = year
    is_utf = False
