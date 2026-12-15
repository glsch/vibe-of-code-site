The practical session of the workshop "Vibe of Code: Digital Humanities in the Age of LLM Coding", Vienna,  Wednesday
16 December 2026, from 8:45.

## Context
<figure class="photo" markdown="span">
  [![A page of a Latin manuscript, with a face drawn in the initial Q](assets/images/latin-2316-fol-87r.jpg){ width="411" height="600" }](assets/images/latin-2316-fol-87r-large.jpg)
  <figcaption>Paris, Bibliothèque nationale de France, latin 2316, fol. 87r. The face in the initial Q is the one at the top of this page. Source <a href="https://gallica.bnf.fr/">gallica.bnf.fr</a> / BnF.</figcaption>
</figure>

The presentations at the workshop highlighted two major topics:

  1. AI-assisted coding *vs.* the quality and maintainability of the research tools it produces;
  2. reproducibility and verifiability in scholarly infrastructures built or powered by AI.

Both issues kept reappearing in many of the talks, and two keynote lectures focused on them specifically: Martin Roček's "Prompted, Not Designed! The App Nobody Can Maintain?" on
maintainability, and David Wrisley's "Verifiable? Reproducible? Humanistic?" on verifiability and reproducibility.

The practical session echoes these themes and subjects vanilla coding with AI to a stress test by modeling situations that are common
to development of scholarly digital tools.

## Task
<p class="task" markdown>Build a web application that would allow an *experienced researcher*, one who cares about the *reproducibility* and *verifiability* of digital tools as well as their *sustainability*, to discover something they are *not necessarily looking for* while *browsing* and *searching* the dataset.</p>

## Workflow

**Two teams.** The participants are split into two teams, each with at least one frontier coding agent.

**A package of data and a strict time limit.** Both teams get the same package of data and a few hours to solve the task formulated above. Teams work
in repositories created from the template available in the [starter](starter.md). The link to get the data will be shared shortly before the workshop.

**Project swap.** Having built their apps, the teams *swap* projects and have to implement something new and usable in the other team's application. The teams should therefore design their applications to stay
  reasonably open to future needs, as in the case of real academic use, where many scientific apps struggle to do so. Each team will have only a short time to implement a new feature and adapt to new
  conditions, with only the other team's code available, and possibly its development documentation, if any.

**Discussion and reflection.** Both teams and the organisers then discuss the apps: whether they solve the task and, more generally, whether they meet the requirements usually set
  for scholarly web applications. A questionnaire on whether the apps follow good practice is the starting point for this discussion, not the basis for a formal evaluation of the
  work.

## A running app

One broad rule defines how the app is deployed and launched:

- no specific stack or framework is required;
- project is developed in a repository created from the [starter](starter.md);
- both a container and a static site are acceptable;
- the main features—the ones that make the app solve the task—must also work offline: some other things may be unavailable, but not the features that allow the
  required interaction with the data;
- the app can be deployed and launched from a fresh clone of the team's repository with one command, `./run.sh` that is already defined in the [starter](starter.md) template. Custom building logic can be put in `start.sh`.

## Practical information
### Repository from the template

Each team develops its application in a repository created from the template on the [starter](starter.md) page.

### OpenRouter

Each team brings at least one coding agent. In addition, the organisers provide each team with an OpenRouter API key
with a hard spending limit of $100, sent privately to the team on request. For more information, see
[OpenRouter](openrouter.md).

**Keep the key within your team.** Don't commit it or post it anywhere: whoever has the key can spend the team's
budget. Keep it in an environment variable, as below.

OpenRouter's API is compatible with OpenAI's, so OpenAI's Python client works with it (`pip install openai`):

```python
import os
from openai import OpenAI

client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"])
response = client.chat.completions.create(
    model="openai/gpt-4o-mini",
    messages=[{"role": "user", "content": "Expand the abbreviations: Explicit liber primus. Deo gracias."}],
)
print(response.choices[0].message.content)
```

The model's name is the one [OpenRouter's list of models](https://openrouter.ai/models) gives, e.g.
`openai/gpt-4o-mini` or `anthropic/claude-sonnet-4.5`; the list also says which models take images, and what each
costs. A model that takes images takes a page too, as a `data:` URL or a link.

### GPU
We encourage participants to check whether they can use computational capacities of their institutions.
However, if this is not possible, we can arrange, for each team and for the time of the workshop only, an access to a Runpod container with
an NVIDIA RTX PRO 6000 96 GB or a comparable GPU.

- **Requesting GPU** can be done on the first day of the workshop. Only one container per team can be created.
All the team members willing to access the container should send their **public** SSH keys to [gleb.schmidt@ru.nl](mailto:gleb.schmidt@ru.nl).
- **All containers will be deleted right after the workshop**, all unsaved code or data will be irrecoverably deleted.

For how to create a key, connect to the container, use your IDE for remote development, and troubleshooting, see **[GPU pods](gpu-pod.md)**.
