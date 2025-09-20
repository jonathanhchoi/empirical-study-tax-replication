# The purpose of this program is to calculate TF-IDF scores with respect to all of the files in a particular folder.
# DEPRECATED: USED Calculate_IRB_TF instead.
import os
from Text_Scoring import leg_hist_tf
from Text_Scoring import leg_hist_count
from Text_Scoring import normative_count
from Text_Scoring import textualist_count
from Text_Scoring import normative_pro_taxpayer_count
from Text_Scoring import interpretive_count
from Text_Scoring import document_word_count
from Text_Scoring import pre_process_reg

# PARAMETERS
param_source_folder = "C:/Users/thech/Code/Fed Reg Rulemaking Text Files/"
param_output_file = "C:/Users/thech/Data/Results/results.csv"

# Calculates tfs and writes to file
def write_tf_to_file(source_folder, output_file, tf_function):
    # Generates file_array, which is an array of the names in the folder
    for fileList in os.walk(source_folder):
        file_array = fileList[2]

    # Opens a file to write output.
    output_file = open(output_file, "w")

    for one_file in file_array[:-1]:
        with open(source_folder + "/" + one_file) as my_file:
            file_text = my_file.read()
            processed_text = pre_process_reg(file_text)
            output_file.write(str(tf_function(processed_text)) + ", ")

    # Deal with last iteration separately, so that we don't have a loose ", "
    with open(source_folder + "/" + one_file) as my_file:
        file_text = my_file.read()
        processed_text = pre_process_reg(file_text)
        output_file.write(str(tf_function(processed_text)))


# Calculates idf from a list of ints.
def calculate_idf(tf_list):

    tf_non_zero = 0

    for x in tf_list:
        if x > 0:
            tf_non_zero = tf_non_zero + 1

    return (len(tf_list) / tf_non_zero)


#Calculates tf-idf from file containing tfs
def calculate_tf_idf_from_file(tf_file_str):

    tf_file = open(tf_file_str, encoding='utf-8')
    tf_string = tf_file.read()
    tf_string_list = tf_string.split(", ")
    tf_float_list = [float(x) for x in tf_string_list]

    return (sum(tf_float_list) * calculate_idf(tf_float_list))

#Calculates average term frequency from a file containing tfs
def calculate_average_tf_from_file(tf_file_str):

    tf_file = open(tf_file_str, encoding='utf-8')
    tf_string = tf_file.read()
    tf_string_list = tf_string.split(", ")
    tf_float_list = [float(x) for x in tf_string_list]

    return (sum(tf_float_list) / len(tf_float_list))

# Calculates the percentage of documents in the folder that items counted in count_method.
def calculate_percentage(source_folder, count_method):
    # Generates file_array, which is an array of the names in the folder
    for fileList in os.walk(source_folder):
        file_array = fileList[2]

    occurrence_count = 0

    for one_file in file_array:
        with open(source_folder + "/" + one_file) as my_file:
            file_text = my_file.read()
            processed_text = pre_process_reg(file_text)
            if count_method(processed_text) > 0:
                occurrence_count = occurrence_count + 1

    return (float(occurrence_count) / float(len(file_array)))

# Calculates the UNWEIGHTED term frequency among docs in folder.
def calculate_unweighted_tf(source_folder, count_method):
    # Generates file_array, which is an array of the names in the folder
    for fileList in os.walk(source_folder):
        file_array = fileList[2]

    tf_list = []

    for one_file in file_array:
        with open(source_folder + "/" + one_file) as my_file:
            file_text = my_file.read()
            processed_text = pre_process_reg(file_text)
            this_file_count = count_method(processed_text)
            tf_list.append(float(this_file_count / document_word_count(processed_text)))

            if this_file_count > 5:
                print(source_folder + "/" + one_file + ": " + str(this_file_count) + " - " + str(count_method))

    return (sum(tf_list) / len(tf_list))

# Calculates the WEIGHTED term frequency among docs in folder.
def calculate_weighted_tf(source_folder, count_method):
    # Generates file_array, which is an array of the names in the folder
    for fileList in os.walk(source_folder):
        file_array = fileList[2]

    occurrence_count = 0
    total_word_count = 0

    for one_file in file_array:
        with open(source_folder + "/" + one_file) as my_file:
            file_text = my_file.read()
            processed_text = pre_process_reg(file_text)
            total_word_count = total_word_count + document_word_count(processed_text)
            this_file_count = count_method(processed_text)
            occurrence_count = occurrence_count + this_file_count

            if this_file_count > 5:
                print(source_folder + "/" + one_file + ": " + str(this_file_count) + " - " + str(count_method))

    return (float(occurrence_count) / float(total_word_count))

# Calculates the WEIGHTED percentage of documents in the folder that cite items counted in count_method.
def calculate_weighted_percentage(source_folder, count_method):
    # Generates file_array, which is an array of the names in the folder
    for fileList in os.walk(source_folder):
        file_array = fileList[2]

    weighted_occurrence_count = 0
    total_word_count = 0

    for one_file in file_array:
        with open(source_folder + "/" + one_file) as my_file:
            file_text = my_file.read()
            processed_text = pre_process_reg(file_text)
            doc_word_count = document_word_count(processed_text)
            total_word_count = total_word_count + doc_word_count
            if count_method(processed_text) > 0:
                weighted_occurrence_count = weighted_occurrence_count + doc_word_count

    return (float(weighted_occurrence_count) / float(total_word_count))

def calculate_word_count(source_folder, match_method):
    # Generates file_array, which is an array of the names in the folder
    for fileList in os.walk(source_folder):
        file_array = fileList[2]

    word_count = 0
    num_opinions = 0

    for one_file in file_array:
        with open(source_folder + "/" + one_file) as my_file:
            file_text = my_file.read()
            processed_text = pre_process_reg(file_text)
            word_count = word_count + len(processed_text)
            num_opinions = num_opinions + 1

    return (word_count / num_opinions)

# This is the last step. calculate_method determines which type of metric is used (e.g., TF vs.
# does term appear at all), and match_method determines which set of words counts as a match
def calculate_statistics (calculate_method, match_method_1, match_method_2=None):
    output_file = open(param_output_file, "w")
    for year in range(1994, 2020):
        source_folder = param_source_folder + str(year)
        # output_file_str = param_source_folder + str(x) + "/tf.txt"
        # write_tf_to_file(source_folder, output_file_str, leg_hist_score)
        # print(str(calculate_average_tf_from_file(output_file_str)))
        if match_method_2:
            output_file.write(str(year) + ", " + str(calculate_method(source_folder, match_method_1)) + ", " + str(calculate_method(source_folder, match_method_2)) + "\n")
            # print(str(year) + ", " + str(calculate_method(source_folder, match_method_1))+ ", " + str(calculate_method(source_folder, match_method_2)))
        else:
            output_file.write(str(year) + ", " + str(calculate_method(source_folder, match_method_1)) + "\n")
            # print(str(year) + ", " + str(calculate_method(source_folder, match_method_1)))

calculate_statistics(calculate_weighted_tf, interpretive_count, normative_count)