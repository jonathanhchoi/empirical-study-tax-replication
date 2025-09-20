# The purpose of this code is to parse relevant portions of Court Listener bulk downloads contained in any particular folder.
# The program will read court opinions

from sklearn import datasets
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import LogisticRegressionCV
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.metrics import f1_score, matthews_corrcoef

from Text_Scoring import leg_hist_list
from Text_Scoring import textualist_list
from Text_Scoring import interpretive_count
from Text_Scoring import normative_list
from Text_Scoring import faithful_agent_list
from Text_Scoring import general_sub_canons_list
from Text_Scoring import deference_canons_list
from Text_Scoring import jurisdiction_list
from Text_Scoring import all_list
from Opinion import Opinion, did_taxpayer_win
import time

from wordcloud import WordCloud, get_single_color_func
import matplotlib.pyplot as plt

import random
import numpy as np
import eli5
import json_lines
import pandas as pd
from PIL import Image
from os import path
import os

from matplotlib import pyplot

# PARAMETERS
# Tax Court JSONL file
tax_file = "C:/Users/thech/Documents/Data/Tax Court Data - case.law/Tax Court Opinions.jsonl"

# Prediction Accuracy Results File
prediction_accuracy_filename = 'C:/Users/thech/Documents/Data/Results/Prediction Accuracy.csv'

# Prediction Weights File
prediction_weights_filename = 'C:/Users/thech/Documents/Data/Results/Prediction Weights.csv'

# Parametric Bootstrap Output File
bootstrap_output_filename = 'C:/Users/thech/Documents/Data/Results/Bootstrap.csv'

# District Court JSONL file
f_supp_1 = 'C:/Users/thech/Documents/Data/F Supp.jsonl'
f_supp_2 = 'C:/Users/thech/Documents/Data/Fed Supp 2d (1998 - 2014).jsonl'
f_supp_3 = 'C:/Users/thech/Documents/Data/F Supp 3 (2014 - present).jsonl'

# Set the portion of the dataset that will be held back for testing.
testing_percentage: float = 0.2

# Set the vocabulary for the machine learning
additional_terms = ["ambiguity", "vagueness", "ambiguities", "vague", "ambiguous", "unambiguous", "plain language",
                    "legislative intent", "statutory purpose"]
vocab_list = faithful_agent_list + additional_terms

def contains_vocab(text):

	for term in vocab_list:
		if term in text:
			return True

	return False

def create_separate_wordclouds_from_df(df, year):

	create_wordcloud_from_df_by_list(df, year, textualist_list, "text")
	create_wordcloud_from_df_by_list(df, year, general_sub_canons_list + deference_canons_list, "sub_canon")
	create_wordcloud_from_df_by_list(df, year, leg_hist_list, "leg")

def create_wordcloud_from_df_by_list(df, year, term_list=vocab_list, list_label="all", flip_colors=False):

	df = df[df.feature != "<BIAS>"]
	df = df[df.feature != "legislative history"]
	# df = df[df.feature != "burdensome"]
	df = df[df.feature != "committee report"]
	df = df[df.feature != "senate committee"]
	df = df[df.feature != "house committee"]
	my_dict = {row[1]: abs(row[2]) for row in df.values if row[1] in term_list}


	# Create mask to define shape of wordcloud.
	#mask = np.array(Image.open("C:/Users/thech/Pictures/Mask.png"))

	wordcloud = WordCloud(background_color="white")
	wordcloud.generate_from_frequencies(frequencies=my_dict)


	# Color words according to designation
	tax_word_list = [row[1] for row in df.values if row[2] > 0]
	other_word_list = [row[1] for row in df.values if row[2] < 0]

	if flip_colors == False:
		color_to_words = {'green': tax_word_list, 'red': other_word_list}
	else:
		color_to_words = {'red': tax_word_list, 'green': other_word_list}
	# Words that are not in any of the color_to_words values
	# will be colored with a grey single color function
	default_color = 'grey'

	# Create a color function with single tone
	grouped_color_func = SimpleGroupedColorFunc(color_to_words, default_color)

	# Create a color function with multiple tones
	# grouped_color_func = GroupedColorFunc(color_to_words, default_color)

	# Apply our color function
	wordcloud.recolor(color_func=grouped_color_func)

	wordcloud.to_file("C:/Users/thech/Documents/Data/Results/Wordclouds/" + str(year) + "-" + list_label + ".png")


class SimpleGroupedColorFunc(object):
	"""Create a color function object which assigns EXACT colors
	   to certain words based on the color to words mapping

	   Parameters
	   ----------
	   color_to_words : dict(str -> list(str))
		 A dictionary that maps a color to the list of words.

	   default_color : str
		 Color that will be assigned to a word that's not a member
		 of any value from color_to_words.
	"""

	def __init__(self, color_to_words, default_color):
		self.word_to_color = {word: color
		                      for (color, words) in color_to_words.items()
		                      for word in words}

		self.default_color = default_color

	def __call__(self, word, **kwargs):
		return self.word_to_color.get(word, self.default_color)


class GroupedColorFunc(object):
	"""Create a color function object which assigns DIFFERENT SHADES of
	   specified colors to certain words based on the color to words mapping.

	   Uses wordcloud.get_single_color_func

	   Parameters
	   ----------
	   color_to_words : dict(str -> list(str))
		 A dictionary that maps a color to the list of words.

	   default_color : str
		 Color that will be assigned to a word that's not a member
		 of any value from color_to_words.
	"""

	def __init__(self, color_to_words, default_color):
		self.color_func_to_words = [
			(get_single_color_func(color), set(words))
			for (color, words) in color_to_words.items()]

		self.default_color_func = get_single_color_func(default_color)

	def get_color_func(self, word):
		"""Returns a single_color_func associated with the word"""
		try:
			color_func = next(
				color_func for (color_func, words) in self.color_func_to_words
				if word in words)
		except StopIteration:
			color_func = self.default_color_func

		return color_func

	def __call__(self, word, **kwargs):
		return self.get_color_func(word)(word, **kwargs)

# This method processes the opinion to remove the most conspicuous procedural phrases that may provide biased results.
def pre_process_TC(text):

	# Make the plain text entirely lowercase.
	text = text.lower()

	# Replace all whitespace with single spaces (to avoid problems with line breaks and multiple spaces).
	text = " ".join(text.split())

	#text = text.replace("treasury inspector general for tax administration", "")
	# Refers to a specific line on an IRS form
	#text = text.replace("effective tax administration", "")

	text = text.replace("reports", "report")
	text = text.replace("jct", "joint committee")
	text = text.replace("cbo", "congressional budget office")
	text = text.replace("vague", "vagueness")
	text = text.replace("ambiguous", "ambiguity")
	text = text.replace("repeal by implication", "implied repeal")
	text = text.replace("implicitly repeal", "implied repeal")
	text = text.replace("rept.", "rep.")

	conf_rep_synonym_list = ["conf. rep.", "conf. rpt.", "conf.rep.", "conf.rpt.",
	                         "conf. comm. rep.", "conference comm. rep.", "conference committee"]
	for syn in conf_rep_synonym_list:
		text = text.replace(syn, "conference report")

	house_rep_synonym_list = ["h. rep.", "h.rep.", "h. rpt.", "h.rpt.", "h.r. rep."
	                          "h.r. rep.", "h. r. rep.", "h.r. rpt.", "h. r. rpt.", "h.r.rep.",
	                          "h.r.rpt.", "h. comm. rep.", "h.comm.rep.", "h. comm. rpt.", "h.comm.rpt.",
	                          "h.r. comm. rep.", "h.r.comm.rep.", "h.r. comm. rpt.", "h.r.comm.rpt.", "h. r. comm. rep.",
	                          "h. r.comm.rep.", "ways and means committee report", "congressional committee report",
	                          "house committee report"]
	for syn in house_rep_synonym_list:
		text = text.replace(syn, "house report")

	sen_rep_synonym_list = ["s. rep.", "s. rpt.", "s.rep.", "s.rpt.", "s. comm. rep.", "s.comm.rep.", "s. comm. rpt.",
	                        "s.comm.rpt.", "senate comm. rep.", "finance comm. rep.", "senate committee report",
	                        "finance committee report", "s. comm.", "s. subcomm."]
	for syn in sen_rep_synonym_list:
		text = text.replace(syn, "senate report")

	comm_rep_synonym_list = ["comm. rep.", "comm.rpt", "comm. rpt.", "committee report.", "comm.rep."]
	for syn in comm_rep_synonym_list:
		text = text.replace(syn, "committee report")

	text = text.replace("senate committee hearing", "senate hearing")
	text = text.replace("house committee hearing", "house hearing")

	cong_rec_synonym_list = ["cong. rec.", "cong.rec.", "rec. doc."]
	for syn in cong_rec_synonym_list:
		text = text.replace(syn, "congressional record")

	#fairness_synonym_list = ["unjust", "unfair", "injustice", "unfairness"]
	#for syn in fairness_synonym_list:
	#	text = text.replace(syn, "fairness")

	superfluity_synonym_list = ["superfluities", "superfluity"]
	for syn in superfluity_synonym_list:
		text = text.replace(syn, "surplusage")

	dictionary_synonym_list = ["dictionarium", "linguae britannicae", "world book", "funk & wagnall"]
	for syn in dictionary_synonym_list:
		text = text.replace(syn, "dictionary")

	#pub_policy_synonym_list = ["good public policy", "public policy goal"]
	#for syn in pub_policy_synonym_list:
	#	text = text.replace(syn, "public policy grounds")

	#administration_synonym_list = ["efficient tax collection", "tax administration"]
	#for syn in administration_synonym_list:
	#	text = text.replace(syn, "efficient administration")

	#text = text.replace("compliance burden", "regulatory burden")
	#text = text.replace("intrusive", "intrusiveness")
	text = text.replace("whole code", "whole act")
	text = text.replace("whole-act", "whole act")
	text = text.replace("whole-code", "whole act")
	text = text.replace("h. r. subcomm.", "house committee")
	text = text.replace("h.r. comm.", "house committee")
	text = text.replace("h. subcomm.", "house committee")
	text = text.replace("h.r. comm.", "house committee")
	text = text.replace("dictionarys", "dictionary")
	text = text.replace("expresio", "expressio")
	text = text.replace("inclusio", "expressio")
	text = text.replace("h.r. rep.", "house report")
	text = text.replace("house reporth.r. rep.", "house report")
	text = text.replace("presumption against pre-emption", "presumption against preemption")
	text = text.replace('house reporthouse report', "house report")

	return text

def get_random_court():
	coin_flip = random.randint(1, 2)

	if coin_flip == 1:
		return "tax"
	else:
		return "other"

# Returns a list of Opinion objects given a file
def load_opinions_from_file(file_name, opinion_type="tax", min_year=0, max_year=2020, max_number=100000,
                            determine_winner=False, determine_party=False):

	# List of opinions
	opinion_list = []

	year_quota_dict = {}
	for year in range(min_year, max_year + 1):
		year_quota_dict[year] = round(max_number / (max_year - min_year + 1))

	# Steps through, each line in the JSONL file
	open_file = open(file_name, "rb")

	count = 0

	for opinion_line in json_lines.reader(open_file):

		new_opinion = Opinion.generate_opinion(opinion_line, opinion_type=opinion_type, pre_process_method=pre_process_TC)

		if new_opinion == None:
			continue

		# If there's a min_year, skip unless year >= min_year
		if new_opinion.opinion_year < min_year:
			continue
		# Same for max_year
		if new_opinion.opinion_year > max_year:
			continue

		if year_quota_dict[new_opinion.opinion_year] <= 0:
			continue

		# If no interpretation occurs, skip
		#if interpretive_count(new_opinion.plain_text) == 0:
		#	continue
		if not contains_vocab(new_opinion.plain_text):
			continue

		if determine_winner == True and new_opinion.taxpayer_wins == None:
			continue

		if determine_party == True and new_opinion.party == None:
			continue

		opinion_list.append(new_opinion)

		year_quota_dict[year] = year_quota_dict[year] - 1
		count = count + 1
		if count >= max_number:
			break

	return opinion_list

def load_district_opinions(start_year, end_year, number_of_tax_opinions):

	district_opinions = []

	if start_year <= 1998:
		district_opinions = district_opinions + load_opinions_from_file(f_supp_1, "other", min_year=start_year, max_year=min(end_year, 1998),
		                                                                max_number=number_of_tax_opinions)
	if end_year >= 1998 and start_year <= 2014 and len(district_opinions) < number_of_tax_opinions:
		district_opinions = district_opinions + load_opinions_from_file(f_supp_2, "other", min_year=max(start_year, 1998),
		                                                                max_year=min(end_year, 2014),
		                                                                max_number=number_of_tax_opinions-len(district_opinions))
	if end_year >= 2014 and len(district_opinions) < number_of_tax_opinions:
		district_opinions = district_opinions + load_opinions_from_file(f_supp_3, "other", min_year=max(start_year, 2014),
		                                                                max_year=end_year,
		                                                                max_number=number_of_tax_opinions-len(district_opinions))

	return district_opinions

def load_bankruptcy_opinions(start_year, end_year, number_of_tax_opinions):

	return load_opinions_from_file("C:/Users/thech/Documents/Data/West's Bankruptcy Reporter 1980-2014.jsonl", "bankruptcy", min_year=start_year, max_year=end_year, max_number=number_of_tax_opinions)

def load_court_of_claims_opinions(start_year, end_year, number_of_tax_opinions):

	return load_opinions_from_file("C:/Users/thech/Documents/Data/Federal Claims Reporter 1993-2014.jsonl", "other", min_year=start_year, max_year=end_year, max_number=number_of_tax_opinions)


def two_court_ml_by_year_range(start_year, end_year, opinion_loader=load_district_opinions):

	# Creates list all_opinions consisting of all the opinions from the tax and district courts
	tax_opinions = load_opinions_from_file(tax_file, "tax", min_year=start_year, max_year=end_year)
	number_of_tax_opinions = len(tax_opinions)

	other_opinions = opinion_loader(start_year, end_year, number_of_tax_opinions)

	# print("Number of District Court opinions: " + str(len(district_opinions)))
	all_opinions = tax_opinions + other_opinions
	print("Number of Tax Court opinions: " + str(number_of_tax_opinions))
	print("Number of Other Court opinions: " + str(len(other_opinions)))

	# Sets aside a random sample from the opinion text/type arrays to use for testing.
	number_to_test: int = round(len(all_opinions) * testing_percentage)
	test_opinions_text = []
	test_opinions_type = []

	for x in range(number_to_test):
		random_index = random.randint(0, len(all_opinions)-1)
		test_opinions_text.append(all_opinions[random_index].plain_text)
		test_opinions_type.append(all_opinions[random_index].opinion_type)
		del all_opinions[random_index]

	# Randomly shuffle array of opinions
	random.shuffle(all_opinions)

	# Now create array of opinion texts and types.
	train_opinions_text = []
	train_opinions_type = []
	for x in range(len(all_opinions)-1, 0, -1):
		train_opinions_text.append(all_opinions[x].plain_text)
		train_opinions_type.append(all_opinions[x].opinion_type)
		del all_opinions[x]

	# print(train_opinions_type[len(train_opinions_type)-1])
	# print(train_opinions_text[len(train_opinions_text)-1])

	# Creates the training dataset that will be used for word vectors and machine learning.
	dataset = datasets.base.Bunch(data=train_opinions_text, target=train_opinions_type)

	# Set up list of words for vocabulary, with punctuation removed.
	processed_vocab_list = []
	for phrase in vocab_list:
		phrase = phrase.replace("-", " ")
		phrase = phrase.replace("  ", " ")
		if phrase[-1] == " ":
			phrase = phrase[:-1]
		if phrase not in processed_vocab_list and "tax" not in phrase:
			# print(phrase)
			processed_vocab_list.append(phrase)

	# Pipeline will vectorize plaintext for MNB analysis, apply tf-idf methodology, and train based on MNB
	# Vectorizer uses the n-gram range specified below. Results will be sensitive to this setting.
	text_clf = Pipeline([
		('vectorizer', CountVectorizer(ngram_range=(1,3), vocabulary=processed_vocab_list)),
		('transformer', TfidfTransformer(use_idf=True, sublinear_tf=True)),
		('classifier', LogisticRegressionCV(max_iter=1000, cv=5, refit=True)),
	])

	# Train using dataset and parameters specified in Pipeline
	text_clf.fit(dataset.data, dataset.target)

	# Evaluate predictive accuracy
	predicted = text_clf.predict(test_opinions_text)
	print(test_opinions_type)
	print(predicted)
	ccr = np.mean(predicted == test_opinions_type)
	f1 = f1_score(test_opinions_type, predicted, pos_label="tax")
	mcc = matthews_corrcoef(test_opinions_type, predicted)
	results_string = str(start_year) + ", " + str(ccr) + ", " + str(f1) + ", " + str(mcc) + ", " + str(number_of_tax_opinions)
	print(results_string)

	# Open file to write output to
	output_file = open("C:/Users/thech/Documents/Data/Results/Analysis - " + str(start_year) + ".txt", "w", encoding="utf8")

	# Print most discriminating features to file
	weight_explan = eli5.explain_weights(text_clf.named_steps['classifier'], vec=text_clf.named_steps['vectorizer'], top=None,
	                                     target_names=["other", "tax"])
	output_file.write(eli5.format_as_text(weight_explan))
	# Close output file
	output_file.close()

	eli5_df = eli5.format_as_dataframe(weight_explan)
	create_separate_wordclouds_from_df(eli5_df, start_year)
	create_wordcloud_from_df_by_list(eli5_df, start_year)

	# Write prediction accuracy to file
	prediction_accuracy_file = open(prediction_accuracy_filename, "a")
	prediction_accuracy_file.write(results_string + "\n")
	prediction_accuracy_file.close()


def ml_does_taxpayer_win(start_year, end_year):
	# Creates list all_opinions consisting of all the opinions from the tax and district courts
	tax_opinions = load_opinions_from_file(tax_file, "tax", min_year=start_year, max_year=end_year, determine_winner=True)
	number_of_tax_opinions = len(tax_opinions)
	taxpayer_win_count = 0
	for opinion in tax_opinions:
		if opinion.taxpayer_wins == True:
			taxpayer_win_count = taxpayer_win_count + 1

	print("Taxpayer win count: " + str(taxpayer_win_count))

	# Undersample by dropping cases where IRS wins
	tp_win_count = len([opinion for opinion in tax_opinions if opinion.taxpayer_wins == True])
	irs_win_count = len([opinion for opinion in tax_opinions if opinion.taxpayer_wins == False])
	number_to_delete = irs_win_count - tp_win_count

	for count in range(number_to_delete):

		delete_number = random.randint(0, (number_to_delete - count))
		index_to_delete = 0

		for delete_count in range(delete_number):
			while(tax_opinions[index_to_delete].taxpayer_wins == True):
				index_to_delete = index_to_delete + 1

		tax_opinions.pop(index_to_delete)



	# print("Number of District Court opinions: " + str(len(district_opinions)))
	# taxpayer_opinions = [tax_opinion for tax_opinion in tax_opinions if tax_opinion.taxpayer_wins == True]
	# irs_opinions = [tax_opinion for tax_opinion in tax_opinions if tax_opinion.taxpayer_wins == False]
	# print("Number of Tax Court opinions: " + str(len(taxpayer_opinions)))
	# print("Number of Other Court opinions: " + str(len(irs_opinions)))

	# Sets aside a random sample from the opinion text/type arrays to use for testing.
	number_to_test: int = round(len(tax_opinions) * testing_percentage)
	test_opinions_text = []
	test_opinions_taxpayer_wins = []

	for x in range(number_to_test):
		random_index = random.randint(0, len(tax_opinions) - 1)
		test_opinions_text.append(tax_opinions[random_index].plain_text)
		test_opinions_taxpayer_wins.append(str(tax_opinions[random_index].taxpayer_wins))
		del tax_opinions[random_index]

	# Randomly shuffle array of opinions
	random.shuffle(tax_opinions)

	# Now create array of opinion texts and types.
	train_opinions_text = []
	train_opinions_taxpayer_wins = []
	for x in range(len(tax_opinions) - 1, 0, -1):
		train_opinions_text.append(tax_opinions[x].plain_text)
		train_opinions_taxpayer_wins.append(str(tax_opinions[x].taxpayer_wins))
		del tax_opinions[x]

	# print(train_opinions_type[len(train_opinions_type)-1])
	# print(train_opinions_text[len(train_opinions_text)-1])

	# Creates the training dataset that will be used for word vectors and machine learning.
	dataset = datasets.base.Bunch(data=train_opinions_text, target=train_opinions_taxpayer_wins)

	# Set up list of words for vocabulary, with punctuation removed.
	processed_vocab_list = []
	for phrase in vocab_list:
		phrase = phrase.replace("-", " ")
		phrase = phrase.replace("  ", " ")
		if phrase[-1] == " ":
			phrase = phrase[:-1]
		if phrase not in processed_vocab_list and "tax" not in phrase:
			# print(phrase)
			processed_vocab_list.append(phrase)

	# Pipeline will vectorize plaintext for MNB analysis, apply tf-idf methodology, and train based on MNB
	# Vectorizer uses the n-gram range specified below. Results will be sensitive to this setting.
	text_clf = Pipeline([
		('vectorizer', CountVectorizer(ngram_range=(1, 3), vocabulary=processed_vocab_list)),
		('transformer', TfidfTransformer(use_idf=True, sublinear_tf=True)),
		('classifier', LogisticRegressionCV(max_iter=500, cv=5, refit=True)),
	])

	# Train using dataset and parameters specified in Pipeline
	text_clf.fit(dataset.data, dataset.target)

	# Evaluate predictive accuracy
	predicted = text_clf.predict(test_opinions_text)
	print(predicted)
	print(test_opinions_taxpayer_wins)
	print(set(test_opinions_taxpayer_wins) - set(predicted))
	ccr = np.mean(predicted == test_opinions_taxpayer_wins)
	mcc = matthews_corrcoef(test_opinions_taxpayer_wins, predicted)
	f1 = f1_score(test_opinions_taxpayer_wins, predicted, pos_label="True")
	results_string = str(start_year) + ", " + str(ccr) + ", " + str(f1) + ", " + str(mcc) + ", " + str(number_of_tax_opinions)
	print(results_string)

	# Open file to write output to
	output_file = open("C:/Users/thech/Documents/Data/Results/Analysis - " + str(start_year) + ".txt", "w", encoding="utf8")

	# Print most discriminating features to file
	weight_explan = eli5.explain_weights(text_clf.named_steps['classifier'], vec=text_clf.named_steps['vectorizer'],
	                                     top=None,
	                                     target_names=["True", "False"], targets=["True", "False"])
	output_file.write(eli5.format_as_text(weight_explan))
	# Close output file
	output_file.close()

	eli5_df = eli5.format_as_dataframe(weight_explan)
	create_wordcloud_from_df_by_list(eli5_df, start_year, flip_colors=True)

	# Write prediction accuracy to file
	prediction_accuracy_file = open(prediction_accuracy_filename, "a")
	prediction_accuracy_file.write(results_string + "\n")
	prediction_accuracy_file.close()

def bootstrapping_two_court_ml(start_year, end_year, opinion_loader=load_district_opinions, eli5_on=True, n_iterations=1000):

	# Creates list all_opinions consisting of all the opinions from the tax and district courts
	tax_opinions = load_opinions_from_file(tax_file, "tax", min_year=start_year, max_year=end_year)
	number_of_tax_opinions = len(tax_opinions)

	other_opinions = opinion_loader(start_year, end_year, number_of_tax_opinions)

	# Set up list of words for vocabulary, with punctuation removed.
	processed_vocab_list = []
	for phrase in vocab_list:
		phrase = phrase.replace("-", " ")
		phrase = phrase.replace("  ", " ")
		if phrase[-1] == " ":
			phrase = phrase[:-1]
		if phrase not in processed_vocab_list and "tax" not in phrase:
			# print(phrase)
			processed_vocab_list.append(phrase)

	# print("Number of District Court opinions: " + str(len(district_opinions)))
	all_opinions = tax_opinions + other_opinions
	print("Number of Tax Court opinions: " + str(number_of_tax_opinions))
	print("Number of Other Court opinions: " + str(len(other_opinions)))

	# configure bootstrap
	num_opinions = len(all_opinions)
	num_to_test = round(num_opinions * testing_percentage)
	num_to_train = num_opinions - num_to_test

	# run bootstrap
	mcc_stats = list()
	accuracy_stats = list()
	f1_stats = list()

	# Track prediction accuracy
	prediction_accuracy_file = open(prediction_accuracy_filename, "w")

	# Keep time
	start_time = time.time()

	for i in range(n_iterations):

		print("Iteration #" + str(i+1))

		if i > 0:

			current_time = time.time()
			elapsed_time = current_time - start_time
			time_per_iteration = elapsed_time / i
			seconds_remaining = (n_iterations - i) * time_per_iteration
			print (str(elapsed_time / 60) + " minutes elapsed, " + str(seconds_remaining / 60) + " minutes remaining")

		test_opinions_text = []
		test_opinions_type = []

		for x in range(num_to_test):

			random_index = random.randrange(0, num_opinions)
			test_opinions_text.append(all_opinions[random_index].plain_text)
			test_opinions_type.append(all_opinions[random_index].opinion_type)

		# Now create array of opinion texts and types.
		train_opinions_text = []
		train_opinions_type = []
		for x in range(num_to_train):

			random_index = random.randrange(0, num_opinions)
			train_opinions_text.append(all_opinions[random_index].plain_text)
			train_opinions_type.append(all_opinions[random_index].opinion_type)

		# Creates the training dataset that will be used for word vectors and machine learning.
		dataset = datasets.base.Bunch(data=train_opinions_text, target=train_opinions_type)

		# Pipeline will vectorize plaintext for MNB analysis, apply tf-idf methodology, and train based on MNB
		# Vectorizer uses the n-gram range specified below. Results will be sensitive to this setting.
		text_clf = Pipeline([
			('vectorizer', CountVectorizer(ngram_range=(1, 3), vocabulary=processed_vocab_list)),
			('transformer', TfidfTransformer(use_idf=True, sublinear_tf=True)),
			('classifier', LogisticRegressionCV(max_iter=1000, cv=5, refit=True)),
		])

		# Train using dataset and parameters specified in Pipeline
		text_clf.fit(dataset.data, dataset.target)

		# Evaluate predictive accuracy
		predicted = text_clf.predict(test_opinions_text)
		# print(test_opinions_type)
		# print(predicted)
		ccr = np.mean(predicted == test_opinions_type)
		f1 = f1_score(test_opinions_type, predicted, pos_label="tax")
		mcc = matthews_corrcoef(test_opinions_type, predicted)
		results_string = str(start_year) + ", " + str(ccr) + ", " + str(f1) + ", " + str(mcc) + ", " + str(
			number_of_tax_opinions)
		print(results_string)
		prediction_accuracy_file.write(results_string + "\n")

		# Store accuracy
		mcc_stats.append(mcc)
		accuracy_stats.append(ccr)
		f1_stats.append(f1)

		if eli5_on:
			# Print most discriminating features
			weight_explan = eli5.explain_weights(text_clf.named_steps['classifier'], vec=text_clf.named_steps['vectorizer'],
			                                     top=None,
			                                     target_names=["other", "tax"])
			eli5_df = eli5.format_as_dataframe(weight_explan)
			# print(eli5_df)

			eli5_df.to_csv(prediction_weights_filename, mode='a', header=False)



	# plot scores
	pyplot.hist(accuracy_stats)
	pyplot.show()

	# confidence interval: MCC
	alpha = 0.95
	p = ((1.0 - alpha) / 2.0) * 100
	lower = max(0.0, np.percentile(mcc_stats, p))
	p = (alpha + ((1.0 - alpha) / 2.0)) * 100
	upper = min(1.0, np.percentile(mcc_stats, p))
	print('MCC: %.1f confidence interval %.1f%% and %.1f%%' % (alpha * 100, lower * 100, upper * 100))

	# confidence interval: accuracy
	alpha = 0.95
	p = ((1.0 - alpha) / 2.0) * 100
	lower = max(0.0, np.percentile(accuracy_stats, p))
	p = (alpha + ((1.0 - alpha) / 2.0)) * 100
	upper = min(1.0, np.percentile(accuracy_stats, p))
	print('Accuracy: %.1f confidence interval %.1f%% and %.1f%%' % (alpha * 100, lower * 100, upper * 100))

	# confidence interval: f1
	alpha = 0.95
	p = ((1.0 - alpha) / 2.0) * 100
	lower = max(0.0, np.percentile(f1_stats, p))
	p = (alpha + ((1.0 - alpha) / 2.0)) * 100
	upper = min(1.0, np.percentile(f1_stats, p))
	print('F1: %.1f confidence interval %.1f%% and %.1f%%' % (alpha * 100, lower * 100, upper * 100))

	prediction_accuracy_file.close()




def calculate_parametric_bootstrap_CI_from_file_performance():

	stats_file = open('C:/Users/thech/Documents/Data/CSVs for R/Prediction Accuracy - CFC, 1000 iterations, 9.27.2019.csv', 'r')
	# stats_file = open('C:/Users/thech/Documents/Data/Results/Prediction Accuracy.csv', 'r')

	stats_string = stats_file.read()
	#print(stats_string)

	stats_lines = stats_string.split("\n")
	del stats_lines[0] # Remove the header line

	mcc_stats = list()
	accuracy_stats = list()
	f1_stats = list()

	output_file = open(bootstrap_output_filename, "w")
	output_file.write("Measurement,Confidence,Median,Lower,Upper\n")

	for line in stats_lines:

		# print(line)
		stats_array = line.split(",")

		if len(stats_array) < 5:
			break

		accuracy_stats.append(float(stats_array[1]))
		f1_stats.append(float(stats_array[2]))
		mcc_stats.append(float(stats_array[3]))

	# confidence interval: MCC, 95%
	alpha = 0.95
	p = ((1.0 - alpha) / 2.0) * 100
	lower = max(0.0, np.percentile(mcc_stats, p))
	p = (alpha + ((1.0 - alpha) / 2.0)) * 100
	upper = min(1.0, np.percentile(mcc_stats, p))
	print('MCC: %.1f confidence interval %.1f%% and %.1f%%' % (alpha * 100, lower * 100, upper * 100))
	median = np.percentile(mcc_stats, 50)
	output_file.write("MCC," + str(alpha * 100) + "%," + str(median) + "," + str(lower) + "," + str(upper) + "\n")

	# confidence interval: accuracy, 95%
	alpha = 0.95
	p = ((1.0 - alpha) / 2.0) * 100
	lower = max(0.0, np.percentile(accuracy_stats, p))
	p = (alpha + ((1.0 - alpha) / 2.0)) * 100
	upper = min(1.0, np.percentile(accuracy_stats, p))
	print('Accuracy: %.1f confidence interval %.1f%% and %.1f%%' % (alpha * 100, lower * 100, upper * 100))
	median = np.percentile(accuracy_stats, 50)
	output_file.write("Accuracy," + str(alpha * 100) + "%," + str(median) + "," + str(lower) + "," + str(upper) + "\n")

	# confidence interval: f1, 95%
	alpha = 0.95
	p = ((1.0 - alpha) / 2.0) * 100
	lower = max(0.0, np.percentile(f1_stats, p))
	p = (alpha + ((1.0 - alpha) / 2.0)) * 100
	upper = min(1.0, np.percentile(f1_stats, p))
	print('F1: %.1f confidence interval %.1f%% and %.1f%%' % (alpha * 100, lower * 100, upper * 100))
	median = np.percentile(f1_stats, 50)
	output_file.write("F1," + str(alpha * 100) + "%," + str(median) + "," + str(lower) + "," + str(upper) + "\n")

	# confidence interval: MCC, 99%
	alpha = 0.99
	p = ((1.0 - alpha) / 2.0) * 100
	lower = max(0.0, np.percentile(mcc_stats, p))
	p = (alpha + ((1.0 - alpha) / 2.0)) * 100
	upper = min(1.0, np.percentile(mcc_stats, p))
	print('MCC: %.1f confidence interval %.1f%% and %.1f%%' % (alpha * 100, lower * 100, upper * 100))
	median = np.percentile(mcc_stats, 50)
	output_file.write("MCC," + str(alpha * 100) + "%," + str(median) + "," + str(lower) + "," + str(upper) + "\n")

	# confidence interval: accuracy, 99%
	alpha = 0.99
	p = ((1.0 - alpha) / 2.0) * 100
	lower = max(0.0, np.percentile(accuracy_stats, p))
	p = (alpha + ((1.0 - alpha) / 2.0)) * 100
	upper = min(1.0, np.percentile(accuracy_stats, p))
	print('Accuracy: %.1f confidence interval %.1f%% and %.1f%%' % (alpha * 100, lower * 100, upper * 100))
	median = np.percentile(accuracy_stats, 50)
	output_file.write("Accuracy," + str(alpha * 100) + "%," + str(median) + "," + str(lower) + "," + str(upper) + "\n")

	# confidence interval: f1, 99%
	alpha = 0.99
	p = ((1.0 - alpha) / 2.0) * 100
	lower = max(0.0, np.percentile(f1_stats, p))
	p = (alpha + ((1.0 - alpha) / 2.0)) * 100
	upper = min(1.0, np.percentile(f1_stats, p))
	print('F1: %.1f confidence interval %.1f%% and %.1f%%' % (alpha * 100, lower * 100, upper * 100))
	median = np.percentile(f1_stats, 50)
	output_file.write("F1," + str(alpha * 100) + "%," + str(median) + "," + str(lower) + "," + str(upper) + "\n")

	output_file.close()



def calculate_parametric_bootstrap_CI_from_file_for_weights():

	# stats_file = open('C:/Users/thech/Documents/Data/CSVs for R/Prediction Weights - District Courts, 1000 iterations, 9.27.2019.csv', 'r')
	stats_file = open('C:/Users/thech/Documents/Data/Results/Prediction Weights.csv', 'r')

	stats_string = stats_file.read()

	stats_lines = stats_string.split("\n")

	# Operative info are name of term in index 2, weight in index 3

	# Data structure is a dictionary with term as key and list of weights as value.
	weights_dict = {}

	# Forgot to merge expressio and inclusio! Do it now


	output_file = open(bootstrap_output_filename, "w")
	output_file.write("Term,Median,Lower_95,Upper_95,Lower_99,Upper_99\n")

	for line in stats_lines:

		# print(line)
		stats_array = line.split(",")

		if len(stats_array) < 4:
			break

		term = stats_array[2]
		weight = float(stats_array[3])

		if term in weights_dict:

			# print(weights_dict[term])

			weights_dict[term].append(weight)

		else:

			weights_dict[term] = [weight]

	for term in weights_dict:

		lower = np.percentile(weights_dict[term], 2.5)
		upper = np.percentile(weights_dict[term], 97.5)

		if lower < 0 and upper > 0:
			continue

		output_file.write(term + "," + str(np.percentile(weights_dict[term], 50)) + ",")
		print(term + ": 95% confidence interval - [" + str(lower) + " - " + str(upper) + "]")
		output_file.write(str(lower) + "," + str(upper) + ",")


		lower = np.percentile(weights_dict[term], 1)
		upper = np.percentile(weights_dict[term], 99)
		print(term + ": 99% confidence interval - [" + str(lower) + " - " + str(upper) + "]")
		output_file.write(str(lower) + "," + str(upper) + "\n")

	output_file.close()




def ml_party_affiliation(start_year, end_year):
	# Creates list all_opinions consisting of all the opinions from the tax and district courts
	tax_opinions = load_opinions_from_file(tax_file, "tax", min_year=start_year, max_year=end_year, determine_party=True)
	number_of_tax_opinions = len(tax_opinions)

	# Sets aside a random sample from the opinion text/type arrays to use for testing.
	number_to_test: int = round(len(tax_opinions) * testing_percentage)
	test_x = []
	test_y = []

	for x in range(number_to_test):
		random_index = random.randint(0, len(tax_opinions) - 1)
		test_x.append(tax_opinions[random_index].plain_text)
		test_y.append(str(tax_opinions[random_index].party))
		del tax_opinions[random_index]

	# Randomly shuffle array of opinions
	random.shuffle(tax_opinions)

	# Now create array of opinion texts and types.
	train_x = []
	train_y = []
	for x in range(len(tax_opinions) - 1, 0, -1):
		train_x.append(tax_opinions[x].plain_text)
		train_y.append(str(tax_opinions[x].party))
		del tax_opinions[x]

	# print(train_opinions_type[len(train_opinions_type)-1])
	# print(train_x[len(train_x)-1])

	# Creates the training dataset that will be used for word vectors and machine learning.
	dataset = datasets.base.Bunch(data=train_x, target=train_y)

	# Set up list of words for vocabulary, with punctuation removed.
	processed_vocab_list = []
	for phrase in vocab_list:
		phrase = phrase.replace("-", " ")
		phrase = phrase.replace("  ", " ")
		if phrase[-1] == " ":
			phrase = phrase[:-1]
		if phrase not in processed_vocab_list and "tax" not in phrase:
			# print(phrase)
			processed_vocab_list.append(phrase)

	# Pipeline will vectorize plaintext for MNB analysis, apply tf-idf methodology, and train based on MNB
	# Vectorizer uses the n-gram range specified below. Results will be sensitive to this setting.
	text_clf = Pipeline([
		('vectorizer', CountVectorizer(ngram_range=(1, 3), vocabulary=processed_vocab_list)),
		('transformer', TfidfTransformer(use_idf=True, sublinear_tf=True)),
		('classifier', LogisticRegressionCV(max_iter=500, cv=5, refit=True)),
	])

	# Train using dataset and parameters specified in Pipeline
	text_clf.fit(dataset.data, dataset.target)

	# Evaluate predictive accuracy
	predicted = text_clf.predict(test_x)
	print(predicted)
	print(test_y)
	print(set(test_y) - set(predicted))
	ccr = np.mean(predicted == test_y)
	mcc = matthews_corrcoef(test_y, predicted)
	f1 = f1_score(test_y, predicted, pos_label="rep")
	results_string = str(start_year) + ", " + str(ccr) + ", " + str(f1) + ", " + str(mcc) + ", " + str(number_of_tax_opinions)
	print(results_string)

	# Open file to write output to
	output_file = open("C:/Users/thech/Documents/Data/Results/Analysis - " + str(start_year) + ".txt", "w", encoding="utf8")

	# Print most discriminating features to file
	weight_explan = eli5.explain_weights(text_clf.named_steps['classifier'], vec=text_clf.named_steps['vectorizer'],
	                                     top=None,
	                                     target_names=["dem", "rep"], targets=["dem", "rep"])
	output_file.write(eli5.format_as_text(weight_explan))
	# Close output file
	output_file.close()

	eli5_df = eli5.format_as_dataframe(weight_explan)
	create_wordcloud_from_df_by_list(eli5_df, start_year, flip_colors=True)

	# Write prediction accuracy to file
	prediction_accuracy_file = open(prediction_accuracy_filename, "a")
	prediction_accuracy_file.write(results_string + "\n")
	prediction_accuracy_file.close()


# Refresh output file
# prediction_accuracy_file = open(prediction_accuracy_filename, "w")
# prediction_accuracy_file.write("Year, CCR, F1, MCC, N\n")
# prediction_accuracy_file.close()

#start_year = 2000
#increment = 15
#end_year = 2010

#while start_year <= end_year:
#	print("Analyzing year range: " + str(start_year) + " - " + str(start_year + (increment - 1)))
#	two_court_ml_by_year_range(start_year, start_year + (increment - 1),
#	                           opinion_loader=load_district_opinions)
#	start_year = start_year + increment



# ml_does_taxpayer_win(1942,2015)

# two_court_ml_by_year_range(2004, 2018, opinion_loader=load_district_opinions)

# ml_party_affiliation(1942, 2015)

# bootstrapping_two_court_ml(2004, 2018, opinion_loader=load_court_of_claims_opinions, n_iterations=100)

# calculate_parametric_bootstrap_CI_from_file_performance()

calculate_parametric_bootstrap_CI_from_file_for_weights()