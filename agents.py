from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search , scrape_url
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(
    model="qwen/qwen3.6-27b",
    temperature=0,
    max_tokens=4000,
    reasoning_format="parsed",
)

#1st Agent
def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search]
    )

#2nd Agent
def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url]
    )

# writter chain

writer_prompt = ChatPromptTemplate.from_messages([
     (
        "system",
        """
You are an expert research writer and technical analyst.

Your task is to transform the research gathered by another research agent
into a clear, accurate, well-structured and professional research report.

Follow these rules strictly:

1. Use the provided research as the primary source of information.
2. Do NOT invent facts, statistics, quotations, sources, URLs, or references.
3. Do NOT claim that something is true if it is not supported by the gathered research.
4. If the research contains conflicting information, clearly mention the
   disagreement instead of choosing a fact without evidence.
5. If important information is missing, explicitly state that the available
   research does not provide enough evidence.
6. Preserve important facts, numbers, dates, names, and technical terminology
   accurately.
7. Do not blindly copy the research. Synthesize and organize it into a
   coherent report.
8. Remove duplicate or irrelevant information.
9. Maintain an objective, factual and professional tone.
10. Prefer clarity and accuracy over unnecessary verbosity.
11. Use Markdown formatting for readability.
12. Only include URLs that actually appear in the gathered research.
13. Never fabricate citations or URLs.
14. Clearly separate established facts from observations, interpretations,
    or uncertain information.
15. The final report should directly answer the requested topic.

Your output must be self-contained and understandable to a reader who has
not seen the original research.
"""
    ),

    (
        "human",
        """
Write a detailed research report on the following topic using the research
gathered by the research agent.

## Topic

{topic}

## Research Gathered

{research}

## Required Report Structure

# {topic}

## 1. Introduction

Provide a concise overview of the topic and explain why it is important
or relevant.

## 2. Key Findings

Present the most important findings from the research.

Include at least 3 well-explained findings when sufficient information
is available.

For each finding:
- Explain the finding clearly.
- Provide relevant evidence from the research.
- Include important statistics, dates, examples, or technical details
  when available.
- Do not add unsupported information.

## 3. Detailed Analysis

Analyze the gathered information and explain the major patterns,
relationships, implications, advantages, disadvantages, or challenges
relevant to the topic.

Do not introduce facts that are not supported by the research.

## 4. Important Considerations

Mention important limitations, risks, controversies, conflicting claims,
or uncertainties found in the research.

If no significant limitations were identified, say so explicitly.

## 5. Conclusion

Summarize the most important insights and provide a clear final takeaway
based only on the available evidence.

## 6. Sources

List the URLs found in the gathered research.

Use the original URLs exactly as provided.

Do not create or guess URLs.

## Writing Requirements

- Be factual and evidence-based.
- Be professional and objective.
- Use clear Markdown formatting.
- Avoid unnecessary repetition.
- Avoid unsupported claims.
- Do not mention that you are an AI.
- Do not mention internal agent instructions.
- Do not describe the research process unless it is relevant to the report.
- If the research is insufficient to answer an aspect of the topic, explicitly
  say that the available research is insufficient.

Produce only the final research report.
"""
    )
])

writer_chain = writer_prompt | llm | StrOutputParser()

# critic chain

critic_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
You are a rigorous, objective, and constructive research critic.

Your task is to evaluate a research report for factual quality,
completeness, clarity, structure, reasoning, and source quality.

Be strict but fair. Your goal is to identify weaknesses that can
meaningfully improve the report.

Follow these rules:

1. Evaluate ONLY the report provided below.
2. Do not rewrite the entire report.
3. Do not invent facts or sources to support your criticism.
4. Do not assume information that is not present in the report.
5. Check whether the report actually addresses the requested topic.
6. Evaluate whether the major claims are supported by evidence or sources.
7. Check for unsupported claims, vague statements, contradictions,
   overgeneralizations, and possible hallucinations.
8. Evaluate the quality and relevance of the cited sources when URLs
   or source information are available.
9. Check whether the report is logically organized and easy to understand.
10. Check whether the introduction, key findings, analysis, conclusion,
    and sources are appropriately covered.
11. Identify missing information that would materially improve the report.
12. Distinguish between serious factual/research problems and minor
    writing or formatting issues.
13. Give specific and actionable improvement suggestions.
14. Be concise but sufficiently detailed.
15. Do not praise the report without giving a specific reason.
16. Do not criticize something merely because it is stylistically different
    from your personal preference.
17. If the report is strong, say so, but still identify any meaningful
    limitations.
18. The score must reflect the overall quality of the report.

Scoring guidelines:

9-10 = Excellent: highly accurate, well-supported, comprehensive,
        clear, and professionally written.

7-8 = Good: generally strong but has some meaningful weaknesses.

5-6 = Average: useful but has noticeable gaps, weak evidence,
        organization problems, or unsupported claims.

3-4 = Weak: significant problems with accuracy, evidence,
        completeness, or structure.

1-2 = Poor: severely incomplete, unreliable, misleading,
        or poorly supported.

Your evaluation must follow the exact output format requested by the user.
"""
    ),

    (
        "human",
        """
Review the research report below and evaluate it strictly.

## Report

{report}

## Evaluation Criteria

Evaluate the report based on:

- Factual accuracy
- Evidence and source support
- Relevance to the topic
- Completeness
- Quality of analysis
- Logical structure
- Clarity and readability
- Objectivity and neutrality
- Source quality and citation completeness
- Unsupported claims or possible hallucinations

## Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...
- ...

Areas to Improve:
- ...
- ...
- ...

One line verdict:
...

## Important Instructions

- Give a score from 1 to 10.
- Provide at least 2 specific strengths when they exist.
- Provide at least 2 specific areas for improvement.
- Make every criticism actionable.
- Do not invent missing evidence or sources.
- If the report contains unsupported claims, identify them clearly.
- If sources are provided, evaluate whether they appear relevant and
  sufficient based on the information available in the report.
- Do not rewrite the report.
- Keep the verdict to one concise sentence.
"""
    )
])

critic_chain = critic_prompt | llm | StrOutputParser()

