import openai
import threading
from langchain.chains import LLMChain
from langchain.chat_models import ChatOpenAI
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
from template import *

class LLMManager:
    def __init__(self, api_key):
        openai.api_key = api_key
        self.api_key = api_key
        self.api_key = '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' #delete later

        template_redwhite = tem_redwhite

        prompt = PromptTemplate(
            input_variables=["chat_history_redwhite", "human_input"], template=template_redwhite
        )

        memory = ConversationBufferMemory(memory_key="chat_history_redwhite")

        self.llm_chain = LLMChain(
            llm=ChatOpenAI(openai_api_key = api_key),
            prompt=prompt,
            memory=memory,
        )

    def put_dialogue(self, dialogue):
        thread = threading.Thread(target=self.put_redwhite, args=(dialogue,))
        thread.start()

    def put_redwhite(self, dialogue):
        self.response_redwhite=self.llm_chain.predict(human_input=dialogue)

    def get_redwhite(self, ):
        return self.response_redwhite
        