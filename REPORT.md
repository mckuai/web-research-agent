# Web Research Agent -- ReAct Pattern Implementation Report

## 1. How the LLM is Used for Reasoning

The agent uses Groq's `llama-3.3-70b-versatile` model (accessed via the OpenAI-compatible API) in two key reasoning steps:

- **Planning**: The LLM receives a system prompt instructing it to generate exactly 6 well-structured research questions about the user's topic. This is the "Thought" step in the ReAct pattern -- the agent reasons about what sub-questions to investigate before taking any action.

- **Synthesis**: After all web searches are complete, the LLM receives the full collection of search results and produces a structured markdown report. This is the final reasoning step where the agent consolidates observations into a coherent output.

## 2. How the Reasoning Step Works

The agent follows a simplified ReAct (Reasoning + Acting) loop structured as a three-phase pipeline:

```
Thought  →  Action  →  Observation  →  Final Thought
  │            │            │               │
  │            │            │               └─ LLM synthesizes report
  │            │            └─ Search results stored per question
  │            └─ Tavily web_search tool called for each question
  └─ LLM generates 6 research questions (planning)
```

This matches the assignment's architecture diagram:

```
start → questions generation → web search → final report
```

### ReAct Pattern Details

1. **Thought (Planning Phase)**: The LLM decomposes the research topic into sub-questions. It returns a JSON array of questions, which are parsed and stored.

2. **Action (Acting Phase)**: For each question, the `web_search` tool (decorated with `@tool` from the course's tool pattern) calls the Tavily API and returns structured results with title, content, and URL.

3. **Observation**: Search results are stored in `self.research_data` -- a dictionary mapping each question to its list of results.

4. **Response (Report Phase)**: The LLM receives all observations as context and compiles a structured report with introduction, per-question findings with citations, and a conclusion.

## 3. Code Flow

```
web_research_agent.py
│
├── WebResearchAgent.__init__()
│   └── Sets up Groq client via OpenAI(api_key, base_url)
│
├── WebResearchAgent.run(topic)
│   │
│   ├── Phase 1: generate_questions(topic)
│   │   ├── Builds a planning system prompt
│   │   ├── Calls completions_create() → LLM generates questions
│   │   └── Parses JSON array of 6 questions
│   │
│   ├── Phase 2: search_questions()
│   │   ├── Iterates over each question
│   │   ├── Calls web_search.run(query=question) → Tavily API
│   │   └── Stores results in self.research_data
│   │
│   └── Phase 3: compile_report()
│       ├── Builds research context from all collected data
│       ├── Calls completions_create() → LLM writes report
│       └── Returns structured markdown report
│
└── CLI: saves report to research_report.md
```

### Supporting Library: `scratch_agent/`

The `scratch_agent/` package is ported directly from the course notebooks:

| Module | Key Components |
|--------|---------------|
| `utils.py` | `completions_create()`, `build_prompt_structure()`, `ChatHistory`, `extract_tag_content()`, `fancy_print()` |
| `tools.py` | `get_fn_signature()`, `validate_arguments()`, `Tool` class, `@tool` decorator |
| `react.py` | `ReactAgent` class with full ReAct loop (available for more complex agent interactions) |

## 4. Design Patterns

### Planning Pattern
The LLM is used to decompose a high-level topic into specific research questions before any action is taken. This ensures comprehensive coverage of the topic and follows the planning pattern from the course's "Planning Pattern" notebook.

### Tool-Use Pattern
The `web_search` function is wrapped with the `@tool` decorator (from the course's "Tool Use Pattern" notebook), creating a `Tool` object with:
- Automatically generated function signature (name, description, parameter types)
- A `.run()` method for execution
- JSON-serializable signature for inclusion in LLM prompts

This follows the exact same pattern used in the Hacker News ChatBot project from the course.

## 5. Architecture Diagram

```
        ┌───────┐
        │ start │
        └───┬───┘
            │
            ▼
┌─────────────────────┐
│ questions generation │  ← LLM (Planning Pattern)
└──────────┬──────────┘
           │
           ▼
     ┌───────────┐
     │ web search │  ← Tavily API (Tool-Use Pattern)
     └─────┬─────┘
           │
           ▼
    ┌──────────────┐
    │ final report │  ← LLM (Synthesis)
    └──────────────┘
```

## 6. How to Run

```bash
# Set your API keys in .env
# GROQ_API_KEY=gsk_...
# TAVILY_API_KEY=tvly-...

# Run with a topic
uv run web_research_agent.py "Climate Change"

# Or run interactively (will prompt for topic)
uv run web_research_agent.py
```

The agent will:
1. Print the generated research questions
2. Show search progress for each question
3. Display the final compiled report
4. Save the report to `research_report.md`
