# Web Research Agent from Scratch

A research agent that takes any topic, generates questions about it, searches the web, and compiles a structured report. Built as the final assignment for Analytics Vidhya's **Agentic AI Pioneer Program** (specifically the "Building AI Agents from Scratch" course).

## What this does

I give the agent a topic (like "Climate Change") and it runs a three-phase pipeline:

1. **Planning** - The LLM generates 6 research questions that cover different angles of the topic
2. **Acting** - For each question, the agent searches the web using Tavily and collects the results
3. **Report** - The LLM takes all the collected data and writes a structured markdown report with citations

The whole thing follows the ReAct (Reasoning + Acting) pattern, which was the core concept of this course. The agent reasons about what to investigate before taking any action, then synthesizes what it found.

## What I learned

The course walks through four agentic design patterns before the final project:

- **Tool Use Pattern** - How to expose Python functions to an LLM through JSON signatures and a `@tool` decorator
- **Planning Pattern** - The ReAct loop (Thought, Action, Observation) where the LLM decides what to do step by step
- **Reflection Pattern** - Generation and critique cycles for iterative improvement
- **Multi-Agent Pattern** - Coordinating multiple specialized agents on a single task

For the assignment, I used the Planning and Tool Use patterns together. The `scratch_agent/` library is ported directly from the course notebooks, adapted to work locally with Groq instead of OpenAI on Google Colab.

## Tech stack

- **Groq** (llama-3.3-70b-versatile) as the LLM, accessed through the OpenAI-compatible API
- **Tavily** for web search
- **OpenAI Python SDK** as the client interface (works with Groq's API)
- **colorama** for terminal output formatting
- **python-dotenv** for environment variable management

## Project structure

```
.
├── Web_Research_Agent.ipynb    # Main notebook (run this)
├── web_research_agent.py       # Standalone script version
├── scratch_agent/              # Library ported from course notebooks
│   ├── utils.py                # ChatHistory, completions helper, tag extraction
│   ├── tools.py                # Tool class, @tool decorator, argument validation
│   └── react.py                # ReactAgent with the full ReAct loop
├── REPORT.md                   # Write-up explaining the reasoning and code flow
├── pyproject.toml              # Project config and dependencies (managed by uv)
├── uv.lock                     # Locked dependencies
├── .env.example                # Required API keys template
├── .python-version             # Python version pin
└── resources/                  # Course notebooks and assignment PDF
```

## Setup

You need [uv](https://docs.astral.sh/uv/) installed.

```bash
# Clone the repo
git clone <repo-url>
cd building-ai-agents-from-scratch

# Install dependencies
uv sync

# Set up your API keys
cp .env.example .env
# Then fill in your keys in .env
```

You'll need API keys for:
- [Groq](https://console.groq.com/) (free tier works fine)
- [Tavily](https://tavily.com/) (free tier gives 1,000 searches/month)

## Running

### Notebook (recommended)

```bash
uv run jupyter notebook Web_Research_Agent.ipynb
```

Open the notebook and run the cells. The output shows each phase as it happens, and the final report renders as formatted markdown.

### Script

```bash
uv run web_research_agent.py "Climate Change"
```

The report gets printed to the terminal and saved to `research_report.md`.
