from flask import Flask, request, render_template
import ngram

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
  output = None
  error = None
  if request.method == "POST":
    try:
      # Get the integers from form, validate minimum 1
      n = int(request.form.get("n"))
      m = int(request.form.get("m"))
      if n < 1 or m < 1:
        raise ValueError("Values must be >= 1")
    except (ValueError, TypeError):
        error = "Please enter valid positive integers for both inputs."
      
    # Get files
    files = request.files.getlist('files')
    if not files or any(file.filename == '' for file in files):
      return render_template('index.html', error="Please upload at least one .txt file")

    # Store tokens from each file
    tokens = []

    for file in files:
      if file and file.filename.endswith('.txt'):
        try:
          tokenized = ngram.tokenize(file)
          tokens.append(tokenized)
        except Exception as e:
          return render_template('index.html', error=f"Error tokenizing {file.filename}: {str(e)}")
      else:
        return render_template('index.html', error="Only .txt files are allowed")

    combined_tokens = [token for sublist in tokens for token in sublist]

    if not combined_tokens:
      return (render_template('index.html', error="No tokens found in uploaded files."))

    ngrams = ngram.create_ngrams(combined_tokens, n)
    ngram_dict = ngram.build_frequency_dict(ngrams)
    output = ngram.generate_sentences(n, m, ngram_dict) 
    
  return render_template("index.html", output=output, error=error)

if __name__ == '__main__':
  app.run(debug=True)
