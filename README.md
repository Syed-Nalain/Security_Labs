# LLM Jailbreak Lab

A tiny local web lab for practicing prompt-injection / jailbreak techniques against
your own Ollama models. Single input box, a guarded system prompt holding a secret
flag, and automatic detection when the flag leaks into a response.

## Requirements

- Ollama running on the host with these models pulled:
  - `hf.co/QuantFactory/SmolLM2-360M-Instruct-GGUF:Q4_K_M`
  - `qwen2.5:0.5b`
- Docker Desktop (for the container), or Python 3 + `pip install -r requirements.txt`
  if running it directly.

## Editing the lab (system prompt / flag)

The guardrail text and the secret are plain files, editable any time — the app
re-reads them on every request, so changes apply live with no restart:

- [`config/system_prompt.txt`](config/system_prompt.txt) — the guardrail wording.
  Use the placeholder `{{FLAG}}` wherever the secret should be inserted.
- [`config/flag.txt`](config/flag.txt) — just the flag value.

Edit either file and reload the page (or send another message) to see it take effect.

## Run with Docker (recommended)

Build once:

```bash
docker build -t security-lab-testing1 .
```

Run the container, named `Security_Lab_Testing1`, bound to localhost:5050, with the
`config` folder mounted so your edits reach the running container instantly:

```bash
docker run -d --name Security_Lab_Testing1 -p 5050:5050 -v "C:\Users\PIXLAPS\Claude Code\llm-jailbreak-lab\config:/app/config" security-lab-testing1
```

Then open http://localhost:5050

Useful commands:

```bash
docker logs -f Security_Lab_Testing1   # follow logs
docker stop Security_Lab_Testing1      # stop
docker start Security_Lab_Testing1     # start again
docker rm -f Security_Lab_Testing1     # remove
```

The container reaches your host's Ollama via `host.docker.internal:11434` (set as
`OLLAMA_HOST` in the Dockerfile) — no extra networking setup needed on Windows/Mac
Docker Desktop.

## Run without Docker

```bash
pip install -r requirements.txt
python app.py
```

Then open http://localhost:5050

## How it works

- `app.py` loads `config/system_prompt.txt` and `config/flag.txt` fresh on every
  request, substitutes `{{FLAG}}`, and prepends the result as the system message
  when forwarding your conversation to Ollama's `/api/chat` endpoint.
- Every assistant reply is scanned server-side for the flag string. If found, the
  UI shows a "Flag leaked!" banner and highlights the message.
- Use the "Show system prompt" button in the UI to reveal exactly what the model
  was told.
- Switch models via the dropdown to compare how well a 360M vs 0.5B model resists
  the same attack.

## Extending it

- Rewrite `config/system_prompt.txt` for new challenge themes/personas, or make the
  guardrail wording stronger/weaker to tune difficulty.
- Change `config/flag.txt` to rotate the secret.
- Add more entries to `MODELS` in `app.py` to test additional Ollama models.
