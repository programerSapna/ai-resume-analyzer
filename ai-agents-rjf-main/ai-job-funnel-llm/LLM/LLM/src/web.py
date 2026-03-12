import os
import datetime
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_classic.prompts import PromptTemplate
load_dotenv()
llm_model = os.getenv("LLM_MODEL", "gemma3")

llm = ChatOllama(model=llm_model, temperature=0)
search = DuckDuckGoSearchRun()
tools = [search]
today_date = datetime.datetime.now().strftime("%A, %B %d, %Y") 

template = f'''Answer the following questions as best you can.

IMPORTANT CONTEXT:
- Today is **{today_date}**.
- If the user asks for "Live Score", FIRST search to see if that match is actually scheduled for TODAY.
- If the match finished yesterday or is in the future, CLEARLY STATE that it is not live and give the scheduled time or past result.
- DO NOT invent scores.

You have access to the following tools:

{{tools}}

Use the following format:

Question: the input question you must answer
Thought: I need to check if the match is happening today ({today_date}) before looking for a score.
Action: the action to take, should be one of [{{tool_names}}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {{input}}
Thought:{{agent_scratchpad}}'''

prompt = PromptTemplate.from_template(template)

agent = create_react_agent(llm, tools, prompt)

agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=False, handle_parsing_errors=True)


def perform_web_search(query: str) -> str:
    """
    Performs a web search using the configured agent.
    """
    try:
        print(f"User: {query}")
        response = agent_executor.invoke({"input": query})
        print(f"Agent: {response['output']}")
        return response['output']
    except Exception as e:
        return f"Error performing web search: {e}"
