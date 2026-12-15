## Agentic AI Chatbots

A Streamlit app that runs three LangGraph workflows on top of a Groq-hosted LLM: a basic chatbot, a chatbot that can search the web, and an AI news explorer that fetches, summarises and saves AI news.

### Features

- **Basic Chatbot**: a single-node LangGraph graph that sends the conversation to the LLM and returns the reply.
- **Chatbot With Web**: a LangGraph agent loop. The LLM can call a Tavily web-search tool, and the graph returns to the LLM until it produces a final answer.
- **AI News**: a three-step graph (`fetch_news` → `summarize_news` → `save_result`) that pulls AI news from Tavily for a Daily, Weekly or Monthly window, summarises it with the LLM, and writes a markdown file to `AINews/`.

### Project Structure

```
Agentic-ChatBot/
├── app.py                         # Entry point: calls load_langgraph_agenticai_app()
├── requirements.txt               # Python dependencies
├── AINews/                        # Generated news summaries (daily/weekly/monthly_summary.md)
└── src/langgraphagenticai/
    ├── main.py                    # Wires the UI, LLM, graph and result display together
    ├── LLMS/groqllm.py            # Builds the Groq chat model (ChatGroq)
    ├── graph/graph_builder.py     # Builds the LangGraph graph for the selected use case
    ├── nodes/
    │   ├── basic_chatbot_node.py      # Basic Chatbot node
    │   ├── chatbot_with_Tool_node.py  # LLM node with tools bound
    │   └── ai_news_node.py            # AI News: fetch, summarise, save
    ├── state/state.py             # Graph state: a list of messages
    ├── tools/search_tool.py       # Tavily search tool and ToolNode
    └── ui/
        ├── uiconfigfile.ini       # UI options: LLMs, use cases, Groq models, page title
        ├── uiconfigfile.py        # Reads uiconfigfile.ini
        └── streamlitui/
            ├── loadui.py          # Sidebar controls and API key inputs
            └── display_result.py  # Runs the graph and renders the output
```

### Prerequisites

- Python 3.10 or newer (the version is not pinned in the repo; this is an assumption)
- A [Groq API key](https://console.groq.com/keys)
- A [Tavily API key](https://app.tavily.com/home) for the *Chatbot With Web* and *AI News* use cases

### Installation

```bash
git clone https://github.com/trimurtikumar/Agentic-ChatBot.git
cd Agentic-ChatBot
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Running the App

Run the command from the repository root. The config file path in `uiconfigfile.py` is relative to the current directory.

```bash
streamlit run app.py
```

In the sidebar:

1. Select the LLM (Groq) and a model.
2. Paste your **Groq API key**.
3. Select a use case. For *Chatbot With Web* or *AI News*, paste your **Tavily API key**.
4. For *AI News*, choose a time frame and click **Fetch Latest AI News**.

API keys are entered in the sidebar and are not read from a `.env` file. The Tavily key is also exported to the `TAVILY_API_KEY` environment variable for the current process.

### How It Works

1. `app.py` calls `load_langgraph_agenticai_app()` in `main.py`.
2. `LoadStreamlitUI` draws the sidebar and returns the user's choices (LLM, model, API keys, use case).
3. `GroqLLM` creates a `ChatGroq` model with the chosen model name and API key.
4. `GraphBuilder.setup_graph(use_case)` builds and compiles the graph for the chosen use case.
5. `DisplayResultStreamlit` runs the graph and renders the output in the chat or on the page.

The graph state (`State`) holds one list of messages, and LangGraph's `add_messages` reducer appends new messages to it.

#### Basic Chatbot

`START → chatbot → END`. The `chatbot` node calls the LLM with the message history.

#### Chatbot With Web

`START → chatbot → (tools_condition) → tools → chatbot …`. The `chatbot` node is the LLM with the Tavily search tool bound (`bind_tools`). If the model requests a tool call, the `tools` node runs it and returns the result to the LLM. Search is limited to 2 results per call.

#### AI News

`fetch_news → summarize_news → save_result → END`

- **fetch_news** searches Tavily for "Top Artificial Intelligence (AI) technology news India and globally". It covers the last 1, 7 or 30 days for Daily, Weekly or Monthly, and asks for up to 20 results.
- **summarize_news** asks the LLM to produce markdown, grouped by date (newest first), with a source link for each item.
- **save_result** writes the summary to `AINews/<frequency>_summary.md`. The UI then reads that file and displays it.

### Changing the Options

Edit `src/langgraphagenticai/ui/uiconfigfile.ini` to change the page title, LLM list, use cases, or Groq models:

```ini
[DEFAULT]
PAGE_TITLE = LangGraph: Build Stateful Agentic AI graph
LLM_OPTIONS = Groq
USECASE_OPTIONS = Basic Chatbot, Chatbot With Web, AI News
GROQ_MODEL_OPTIONS = llama3-8b-8192, llama3-70b-8192, gemma2-9b-it
```

Items are separated by `, `. A new use case also needs a branch in `GraphBuilder.setup_graph` and a branch in `DisplayResultStreamlit.display_result_on_ui`.
