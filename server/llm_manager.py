import threading
from langchain.chains import LLMChain
from langchain.chat_models import ChatOpenAI
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
from template import *

class MyLLM:
    def __init__(self, api_key, metric, uid):
        self.api_key = api_key
        self.metric = metric
        self.uid = uid
        self.response = ""

        prompt = PromptTemplate(
            input_variables=["chat_history_"+metric, "human_input"], template=tem_dict[metric]
        )
        self.memory = ConversationBufferMemory(memory_key="chat_history_"+metric)
        llm = ChatOpenAI(model="gpt-4",openai_api_key = self.api_key)
        self.llm_chain = LLMChain(
            llm=llm,
            prompt=prompt,
            memory=self.memory,
        )

class LLMManager:
    def __init__(self, api_key, uid_list, metric_list):
        self.llm_dict = {}
        self.uid_list = uid_list
        self.metric_list = metric_list

        for metric in self.metric_list:
            self.llm_dict[metric] = {}
            if range_dict[metric] == 'ind':
                for uid in uid_list:
                    self.llm_dict[metric][uid] = MyLLM(api_key, metric, uid)
            else :
                self.llm_dict[metric]["group"] = MyLLM(api_key, metric, "group")

    def put_dialogue(self, dialogue, uid):
        if uid == 'group':
            for metric in self.metric_list:
                if range_dict[metric] == 'group':
                    self.llm_dict[metric][uid].thread = threading.Thread(target=self.update_inference, args=(dialogue,metric,uid))
                    self.llm_dict[metric][uid].thread.start()
        else :
            for metric in self.metric_list:
                if range_dict[metric] == 'ind':
                    self.llm_dict[metric][uid].thread = threading.Thread(target=self.update_inference, args=(dialogue,metric,uid))
                    self.llm_dict[metric][uid].thread.start()

    def update_inference(self, dialogue, metric, uid):
        self.llm_dict[metric][uid].response=self.llm_dict[metric][uid].llm_chain.predict(human_input=dialogue)
    
    def get_response(self, metric, uid):
        return self.llm_dict[metric][uid].response