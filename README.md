# LeadLine

*Title Generation - a headline composed from a paragraph's own words, using extractive NLP.*

**Live demo:** https://leadline-pink.vercel.app - try it in the browser, no install needed.

**Problem:** Writers, students and developers draft paragraphs long before they have a headline for them, and a good title is slow to find by hand. This project turns a paragraph into a shortlist of honest, extractive titles in milliseconds, with no model download, no API key and no internet connection.

## What it does

Paste or pass in a paragraph and the engine reads it the way a subeditor skims: it scores every sentence, finds the phrases the paragraph keeps returning to, notices the names and capitalised terms it uses, and composes titles from the paragraph's own words. Nothing is paraphrased by a language model and nothing is invented: every word in a generated title comes from the paragraph itself.

It is built for:

- Writers and bloggers who want headline options for a draft.
- Students summarising an essay or report section.
- Developers who need a small, dependency-free text feature they can read end to end.

## Title styles

The engine composes titles in up to four styles. Every style listed here is implemented and tested:

- **Concise** - the single strongest keyphrase in the paragraph, title-cased. The shortest honest label for the text.
- **Descriptive** - the strongest keyphrase paired with the runner-up, in the classic "Main Topic: Second Angle" headline form.
- **Lead sentence** - the highest scoring sentence, trimmed to its opening clause. Closest to how the paragraph introduces itself.
- **Question** - offered only when the paragraph itself asks a question; the engine reuses that question, cleaned up. If the text asks nothing, this style is not faked and does not appear.

## How it works

The engine (`title_engine/generator.py`) uses only the Python standard library:

1. **Tokenising and sentence splitting** with regular expressions.
2. **Word scoring** - content words (length 3 or more, not in a built-in stopword list) are scored by frequency, normalised against the most frequent word.
3. **Sentence scoring** - each sentence is scored from its content words, with a bonus for appearing early in the paragraph, so the lead counts for more.
4. **Keyphrase extraction** - one, two and three word runs of content words are scored from their words and their frequency; capitalised sequences in the original text (names, places, organisations) are extracted separately and boosted, because names usually belong in titles.
5. **Composition** - the styles above are assembled from the top keyphrases and the top sentence.

## Project layout

- `main.py` - command line entry point.
- `title_engine/` - the engine package: `generator.py` (the NLP engine) and `server.py` (the Flask web server).
- `data/examples.json` - sample paragraphs with human-written reference titles.
- `examples/run_demo.py` - runs the engine over every sample paragraph.
- `examples/evaluate.py` - measures the engine against the reference titles.
- `web/index.html` - the LeadLine web front end, served by the project's own server.

## Run it

You need Python 3. The engine, the command line tool, the demo and the evaluation run on the standard library alone. Only the web server needs Flask:

```
pip install -r requirements.txt
```

### 1. Command line

```
python main.py "Your paragraph goes here, as one quoted argument."
```

Or pipe a paragraph in:

```
echo "Your paragraph text." | python main.py
```

Useful flags: `--style concise` (repeatable) to ask for specific styles, and `--file notes.txt` to read the paragraph from a file.

### 2. Demo

```
python examples/run_demo.py
```

Prints every sample paragraph from `data/examples.json` with the titles the engine generates for it.

### 3. Evaluation

```
python examples/evaluate.py
```

Runs the generator on every sample paragraph and reports content-word overlap against the human reference titles, plus generation time per paragraph. The metric is defined in the Results section below.

### 4. Web app (LeadLine)

```
python -m title_engine.server
```

Then open http://127.0.0.1:5000 in a browser. The server also exposes JSON endpoints: `GET /api/health`, `GET /api/examples` and `POST /api/generate` with a JSON body of `{"paragraph": "..."}` (an optional `"styles"` list limits the styles returned).

## Data source

The sample paragraphs in `data/examples.json` were written for this project, across technology, science, sport, business and the environment, each with a human-written reference title. No external dataset is used and nothing is downloaded at run time.

## Results

Everything below was counted or measured by running the shipped files.

- **Files delivered:** 11 (engine package of 3 files, command line entry, demo and evaluation scripts, sample data, web page, requirements, license and this README).
- **Run modes verified:** 3 of 3 - the command line tool (argument, stdin and file input), the demo script over all sample paragraphs, and the web server (page served, health, examples and generate endpoints all exercised, including the empty-input error case).
- **Evaluation set:** the 12 sample paragraphs in `data/examples.json`, each with a human-written reference title.

**Metric, defined plainly:** content-word overlap. For one generated title, overlap is the number of distinct content words of the reference title that also appear in the generated title, divided by the number of distinct content words in the reference title. Content words are words of three or more letters that are not stopwords, using the engine's own definitions. It measures whether the engine picks the same key terms a human picked; it is not a general accuracy score, and no such score is claimed.

Mean overlap across the 12 examples, from `python examples/evaluate.py`:

- Concise: 0.223
- Descriptive: 0.293
- Lead sentence: 0.444
- Question: 0.750 (the style applied to 1 of the 12 paragraphs, the only one that asks a question)
- Best of styles (per example, the best single title): 0.530

**Speed:** a full title generation call took 0.66 ms per paragraph on average in the same run (slowest 0.97 ms, fastest 0.51 ms).

**Honest limits:** the engine is extractive, so it cannot coin a phrase the paragraph does not contain, and short or single-topic paragraphs give the descriptive style little second angle to work with. Titles are options for a human to choose from, not a replacement for one.

## License

MIT. See `LICENSE`. Copyright (c) 2026 Shreyas Sanjay Jadhav.
