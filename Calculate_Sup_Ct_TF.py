# The purpose of this program is to calculate TF scores with respect to all Supreme Court opinions in a particular folder.
import os
from Text_Scoring import leg_hist_count
from Text_Scoring import textualist_count
from Text_Scoring import document_word_count
from Opinion import load_opinion_from_court_listener_file

# PARAMETERS
param_source_folder = "C:/Users/thech/Downloads/scotus.tar/scotus"
param_output_file = "C:/Users/thech/Data/Results/results.csv"

def save_word_count_per_year(source_folder):
    term_word_count_dict = {}

    # Generates file_array, which is an array of the names of every file
    for fileList in os.walk(source_folder):
        file_array = fileList[2]

    # Steps through, opening each file in folder
    for oneFile in file_array:

        file_plus_folder = source_folder + "/" + oneFile
        one_opinion = load_opinion_from_court_listener_file(file_plus_folder)

        # If no opinion is returned, then skip and proceed to next file in array.
        if (not one_opinion):
            continue

        # Skip opinions that are merely cert denials.
        if one_opinion.is_cert_denial():
            continue

        year = one_opinion.opinion_year
        op_plain_text = one_opinion.plain_text
        op_word_count = document_word_count(op_plain_text)

        if year in term_word_count_dict:
            current_total_count = term_word_count_dict[year]
            term_word_count_dict[year] = current_total_count + op_word_count
        else:
            term_word_count_dict[year] = op_word_count

    output_file = open(param_output_file, "w")
    for year in sorted(term_word_count_dict):
        total_count = term_word_count_dict[year]
        output_file.write(str(year) + ", " + str(total_count) + "\n")

def save_weighted_tf_per_year(source_folder, count_method=leg_hist_count):

    term_word_count_dict = {}

    # Generates file_array, which is an array of the names of every file
    for fileList in os.walk(source_folder):
        file_array = fileList[2]

    # Steps through, opening each file in folder
    for oneFile in file_array:

        file_plus_folder = source_folder + "/" + oneFile
        one_opinion = load_opinion_from_court_listener_file(file_plus_folder)

        # If no opinion is returned, then skip and proceed to next file in array.
        if (not one_opinion):
            continue

        # Skip opinions that are merely cert denials.
        if one_opinion.is_cert_denial():
            continue

        year = one_opinion.opinion_year
        op_plain_text = one_opinion.plain_text
        op_hit_count = count_method(op_plain_text)
        op_word_count = document_word_count(op_plain_text)
    
        if year in term_word_count_dict:
            [current_hit_count, current_total_count] = term_word_count_dict[year]
            term_word_count_dict[year] = [current_hit_count + op_hit_count, current_total_count + op_word_count]
        else:
            term_word_count_dict[year] = [op_hit_count, op_word_count]

    output_file = open(param_output_file, "w")
    for year in sorted(term_word_count_dict):
        [hist_count, total_count] = term_word_count_dict[year]
        output_file.write(str(year) + ", " + str(hist_count / total_count) + "\n")


def save_percentage_containing_per_year(source_folder):

    occurence_count_dict = {}

    # Generates file_array, which is an array of the names of every file
    for fileList in os.walk(source_folder):
        file_array = fileList[2]

    # Steps through, opening each file in folder
    for oneFile in file_array:

        file_plus_folder = source_folder + "/" + oneFile
        one_opinion = load_opinion_from_court_listener_file(file_plus_folder)

        # If no opinion is returned, then skip and proceed to next file in array.
        if (not one_opinion):
            continue

        # Skip opinions that are merely cert denials.
        if one_opinion.is_cert_denial():
            continue

        year = one_opinion.opinion_year
        op_plain_text = one_opinion.plain_text
        contains_leg_hist = 0
        if leg_hist_count(op_plain_text) > 0:
            contains_leg_hist = 1

        if year in occurence_count_dict:
            [current_hist_count, current_total_count] = occurence_count_dict[year]
            occurence_count_dict[year] = [current_hist_count + contains_leg_hist, current_total_count + 1]
        else:
            occurence_count_dict[year] = [contains_leg_hist, 1]

    output_file = open(param_output_file, "w")
    for year in sorted(occurence_count_dict):
        [hist_count, total_count] = occurence_count_dict[year]
        output_file.write(str(year) + ", " + str(hist_count / total_count) + "\n")

save_weighted_tf_per_year(param_source_folder, textualist_count)