import openai
import threading
from langchain.chains import LLMChain
from langchain.llms import OpenAI
from langchain.chat_models import ChatOpenAI
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
from template import *

class LLMManager:
    def __init__(self, api_key):
        openai.api_key = api_key
        self.api_key = api_key
        self.api_key = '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' #delete later
        self.response_redwhite = ""
        self.response_summary = ""
        self.thread_redwhite = None
        self.thread_summary = None

        prompt = PromptTemplate(
            input_variables=["chat_history_redwhite", "human_input"], template=tem_redwhite
        )
        memory = ConversationBufferMemory(memory_key="chat_history_redwhite")
        llm = ChatOpenAI(openai_api_key = self.api_key)
        self.llm_chain_redwhite = LLMChain(
            llm=llm,
            prompt=prompt,
            memory=memory,
        )

        prompt = PromptTemplate(
            input_variables=["chat_history_summary", "human_input"], template=tem_summary
        )
        memory = ConversationBufferMemory(memory_key="chat_history_summary")
        llm = ChatOpenAI(openai_api_key = self.api_key)
        self.llm_chain_summary = LLMChain(
            llm=llm,
            prompt=prompt,
            memory=memory,
        )

    def put_dialogue(self, dialogue):
        self.thread_redwhite = threading.Thread(target=self.put_redwhite, args=(dialogue,))
        self.thread_redwhite.start()
        self.thread_summary = threading.Thread(target=self.put_summary, args=(dialogue,))
        self.thread_summary.start()

    def put_redwhite(self, dialogue):
        self.response_redwhite=self.llm_chain_redwhite.predict(human_input=dialogue)

    def get_redwhite(self, ):
        if not self.response_redwhite and self.thread_redwhite:
            self.thread_redwhite.join()
        return self.response_redwhite
    
    def put_summary(self, dialogue):
        self.response_summary=self.llm_chain_summary.predict(human_input=dialogue)

    def get_summary(self, ):
        if not self.response_summary and self.thread_summary:
            self.thread_summary.join()
        return self.response_summary
        