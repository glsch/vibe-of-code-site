# OpenRouter

[OpenRouter](https://openrouter.ai) gives access to many language models, commercial and open, through one API.
Each team gets **an API key of its own, with a limit of $100,** for the practical session: for your app's calls to a
language model, and for a coding agent if your team has none (below). The organisers send it to the team privately.
Once the $100 are spent, the key stops working.

**Keep the key to your team.** Put it in `.env`, which git ignores, and name it without its value in `.env.example`.
Never commit it, paste it into a notebook you share, or post it anywhere: whoever has the key spends your team's
budget. At the swap, the other team uses its own key with your app.

## In your app

OpenRouter's API is compatible with OpenAI's, so OpenAI's Python client works with it (`pip install openai`):

```python
import os
from openai import OpenAI

client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])
response = client.chat.completions.create(
    model="~google/gemini-flash-latest",
    messages=[{"role": "user", "content": "What is serendipity? One sentence."}],
)
print(response.choices[0].message.content)
```

The model's name is the one [OpenRouter's list of models](https://openrouter.ai/models) gives; the list also says
what each model costs, and what it accepts. Your app has to work offline, so its calls to a model are
optional: it does its main work without them.

## Programming without an agent of your own

If nobody in your team has a coding agent yet, the team's key can drive one. Two that work with OpenRouter, in a
terminal, in your project's folder:

**Claude Code.** Install it (on Windows PowerShell: `irm https://claude.ai/install.ps1 | iex`):

```
curl -fsSL https://claude.ai/install.sh | bash
```

Then point it at OpenRouter in the terminal you start it from, with your team's key in place of `sk-or-v1-…`, and
start it:

```
export OPENROUTER_API_KEY="sk-or-v1-…"
export ANTHROPIC_BASE_URL="https://openrouter.ai/api"
export ANTHROPIC_AUTH_TOKEN="$OPENROUTER_API_KEY"
export ANTHROPIC_API_KEY=""
claude
```

`ANTHROPIC_API_KEY` has to be empty, and these lines don't go into the project's `.env`. Inside Claude Code, `/status`
shows `https://openrouter.ai/api` as the base URL, and `/model` chooses the model. If you were logged in to Claude
Code with an Anthropic account before, run `/logout` first. More in
[OpenRouter's guide](https://openrouter.ai/docs/guides/coding-agents/claude-code-integration).

**OpenCode,** open source:

```
curl -fsSL https://opencode.ai/install | bash
opencode
```

Inside it, `/connect`, choose OpenRouter and paste the key; `/models` chooses the model. More in
[OpenRouter's guide](https://openrouter.ai/docs/cookbook/coding-agents/opencode-integration).

**Mind the budget.** An agent spends much faster than an app: it sends large parts of your project with every
request. Prefer a mid-sized model to the largest one, start a new session for a new task, and check what is left.

## What is left of the $100

```
curl -s https://openrouter.ai/api/v1/key -H "Authorization: Bearer $OPENROUTER_API_KEY"
```

In the answer, `usage` is what the key has spent, in dollars, and `limit_remaining` what is left.
