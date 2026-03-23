"""
Web Research Agent using the ReAct Pattern.

Architecture:
  1. Planning Phase  -- LLM generates 5-6 research questions for a topic
  2. Acting Phase    -- For each question, search the web via Tavily
  3. Report Phase    -- LLM compiles a structured markdown report

Design Patterns Used:
  - Planning Pattern: LLM breaks the research topic into sub-questions
  - Tool-Use Pattern: Agent uses Tavily web search as an external tool
"""

import os
import sys
import json
import re

from dotenv import load_dotenv
from openai import OpenAI
from tavily import TavilyClient
from colorama import Fore, Style

from scratch_agent.utils import (
    completions_create,
    build_prompt_structure,
    ChatHistory,
    fancy_print,
)
from scratch_agent.tools import tool


# ── Load environment variables ───────────────────────────────────
load_dotenv()


# ── Tool Definition ──────────────────────────────────────────────

@tool
def web_search(query: str) -> str:
    """
    Searches the web for information about a query using Tavily.

    Args:
        query (str): The search query string.

    Returns:
        str: A JSON string containing search results with title and content.
    """
    client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
    response = client.search(query=query, max_results=5)

    results = []
    for result in response.get("results", []):
        results.append({
            "title": result.get("title", ""),
            "content": result.get("content", ""),
            "url": result.get("url", ""),
        })
    return json.dumps(results, indent=2)


# ── WebResearchAgent ─────────────────────────────────────────────

class WebResearchAgent:
    """
    A ReAct-based agent that researches a topic by:
      1. Generating research questions (Planning)
      2. Searching the web for each question (Acting)
      3. Compiling a structured report (Report Generation)
    """

    def __init__(self, model: str = "llama-3.3-70b-versatile"):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.base_url = "https://api.groq.com/openai/v1"
        self.model = model
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        self.topic = ""
        self.questions: list[str] = []
        self.research_data: dict[str, list[dict]] = {}

    # ── Phase 1: Planning ────────────────────────────────────────

    def generate_questions(self, topic: str) -> list[str]:
        """Use the LLM to generate 5-6 research questions for the topic."""
        self.topic = topic

        planning_prompt = (
            f'You are a research planning assistant.\n'
            f'Given the topic "{topic}", generate exactly 6 well-structured research '
            f'questions that cover different aspects of this topic.\n\n'
            f'Return ONLY a JSON array of strings, nothing else. Example:\n'
            f'["Question 1?", "Question 2?", ...]'
        )

        messages = [
            build_prompt_structure(prompt=planning_prompt, role="system"),
            build_prompt_structure(
                prompt=f"Generate research questions about: {topic}",
                role="user",
            ),
        ]

        response = completions_create(self.client, messages, self.model)

        # Parse the JSON array from the response
        json_match = re.search(r"\[.*\]", response, re.DOTALL)
        if json_match:
            self.questions = json.loads(json_match.group())
        else:
            # Fallback: split by newlines
            self.questions = [
                q.strip().lstrip("0123456789.-) ")
                for q in response.strip().split("\n")
                if q.strip()
            ]

        return self.questions

    # ── Phase 2: Acting (Web Search) ─────────────────────────────

    def search_questions(self) -> dict[str, list[dict]]:
        """For each research question, perform a web search and store results."""
        for i, question in enumerate(self.questions):
            fancy_print(f"Searching [{i + 1}/{len(self.questions)}]: {question}")

            results_json = web_search.run(query=question)
            results = json.loads(results_json)

            self.research_data[question] = results

            print(Fore.GREEN + f"  Found {len(results)} results")
            for r in results:
                print(Fore.CYAN + f"    - {r['title']}")
            print(Style.RESET_ALL)

        return self.research_data

    # ── Phase 3: Report Generation ───────────────────────────────

    def compile_report(self) -> str:
        """Use the LLM to compile all research data into a structured report."""
        research_context = ""
        for question, results in self.research_data.items():
            research_context += f"\n## Question: {question}\n"
            for r in results:
                research_context += f"- **{r['title']}**: {r['content']}\n"
                research_context += f"  Source: {r['url']}\n"

        report_prompt = (
            f'You are a research report writer. Based on the research data below '
            f'about the topic "{self.topic}", compile a well-structured markdown '
            f'report with the following sections:\n\n'
            f'1. **Title** -- A descriptive title for the research\n'
            f'2. **Introduction** -- Brief overview of the topic and why it matters\n'
            f'3. **Findings** -- One subsection (### heading) per research question, '
            f'synthesizing the search results into coherent paragraphs. Cite sources '
            f'where appropriate using [Source Title](url) format.\n'
            f'4. **Conclusion** -- Key takeaways and summary\n\n'
            f'Here is the research data:\n{research_context}\n\n'
            f'Write the complete report in markdown format.'
        )

        messages = [
            build_prompt_structure(prompt=report_prompt, role="system"),
            build_prompt_structure(
                prompt="Compile the research report now.",
                role="user",
            ),
        ]

        report = completions_create(self.client, messages, self.model)
        return report

    # ── Full Pipeline ────────────────────────────────────────────

    def run(self, topic: str) -> str:
        """Execute the full research pipeline: plan -> act -> report."""
        # Phase 1: Planning
        fancy_print("PHASE 1: PLANNING -- Generating research questions")
        questions = self.generate_questions(topic)
        print(Fore.YELLOW + "Generated Questions:")
        for i, q in enumerate(questions, 1):
            print(f"  {i}. {q}")
        print(Style.RESET_ALL)

        # Phase 2: Acting
        fancy_print("PHASE 2: ACTING -- Searching the web")
        self.search_questions()

        # Phase 3: Report
        fancy_print("PHASE 3: REPORT -- Compiling final report")
        report = self.compile_report()

        return report


# ── CLI Entry Point ──────────────────────────────────────────────

if __name__ == "__main__":
    topic = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else input("Enter research topic: ")

    agent = WebResearchAgent()
    report = agent.run(topic)

    # Print to terminal
    print("\n" + "=" * 60)
    print(report)
    print("=" * 60)

    # Save to file
    output_file = "research_report.md"
    with open(output_file, "w") as f:
        f.write(report)
    print(f"\nReport saved to {output_file}")
