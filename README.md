# GPTBAI

A chatbot that answers questions from a private set of documents and cites the files it used. It runs entirely on your own machine: the language model, the search index and the documents all stay local.

It was built for the COMP018 (Database Administration) final examination, following the course's `local-rag-ollama-guide.pdf`, which is included in this repo.

## Group 2

- Mark Anthony D. Manzon
- Joseph Emmanuel V. Babas
- Neil Emmiel F. Manaloto
- James David L. Lumayno
- Allen Adrian A. Magluyan

## The documents are not in this repo

`docs/` is private and gitignored, so a fresh clone has no documents and the chatbot has nothing to answer from. Restore `docs/` from your own backup before running `ingest.py`, or add your own files.

The index (`chroma_db/`) is also left out. It doesn't need a backup, because `ingest.py` rebuilds it from `docs/`.

## Setup (Windows, PowerShell)

You need Python (tested with 3.14), [Ollama](https://ollama.com/download), and about 6 GB of free disk space for the models.

1. Clone the repo and open the folder. The exam version is on the `manzon` branch.

   ```powershell
   git clone https://github.com/JosephEmmanuelBabas/GPTBAI.git
   cd GPTBAI
   git checkout manzon
   ```

2. Create the virtual environment and install the packages.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

   If PowerShell blocks the activation script, run `Set-ExecutionPolicy -Scope Process RemoteSigned` and try again.

3. Start Ollama, then download the two models.

   ```powershell
   ollama pull llama3.1:8b
   ollama pull nomic-embed-text
   ```

4. Put your documents in `docs/`, then build the index.

   ```powershell
   python ingest.py
   ```

   Each file is listed with its chunk count. A file with 0 chunks has no readable text, which usually means it is a scan. The full exam document set is 116 files and gives 913 chunks.

## Run it

Ollama must be running, and the virtual environment must be active.

| Command | What it does |
|---|---|
| `python agent.py` | Chat in the terminal. The model decides when to search, and can search more than once. |
| `python rag.py` | Simpler version: one search per question, no memory of earlier questions. |
| `uvicorn api:app` | Web version. Open http://localhost:8000. |

## Changing the documents

`ingest.py` adds and updates files, but it does not remove files you deleted from `docs/`. After deleting or renaming anything, rebuild from scratch:

```powershell
Remove-Item -Recurse -Force chroma_db
python ingest.py
```

Supported types: `.pdf`, `.docx`, `.md`, `.txt`, `.sql`, `.csv`, `.xlsx`, `.xls`. Images and scanned pages are not read.

Remove passwords, keys and personal data before ingesting. The index stores the full text, and the chatbot can repeat it.

### File name prefixes

The chatbot cites file names, so the prefix shows where an answer came from.

| Prefix | Contents |
|---|---|
| `REF_` | Instruction sheets from the instructor |
| `A2_` to `A6_` | Our submissions for Activities 2 to 6. `G05` in a name means Group 5's project. |
| `MT_` | Midterm |
| `FB_` | Feedback from other groups, exported as CSV |
| `EX_` | Command output, transcribed from the screenshots in our reports |

## Code

| File | Purpose |
|---|---|
| `common.py` | Model names, embedding and search |
| `ingest.py` | Reads `docs/`, splits the text into chunks and indexes them |
| `tabular.py` | Reads CSV and Excel files |
| `agent.py` | Chatbot that uses search as a tool |
| `rag.py` | Single-search version |
| `api.py`, `gptbai.html` | Web server and chat page |
| `eval_retrieval.py` | Checks whether search finds the expected file. `test-questions.csv` still uses file names from an older document set, so update it before relying on the score. |

For the exam, the code had to match the course guide except for two lines: `CHAT_MODEL = "llama3.1:8b"` in `common.py`, and `.sql` added to `TEXT` in `ingest.py`.

## Troubleshooting

| Problem | Fix |
|---|---|
| Can't connect to Ollama | Start the Ollama app, then check with `ollama list`. |
| "Model not found" | Run the two `ollama pull` commands again. |
| It says it doesn't know, or finds nothing | Check that `docs/` has files and that `ingest.py` reported chunks. |
| It cites a file you deleted | Rebuild the index from scratch (see above). |
| A newer package version breaks something | Install the versions below. |

Tested with: ollama 0.6.5, chromadb 1.5.9, pypdf 7.3.1, python-docx 1.2.0, pandas 3.1.2, openpyxl 3.1.5, xlrd 2.0.2, fastapi 0.168.0, uvicorn 0.56.0.

## Limits

The chatbot sees only four passages per search, so it can miss details or mix up similar projects. Check important answers against the original document.
