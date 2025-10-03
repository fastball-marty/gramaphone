import os
import sys
import re
import random

def tokenize(file):
  """
  This function takes a validated file and returns its
  words, numbers, and punctuation marks [. , ? !] as 
  a list.
  """

  tokens = []

  # Read file contents 
  file_contents = file.read()

  # Decode bytes to string if needed
  if isinstance(file_contents, bytes):
    file_contents = file_contents.decode('utf-8')

  file_contents = file_contents.lower()

  # Only add words, numbers, or these punctuations [.,?!] to tokens list (greedy)
  tokens = re.findall(r'\w+|[.,?!]', file_contents)

  # Return list of tokens
  return tokens


def create_ngrams(tokens, n):
  """
  This function takes a list of tokens 
  and converts them into sentences, then to 
  ngrams of size n. If a sentence is less than 
  size n, that sentence is discarded. Returns two
  lists of strings: all ngrams, and the ngrams 
  that start a sentence.
  """

  # Punctuation marks that end sentences
  punctuation_mark = ['.', '?', '!']

  ngrams = []

  #Initialize cur_sentence <s> tags 
  cur_sentence = ['<s>'] * (n-1)  

  for cur_token in tokens:
    """
    Iterate over list of all tokens, creating sentences. 
    When sentence is punctuated, convert it to ngrams.
    Convert each ngram to a string and add it to list.
    """

    # Punctuation mark reached
    if (cur_token in punctuation_mark):
      
      # and sentence is longer than n 
      if (len(cur_sentence) > n - 1):
        
        # punctuate
        cur_sentence.append(cur_token)

        # Iterate through each token of the sentence to create ngrams
        for i in range((len(cur_sentence)) - n + 1 ):

          # grab n tokens, merge into string
          ngram = cur_sentence[i:i + n ]
          ngram = " ".join(ngram)

          # Add the ngram
          ngrams.append(ngram)

        # Empty cur_sentence for the next
        cur_sentence = ['<s>'] * (n-1)

      
      # If sentence was too short, empty cur_sentence
      else:
        cur_sentence = ['<s>'] * (n-1)

    else:
      # If sentence hasn't ended, add token to cur_sentence
      cur_sentence.append(cur_token)

  # Return list of ngrams
  return ngrams


def build_frequency_dict(ngrams):
  """
  This function takes a list of ngrams and converts them
  into dictionary entries, calculating the frequency of each
  ngram over total dictionary size. Returns the dictionary.
  """

  ngram_dict = {}

  # Itereate over each ngram, adding to dictionary
  for ngram in ngrams:
    if ngram not in ngram_dict:
      ngram_dict[ngram] = 1
    else:
      ngram_dict[ngram] += 1
    
  # Divide each ngram_dict entry by total # of ngrams
  for entry in ngram_dict:
    ngram_dict[entry] /= len(ngrams)

  # Retun dictionary
  return ngram_dict


def generate_sentences(n, m, ngrams):
  """
  This function generates m sentences using ngrams of 
  size n from the ngram dictionary. The function takes a random ngram 
  from start_grams to begin the sentence. Then iteratively, using
  the last n-1 tokens in the ngram, adds another token 
  to the sentence, based on a matching ngram of high frequency. 
  Continues adding tokens until a punctuation mark is found. 
  Prints all of the generated sentences.
  """

  # Punctuation marks to look out for
  end_punctuation = ['.', '?', '!']

  # List to store completed sentences
  completed_sentences = []

  # Generate m sentences
  for _ in range(m):

    # Initialize cur_sentence with a start token
    cur_sentence = ['<s>'] * (n-1)

    # Keep adding tokens to cur_sentence until a punctuation mark is added
    while (cur_sentence[-1] not in end_punctuation):

      # To store the potential next ngram
      max_freq = 0
      potential_matches = []
      
      # Isolate the last n-1 tokens in cur_sentence
      key = " ".join(cur_sentence[-(n-1):])

      # Iterate through all of the ngrams in ngram_dict
      for ngram, freq in ngrams.items():

        # Isolate the first n-1 tokens in the ngram, convert to string
        ngram_words = ngram.split()
        ngram_words = " ".join(ngram_words[:-1])

        # If the current ngram matches the key
        if ngram_words == key:
          # If the freq of that ngram is greater than the previous highest frequency 
          if freq >= max_freq:
            # Set the ngram freq to the new max
            max_freq = freq
      
            # Add the ngram to potential_matches
            if ngram not in potential_matches:
              potential_matches.append(ngram)
      
      if potential_matches:
        """
        Select a random ngram from the list of probable, high
        frequency matches, and append the last word 
        of the selected ngram to the current sentence
        """
        matching_ngram = random.choice(potential_matches)

        matching_ngram = matching_ngram.split()
        cur_sentence.extend(matching_ngram[-1:])
      else:
        # If no potential matches, use a random ngram
        random_ngram = random.choice(list(ngrams.keys()))
        cur_sentence.extend(random_ngram.split()[-1:])

    # Once complete, join cur_sentence list into a string
    cur_sentence = " ".join(cur_sentence)
    
    # Normalize cur_sentence
    cur_sentence = normalize_sentence(cur_sentence)

    completed_sentences.append(f"{cur_sentence}\n")

  return completed_sentences


def normalize_sentence(sentence):
  """
  This function normalizes an input string by
  capitalizing the first index, and removing spaces 
  before punctuation marks. Returns the 
  normalized sentence. 
  """

  # Punctuation marks to look out for
  punctuation = [",", ".", "!", "?"]

  # Trim leading start tags and spaces
  sentence = re.sub(r'<s>', "", sentence)
  sentence = sentence.strip()

  # Capitalize first letter of sentence
  sentence = sentence[0].upper() + sentence[1:]

  # To store the normalized sentence
  result = ''

  # Iterate through chars in sentence
  for i in range(0, len(sentence)):
    if sentence[i] == ' ' and sentence[i + 1] in punctuation:
      # If current char is a space and the next is punctuation, do not add to result
      continue

    # Capitalize the word 'I' 
    if sentence[i] == 'i' and sentence[i-1] == " " and sentence[i+1] == " ":
      result += sentence[i].upper()

    # Else, add the char
    else:
      result += sentence[i]

  # Return the normalized sentence
  return result