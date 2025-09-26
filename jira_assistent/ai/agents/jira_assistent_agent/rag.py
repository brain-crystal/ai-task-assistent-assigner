from cmath import e
from unittest import result
import bs4,os
from dotenv.main import load_dotenv
import urllib3
from langchain import hub
from langchain_community.document_loaders import CSVLoader, WebBaseLoader
from langchain_core import documents
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langgraph import graph
from langgraph.graph import START, StateGraph, END
from openai.types.shared import metadata
from typing_extensions import List, TypedDict
import json
from langchain_text_splitters.base import Language, TextSplitter
from langchain_text_splitters import RecursiveCharacterTextSplitter


from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from urllib3 import response

# Load and chunk contents of the blog
load_dotenv()

# Set user agent to avoid warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class RowSplitter(TextSplitter):
    def split_text(self, text: str):
        # Split by newline
        rows = text.split("\n")
        # Remove empty rows
        rows = [r for r in rows if r.strip()]
        return rows


DATA_CSV_PATH = os.path.join(os.path.dirname(__file__), "tasks.csv")
llm = ChatOpenAI(model="gpt-5-nano")

embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vector_store = InMemoryVectorStore(embeddings)
loader = CSVLoader(file_path=DATA_CSV_PATH, csv_args={'delimiter':','})
docs = loader.load()
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
all_splits = text_splitter.split_documents(docs)
vector_store.add_documents(documents=all_splits)

# Define state for application
class State(TypedDict):
    question: str
    task: str
    skills_required:[]
    context: List[Document]
    top_3_employees: List[Document]


def skill_retrieval(state: State):
    skill_prompt=f"""you are a smart text parser, you will get a question in state "{state['question']}". 
    Parse this question and decide what is the task and what skills are required in that task.
    Skills will be array and task  will be string
    Output the format in json form in this format
    Provide only two skils
    skills: []
    task: str
    """
    response = llm.invoke(skill_prompt)
    parsed_output = json.loads(response.content)
    state['skills_required']=parsed_output['skills']
    state['task']=parsed_output['task']
    return state

def skill_search(state: State):
    skills = state['skills_required']
    # Create a search query from the skills
    search_query = " ".join(skills)
    
    # Retrieve relevant documents from vector store
    retrieved_docs = vector_store.similarity_search(search_query, k=20)
    
    prompt = f"""
    You need to identify max 3 employees that have similar set of skills as mentioned in '{skills}'
    The skills required by the task is gained by the corrosponding employee.
    Assume all the tasks are already finished and employee have gained all these skills
    In case you are not able to find any employee, find the person with closest skills
    The skills might not match as exactly but even rough match like python & python programming will match
    If no match still, even if 1 skill match, provide that result.
    the output should be in array of json format having unique employee Ids. 
    the each value in the array should be like
    [
        employee_name: str, : name of the employee
        employee_id:str, : employee id
        skills_matched : [str] the skills that came from query and what matched with user
        skills_mismatched: [str] the skills that weren't able to match
        reason: str reason for matching the employee
    ]
    the final output should be array of this kind json strictly
    Do not directly provide the list of document from user but convert it accordingly
    the array should have unique empoyee id, 
    
    Here are the relevant documents found:
    {str([doc.page_content for doc in retrieved_docs])}
    """
    response = llm.invoke(prompt)
    parsed_output = json.loads(response.content)
    
    state['top_3_employees'] = parsed_output
    state['context'] = retrieved_docs
    return state


# Define application steps
def retrieve(query):
    retrieved_docs = vector_store.similarity_search(query, k= 20)
    # print(retrieved_docs)
    return {"context": retrieved_docs}


def generate_graph():
    workflow=StateGraph(State)
    workflow.add_node("skill_retrieval",skill_retrieval)
    workflow.add_node("retrieve",skill_search)
    workflow.add_edge(START, "skill_retrieval")
    workflow.add_edge("skill_retrieval", "retrieve")
    workflow.add_edge("retrieve",END)

    graph = workflow.compile()
    return graph

graph = generate_graph()
result = graph.invoke({"question": "Create a new cyper secure project"})

print(result)


    



