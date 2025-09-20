# The purpose of this program is to calculate TF scores with respect to all cumulative Internal Revenue
# Bulletins in a particular folder.

import os
from Text_Scoring import leg_hist_count
from Text_Scoring import textualist_count, dictionary_count, textualist_count_ex_dictionaries
from Text_Scoring import normative_count
from Text_Scoring import normative_list
from Text_Scoring import interpretive_count
from Text_Scoring import document_word_count
from Text_Scoring import pre_process_IRB
from Text_Scoring import investigate_term_use
from Text_Scoring import common_term_count, td_count
from Text_Scoring import leg_hist_list
from Text_Scoring import textualist_list
from Text_Scoring import substantive_canon_count
from Text_Scoring import tax_sub_canons_list

# PARAMETERS
param_source_folder = "C:/Users/thech/Documents/Data/IRB Texts"
param_destination_folder = "C:/Users/thech/Documents/Data/Processed IRB Texts"
param_output_file = "C:/Users/thech/Documents/Data/Results/IRB-results.csv"
param_tracking_file = "C:/Users/thech/Documents/Data/Results/IRB-odd_results.csv"
pre_processed_folder = "C:/Users/thech/Documents/Data/Processed IRB Texts"

def pre_process_all():
	# Generates file_array, which is an array of the names of every file
	for fileList in os.walk(param_source_folder):
		file_array = fileList[2]

	# Steps through, opening each file in folder
	for oneFile in file_array:

		year = oneFile.split("-")[0].split(".")[0]

		# So that I can process in batches, since up to 2017 is already done
		if int(year) < 2017:
			continue

		my_file = open(param_source_folder + "/" + oneFile)

		print("Processing: " + str(year))

		is_utf = False
		try:
			op_plain_text = my_file.read()
		except:
			print("UTF year: " + str(year))
			my_file = open(param_source_folder + "/" + oneFile, encoding="utf-8")
			op_plain_text = my_file.read()
			is_utf = True

		op_plain_text = pre_process_IRB(op_plain_text, year)

		output_file_string = param_destination_folder + "/" + str(year) + ".txt"

		output_file = open(output_file_string, "w", encoding="utf-8")
		output_file.write(op_plain_text)
		output_file.close()

def save_tf_per_year(source_folder, count_method=leg_hist_count):

	term_word_count_dict = {}
	# word_count = 0

	# Generates file_array, which is an array of the names of every file
	for fileList in os.walk(source_folder):
		file_array = fileList[2]

	# Steps through, opening each file in folder
	for oneFile in file_array:

		year = oneFile.split("-")[0].split(".")[0]
		print("Analyzing " + year)
		my_file = open(source_folder + "/" + oneFile)

		try:
			op_plain_text = my_file.read()
		except:
			print("UTF year: " + str(year))
			my_file = open(source_folder + "/" + oneFile, encoding="utf-8")
			op_plain_text = my_file.read()

		op_hit_count = count_method(op_plain_text)
		op_word_count = document_word_count(op_plain_text)
		# word_count = word_count + op_word_count

		if year in term_word_count_dict:
			[current_hist_count, current_total_count] = term_word_count_dict[year]
			term_word_count_dict[year] = [current_hist_count + op_hit_count, current_total_count + op_word_count]
		else:
			term_word_count_dict[year] = [op_hit_count, op_word_count]

		# print("Total word count: " + str(word_count))

	output_file = open(param_output_file, "w")
	output_file.write("Year, Term Frequency, LOWESS\n")
	for year in sorted(term_word_count_dict):
		[hist_count, total_count] = term_word_count_dict[year]
		print("Year: " + str(year) + "   -   hist_count: " + str(hist_count) + "   -   total_count = " + str(total_count))
		output_file.write(str(year) + ", " + str(hist_count / total_count) + "\n")

def investigate_IRB(filename, list):

	year = filename.split("/")[-1].split("-")[0]
	my_file = open(filename)
	try:
		op_plain_text = my_file.read()
	except:
		print("UTF year: " + str(year))
		my_file = open(filename, encoding="utf-8")
		op_plain_text = my_file.read()

	investigate_term_use(op_plain_text, list)

# Finds the most common words in a particular IRB year
def investigate_words(year):

	filename = "C:/Users/thech/Data/IRB Texts/" + str(year) + ".txt"
	my_file = open(filename)
	try:
		op_plain_text = my_file.read()
	except:
		print("UTF year: " + str(year))
		my_file = open(filename, encoding="utf-8")
		op_plain_text = my_file.read()

	op_plain_text = pre_process_IRB(op_plain_text, year)

	all_words_dict = {}

	for word in op_plain_text.split():

		if word in all_words_dict:
			all_words_dict[word] = all_words_dict[word] + 1
		else:
			all_words_dict[word] = 1

	for word in sorted(all_words_dict, key=all_words_dict.get):
		print(word + ": " + str(all_words_dict[word]))

# pre_process_all()
save_tf_per_year(param_destination_folder, textualist_count_ex_dictionaries)
# investigate_IRB("C:/Users/thech/Data/Processed IRB Texts/2006.txt", normative_list)
# investigate_words(1976)
