# Video guides

Turns a folder of saved how-to videos into searchable, step-by-step guides, on an Apple Silicon Mac.

## Set up once

```bash
brew install ffmpeg uv
uv venv --python 3.12
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python vidrepo.py setup      # downloads the speech and text-matching models
export LLM_URL=http://localhost:1234/v1 LLM_MODEL=your-model-name
```

## Run

| Mode | LLM | Internet | Result |
|---|---|---|---|
| `offline-llm` | local | blocked | Written guides with steps and sources |
| `offline-basic` | none | blocked | Topics with key excerpts |
| `online-llm` | local | Camofox | Written guides plus updates and gotchas from the web |

```bash
.venv/bin/python vidrepo.py run --mode offline-llm ./videos   # new videos
.venv/bin/python vidrepo.py run --mode offline-basic          # reuse saved text
.venv/bin/python vidrepo.py enrich                            # refresh web notes only
open repo/viewer.html
```

To have a local model run it, fill in the settings in `PROMPT.md` and paste it into your harness.

"Blocked" means Python refuses connections beyond your own network. It isn't a system firewall.

## Online mode

Start Camofox first. By default it listens on every network interface and sends crash reports, so turn both off:

```bash
CAMOFOX_BIND_HOST=127.0.0.1 CAMOFOX_CRASH_REPORT_ENABLED=false npx @askjo/camofox-browser
```

Guide titles go to the search engine. Transcripts and videos stay on your Mac.
Optional settings: `CAMOFOX_URL`, `CAMOFOX_ACCESS_KEY`, `SEARCH_URL`.

## MCP server

`mcp_server.py` gives an AI app read-only access to the library. It can't start a run or change anything.

Claude Code:

```bash
claude mcp add vidrepo -- "$PWD/.venv/bin/python" "$PWD/mcp_server.py"
```

LM Studio and others that use `mcp.json` (use full paths):

```json
{"mcpServers": {"vidrepo": {
  "command": "/full/path/.venv/bin/python",
  "args": ["/full/path/mcp_server.py"]}}}
```

Tools: `vidrepo_status`, `vidrepo_list_guides`, `vidrepo_get_guide`, `vidrepo_search`, `vidrepo_get_transcript`.
