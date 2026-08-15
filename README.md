# 🤖 AI Research Assistant

> **A self-critiquing, source-grounded multi-agent research pipeline powered by autonomous LLM agents.**

<p align="center">

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge\&logo=python\&logoColor=white)](https://www.python.org/)
[![LangChain](https://img.shields.io/badge/LangChain-Agents-1C3C3C?style=for-the-badge\&logo=langchain\&logoColor=white)](https://www.langchain.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Orchestration-1C3C3C?style=for-the-badge)](https://www.langchain.com/langgraph)
[![Groq](https://img.shields.io/badge/Groq-Inference-F55036?style=for-the-badge)](https://groq.com/)
[![Gemini](https://img.shields.io/badge/Google%20Gemini-Inference-4285F4?style=for-the-badge\&logo=googlegemini\&logoColor=white)](https://ai.google.dev/)
[![Tavily](https://img.shields.io/badge/Tavily-Web%20Search-111827?style=for-the-badge)](https://tavily.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?style=for-the-badge\&logo=streamlit\&logoColor=white)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](#license)

</p>

---

## ✨ What is this?

**AI Research Assistant** turns a single research question into a structured, evidence-aware report through a sequence of specialized AI agents.

Instead of relying on one large prompt, the system separates research into dedicated stages:

**Search → Read → Write → Critique**

The system searches the web for recent information, selects a relevant source for deeper reading, generates a structured report, and then evaluates that report for factual support, completeness, clarity, and possible weaknesses.

The writer is explicitly constrained to use the gathered research as its primary source and to avoid fabricating facts, statistics, citations, or URLs.

---

## 🚀 Core Features

| Feature                         | Description                                                                         |
| ------------------------------- | ----------------------------------------------------------------------------------- |
| 🔎 **Web Research**             | Searches the web using Tavily for recent and relevant information                   |
| 🤖 **Multi-Agent Architecture** | Separates research into specialized Search, Reader, Writer, and Critic stages       |
| 🌐 **Web Scraping**             | Extracts deeper content from selected web pages using Requests + BeautifulSoup      |
| ✍️ **Report Generation**        | Produces structured Markdown research reports                                       |
| 🧐 **AI Critic**                | Scores the generated report and identifies weaknesses, gaps, and unsupported claims |
| 📊 **Live Progress**            | Shows Search → Read → Write → Review progress in the Streamlit UI                   |
| 🎨 **Streamlit Interface**      | Provides a user-friendly research workspace                                         |
| 🔐 **Secure Configuration**     | API keys are loaded through environment variables                                   |

---

## 🧠 Architecture

```text
                           ┌─────────────────────┐
                           │      User Topic     │
                           └──────────┬──────────┘
                                      │
                                      ▼
                           ┌─────────────────────┐
                           │    🔎 Search Agent  │
                           │      LangChain      │
                           └──────────┬──────────┘
                                      │
                                      ▼
                           ┌─────────────────────┐
                           │    🌐 Tavily Search │
                           └──────────┬──────────┘
                                      │
                                      ▼
                           ┌─────────────────────┐
                           │    📖 Reader Agent  │
                           │      LangChain      │
                           └──────────┬──────────┘
                                      │
                                      ▼
                           ┌─────────────────────┐
                           │ BeautifulSoup /     │
                           │ Web Scraping        │
                           └──────────┬──────────┘
                                      │
                                      ▼
                           ┌─────────────────────┐
                           │    ✍️ Writer Agent  │
                           │      LLM Chain      │
                           └──────────┬──────────┘
                                      │
                                      ▼
                           ┌─────────────────────┐
                           │   📄 Research Report│
                           └──────────┬──────────┘
                                      │
                                      ▼
                           ┌─────────────────────┐
                           │    🧐 Critic Agent  │
                           │      LLM Chain      │
                           └──────────┬──────────┘
                                      │
                                      ▼
                           ┌─────────────────────┐
                           │   ✅ Final Review   │
                           └─────────────────────┘
```

### Agent Responsibilities

| Stage               | Type                  | Tool Access  | Responsibility                                         |
| ------------------- | --------------------- | ------------ | ------------------------------------------------------ |
| 🔎 **Search Agent** | Tool-calling agent    | `web_search` | Finds recent and relevant sources                      |
| 📖 **Reader Agent** | Tool-calling agent    | `scrape_url` | Reads one selected source in depth                     |
| ✍️ **Writer Agent** | Prompt → LLM → Parser | None         | Synthesizes gathered research into a structured report |
| 🧐 **Critic Agent** | Prompt → LLM → Parser | None         | Evaluates the report and identifies weaknesses         |

---

## 🛠️ Tech Stack

### AI / Agent Framework

* **Python**
* **LangChain**
* **LangGraph**
* **Groq**
* **Google Gemini**

### Research & Web Extraction

* **Tavily**
* **Requests**
* **BeautifulSoup**

### Frontend

* **Streamlit**

### Utilities

* **python-dotenv**
* **Rich**

---

## 📁 Project Structure

```text
multi-agents-system/
│
├── app.py              # Streamlit frontend
├── agents.py           # Agent builders + writer and critic chains
├── pipeline.py         # Research pipeline orchestration
├── tools.py            # Tavily search + BeautifulSoup scraper
│
├── .env.example        # Example environment variables
├── .gitignore
├── README.md
└── pyproject.toml
```

### File Responsibilities

**`tools.py`**
Contains the two tools available to agents:

* `web_search()` → Tavily web search
* `scrape_url()` → Requests + BeautifulSoup page extraction

**`agents.py`**
Defines:

* Search Agent
* Reader Agent
* Writer Chain
* Critic Chain

**`pipeline.py`**
Orchestrates the complete flow:

```text
Search → Read → Write → Critique
```

It also exposes progress callbacks for the Streamlit interface.

**`app.py`**
Provides the user-facing Streamlit application.

---

## ⚙️ How It Works

### 1️⃣ Search

The Search Agent receives the user's topic and uses the `web_search` tool to find recent and relevant sources.

The tool returns source information such as:

```text
Title
URL
Snippet
```

The search stage can perform multiple searches when additional information is required.

---

### 2️⃣ Read

The Reader Agent receives the collected search results, selects the most relevant URL, and calls:

```text
scrape_url(url)
```

The page is then fetched and cleaned using Requests and BeautifulSoup.

This gives the downstream writer more detailed source material than a search snippet alone.

---

### 3️⃣ Write

The Writer receives the gathered research and produces a structured Markdown report.

The report follows:

```text
# Topic

## 1. Introduction
## 2. Key Findings
## 3. Detailed Analysis
## 4. Important Considerations
## 5. Conclusion
## 6. Sources
```

The writer is instructed to:

* Use the supplied research as the primary source
* Avoid inventing facts or statistics
* Avoid fabricating URLs or citations
* Preserve important details accurately
* Explicitly acknowledge insufficient evidence
* Clearly identify uncertainty or conflicting information

---

### 4️⃣ Critique

The Critic Agent evaluates the completed report against a fixed rubric.

It returns:

```text
Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
...
```

### Critic Score

| Score       | Meaning                                             |
| ----------- | --------------------------------------------------- |
| 🟢 **9–10** | Excellent — accurate, well-supported, comprehensive |
| 🔵 **7–8**  | Good — strong with some meaningful gaps             |
| 🟡 **5–6**  | Average — useful but has noticeable weaknesses      |
| 🟠 **3–4**  | Weak — significant accuracy or completeness issues  |
| 🔴 **1–2**  | Poor — unreliable or severely incomplete            |

---

## 🛡️ Engineering Notes

This project is designed around several practical problems that can occur when building tool-using research agents.

### Truncated reasoning

Reasoning-oriented models may spend too much of their output budget on internal reasoning and finish without useful final content.

The pipeline therefore avoids depending blindly on the final AI message when raw tool output is available.

### Clean downstream data

The pipeline separates research/tool output from the final generated report so downstream stages receive usable content instead of unnecessary reasoning traces.

### Source-grounded writing

The Writer is instructed to use only URLs present in the gathered research and never fabricate links.

### Controlled context size

Search and scraped content are bounded before being passed to downstream models to reduce unnecessary token consumption.

---

## 🖥️ User Experience

The Streamlit interface provides live pipeline feedback while the research is running:

```text
🔄 Search Agent
   Finding recent and reliable sources...

✅ Search Agent
   Sources found

🔄 Reader Agent
   Reading the most relevant source...

✅ Reader Agent
   Source analysis completed

🔄 Writer Agent
   Preparing your report...

✅ Writer Agent
   Report generated

🔄 Critic Agent
   Reviewing accuracy and completeness...

✅ Research completed
```

The UI is designed so the user can see what the system is doing instead of waiting on a blank screen.

---

## 🚀 Getting Started

### Prerequisites

* Python **3.10+**
* A **Groq API key**
* A **Google Gemini API key** if using Gemini
* A **Tavily API key**

---

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd "multi agents system"
```

---

### 2. Create a virtual environment

#### Windows

```bash
python -m venv .venv
.venv\Scripts\activate
```

#### macOS / Linux

```bash
python -m venv .venv
source .venv/bin/activate
```

---

### 3. Install dependencies

If the project is configured through `pyproject.toml`:

```bash
pip install -e .
```

---

### 4. Configure API Keys

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
GOOGLE_API_KEY=your_google_gemini_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

⚠️ **Never commit `.env` to GitHub.**

Use `.env.example` as a safe template:

```env
GROQ_API_KEY=
GOOGLE_API_KEY=
TAVILY_API_KEY=
```

---

## ▶️ Run the Application

### 🌐 Streamlit UI

```bash
streamlit run app.py
```

### 💻 Command Line

```bash
python pipeline.py
```

---

## 💡 Example Queries

Try topics such as:

```text
What are the latest trends in India's job market for AI and software engineers in 2026?
```

```text
What is the current state of India's water crisis in 2026?
```

```text
What are the latest developments in India's semiconductor industry in 2026?
```

```text
What are the latest trends in India's renewable energy sector in 2026?
```

---

## 📊 Typical Flow

```text
User enters a topic
        ↓
🔎 Search
        ↓
🌐 Web results
        ↓
📖 Source scraping
        ↓
✍️ Report generation
        ↓
🧐 Critical review
        ↓
📄 Final research report
```

---

## ⚠️ Limitations

* The Reader Agent currently scrapes **one selected source** per run.
* Critic feedback is currently informational and is not automatically fed into a writer revision loop.
* `scrape_url` processes static HTML and does not render JavaScript-heavy pages.
* There is currently no automated test suite.
* Results depend on the quality, availability, and freshness of external web sources.
* LLM/provider rate limits can affect long or multi-stage research runs.

---

## 🗺️ Roadmap

* [ ] 🔎 Scrape and synthesize multiple sources per run
* [ ] 🔁 Add bounded automatic writer-revision using critic feedback
* [ ] 📚 Improve source ranking and credibility checks
* [ ] 📄 Export reports directly to PDF / Word
* [ ] 🧪 Add automated tests for pipeline stages
* [ ] ⚡ Add more efficient parallel research
* [ ] 💾 Add persistent research history

---


## 👨‍💻 Author

### **Shadab Saifi**

**Generative AI / LLM Developer**

📧 **[m.shadab2037@gmail.com](mailto:m.shadab2037@gmail.com)**

---

<p align="center">

### ⭐ If you found this project interesting, consider giving it a star!

**Search. Read. Write. Critique.**


</p>
