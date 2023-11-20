import threading
from langchain.chains import LLMChain
from langchain.chat_models import ChatOpenAI
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
from template import *

class Metric:
    def __init__(self, api_key, metric):
        self.api_key = api_key
        self.dialogue = ""
        self.thread = None
        self.response = ""

        prompt = PromptTemplate(
            input_variables=["chat_history_"+metric, "human_input"], template=tem_dict[metric]
        )
        memory = ConversationBufferMemory(memory_key="chat_history_"+metric)
        llm = ChatOpenAI(model="gpt-4",openai_api_key = self.api_key)
        self.llm_chain = LLMChain(
            llm=llm,
            prompt=prompt,
            memory=memory,
        )

class LLMManager:
    def __init__(self, api_key):
        self.metric_dict = {}

        for metric in metric_list:
            self.metric_dict[metric] = Metric(api_key,metric)

    def put_dialogue(self, dialogue):
        for metric in metric_list:
            self.metric_dict[metric].thread = threading.Thread(target=self.update_inference, args=(dialogue,metric))
            self.metric_dict[metric].thread.start()

    def update_inference(self, dialogue, metric):
        self.metric_dict[metric].response=self.metric_dict[metric].llm_chain.predict(human_input=dialogue)

    def get_response(self, metric):
        if not self.metric_dict[metric].response:
            self.metric_dict[metric].thread.join()
        return self.metric_dict[metric].response