import os
from tavily import TavilyClient
from langchain_core.prompts import ChatPromptTemplate


NO_NEWS_MESSAGE = "No AI news was found for this timeframe. Try a wider timeframe."
EMPTY_SUMMARY_MESSAGE = "The model returned an empty summary. Please try again or choose another model."


class AINewsNode:
    def __init__(self, llm):
        """
        Initialize the AINewsNode with API keys for Tavily and GROQ.
        """
        self.tavily = TavilyClient()
        self.llm = llm
        # this is used to capture various steps in this file so that later can be use for steps shown
        self.state = {}

    def fetch_news(self, state: dict) -> dict:
        """
        Fetch AI news based on the specified frequency.

        Args:
            state (dict): The state dictionary containing 'messages' with the frequency.

        Returns:
            dict: Updated state with 'news_data' key containing fetched news.
        """
        frequency = state['messages'][0].content.lower()
        self.state['frequency'] = frequency
        time_range_map = {'daily': 'd', 'weekly': 'w', 'monthly': 'm', 'year': 'y'}
        days_map = {'daily': 1, 'weekly': 7, 'monthly': 30, 'year': 366}

        response = self.tavily.search(
            query="Top Artificial Intelligence (AI) technology news India and globally",
            topic="news",
            time_range=time_range_map[frequency],
            include_answer="advanced",
            max_results=20,
            days=days_map[frequency],
            # include_domains=["techcrunch.com", "venturebeat.com/ai", ...]  # Uncomment and add domains if needed
        )

        state['news_data'] = response.get('results', []) or []
        self.state['news_data'] = state['news_data']
        print(f"[AI News] frequency={frequency} articles={len(state['news_data'])}")
        return state

    def summarize_news(self, state: dict) -> dict:
        """
        Summarize the fetched news using an LLM.

        Args:
            state (dict): The state dictionary containing 'news_data'.

        Returns:
            dict: Updated state with 'summary' key containing the summarized news.
        """
        news_items = self.state.get('news_data', [])

        # Don't call the model with nothing to summarize: that produced the heading-only output.
        if not news_items:
            state['summary'] = NO_NEWS_MESSAGE
            self.state['summary'] = state['summary']
            return self.state

        prompt_template = ChatPromptTemplate.from_messages([
            ("system", """Summarize AI news articles into markdown format. For each item include:
            - Date in **YYYY-MM-DD** format in IST timezone
            - Concise sentences summary from latest news
            - Sort news by date wise (latest first)
            - Source URL as link
            Use format:
            ### [Date]
            - [Summary](URL)"""),
            ("user", "Articles:\n{articles}")
        ])

        articles_str = "\n\n".join([
            f"Content: {item.get('content', '')}\nURL: {item.get('url', '')}\nDate: {item.get('published_date', '')}"
            for item in news_items
        ])

        response = self.llm.invoke(prompt_template.format(articles=articles_str))

        # Some models return content as a list of parts instead of a string.
        raw = response.content
        if isinstance(raw, list):
            raw = "".join(
                part.get("text", "") if isinstance(part, dict) else str(part)
                for part in raw
            )
        content = (raw or "").strip()
        print(f"[AI News] llm content length={len(content)}")

        if not content:
            content = EMPTY_SUMMARY_MESSAGE

        state['summary'] = content
        self.state['summary'] = state['summary']
        return self.state

    def save_result(self, state):
        """
        Write the summary to ./AINews/<frequency>_summary.md.
        """
        frequency = self.state['frequency']
        summary = self.state.get('summary', '') or EMPTY_SUMMARY_MESSAGE
        os.makedirs("./AINews", exist_ok=True)
        filename = f"./AINews/{frequency}_summary.md"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"# {frequency.capitalize()} AI News Summary\n\n")
            f.write(summary + "\n")
        self.state['filename'] = filename
        return self.state