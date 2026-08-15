from agents import build_search_agent , build_reader_agent , writer_chain , critic_chain
from rich import print

def run_research_pipeline(topic : str, progress_callback=None) -> dict:

    state = {
        "topic": topic,
        "search_result": "",
        "scraped_content": "",
        "report": "",
        "feedback": "",
    }

    def update(stage: str, message: str, status: str = "running"):
        """Send progress information to the UI."""

        if progress_callback:
            progress_callback(
                {
                    "stage": stage,
                    "message": message,
                    "status": status,
                }
            )


    # ========================================================
    # STEP 1 — SEARCH
    # ========================================================

    update(
        "search",
        "Search Agent is searching the web...",
        "running",
    )

    # print("\n")
    # print("="*50)
    # print("step 1 search agent is working ......")
    # print("="*50)

    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        "messages" : [("user", f"Find recent, reliable and detailed information about : {topic}")]
    })


    # print(search_result)


    state["search_result"] = search_result["messages"][-2].content

    # print("\n search result ", state["search_result"])

    update(
        "search",
        "Search Agent completed successfully.",
        "complete",
    )

    # ========================================================
    # STEP 2 — READER
    # ========================================================

    update(
        "reader",
        "Reader Agent is selecting and scraping a relevant source...",
        "running",
    )

    # print("\n")
    # print("="*50)
    # print("step 2 Reader agent is scraping Top resources ......")
    # print("="*50)

    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        "messages" : [("user",
                        f"Based on the following search results about : '{topic}', "
                        f"Pick the most relevant URL and scrape it for deeper content\n\n"
                        f"Search Results:\n{state['search_result']}"
                       )]
    })

    state["scraped_content"] = reader_result["messages"][-1].content

    # print("\n Scraped Content \n", state["scraped_content"])

    update(
        "reader",
        "Reader Agent completed successfully.",
        "complete",
    )


    # ========================================================
    # STEP 3 — WRITER
    # ========================================================

    update(
        "writer",
        "Research Writer is synthesizing the final report...",
        "running",
    )

    # print("\n")
    # print("="*50)
    # print("step 3 writer is drafting the report  ......")
    # print("="*50)

    research_combined = (
    f"SEARCH RESULTS : \n {state['search_result'][:7000]} \n\n"
    f"DETAILED SCRAPED CONTENT : \n {state['scraped_content'][:12000]}"
    )

    state["report"] = writer_chain.invoke({
    "topic": topic,
    "research": research_combined
    })

    # print("\n Final Report\n", state["report"])

    update(
        "writer",
        "Research report generated successfully.",
        "complete",
    )


    # ========================================================
    # STEP 4 — CRITIC
    # ========================================================

    update(
        "critic",
        "Critic Agent is evaluating the report...",
        "running",
    )

    # print("\n")
    # print("="*50)
    # print("step 4 critic is reviewing the report  ......")
    # print("="*50)


    state["feedback"] = critic_chain.invoke({
        "report":state["report"]
    })

    # print("\n critic Report\n", state['feedback'])

    update(
        "critic",
        "Critical review completed.",
        "complete",
    )
    
    return state



if __name__ == "__main__":
    topic = input("\n Enter a research topic : ")
    run_research_pipeline(topic=topic)
    