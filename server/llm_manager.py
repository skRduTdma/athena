import threading
from langchain.chains import LLMChain
from langchain.chat_models import ChatOpenAI
from langchain.memory import ConversationBufferWindowMemory
from langchain.prompts import PromptTemplate
from graph_manager import GraphManager
from template import *
import logging

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)


class MyLLM:
    def __init__(self, api_key, metric, uid, topic, col=""):
        self.api_key = api_key
        self.metric = metric
        self.uid = uid
        self.response = ""

        window_size = 0
        if metric == "summary":
            window_size = 5
        elif metric == "recommend":
            prompt = PromptTemplate(
                input_variables=["topic","chat_summary"],
                template=tem_dict[metric][col],
            )
            prompt.format(topic=topic)
            llm = ChatOpenAI(openai_api_key=self.api_key)
            self.llm_chain = LLMChain(
                llm=llm,
                prompt=prompt,
            )
            return
        else:
            window_size = 3

        prompt = PromptTemplate(
            input_variables=["chat_history_" + metric, "human_input"],
            template=tem_dict[metric],
        )
        self.memory = ConversationBufferWindowMemory(
            k=window_size, memory_key="chat_history_" + metric
        )
        llm = ChatOpenAI(openai_api_key=self.api_key)
        self.llm_chain = LLMChain(
            llm=llm,
            prompt=prompt,
            memory=self.memory,
        )


class LLMManager:
    def __init__(self, api_key, uid_list, metric_list, topic='saving water'):
        self.llm_dict = {}
        self.uid_list = uid_list
        self.metric_list = metric_list
        self.summary_flag = False
        self.summary_dialogue = ""
        self.graph_manager = GraphManager(uid_list)

        for metric in self.metric_list:
            self.llm_dict[metric] = {}
            if metric == "hat" or metric == "summary":
                for uid in uid_list:
                    self.llm_dict[metric][uid] = MyLLM(api_key, metric, uid, topic)
            elif metric == "disqual":
                self.llm_dict[metric]["group"] = MyLLM(api_key, metric, "group", topic)
            elif metric == "recommend":
                self.llm_dict[metric][uid] = {}
                for col in ["red","white","blue","green","black","yellow"]:
                    self.llm_dict[metric][uid][col] = MyLLM(api_key, metric, uid, topic, col)

    def put_dialogue(self, dialogue, uid, timestamp):
        if uid == "group":
            for metric in self.metric_list:
                if metric == "disqual":
                    self.llm_dict[metric][uid].thread = threading.Thread(
                        target=self.update_inference,
                        args=(dialogue, metric, uid, timestamp),
                    )
                    self.llm_dict[metric][uid].thread.start()
        else:
            for metric in self.metric_list:
                if metric == "hat":
                    self.llm_dict[metric][uid].thread = threading.Thread(
                        target=self.update_inference,
                        args=(dialogue, metric, uid, timestamp),
                    )
                    self.llm_dict[metric][uid].thread.start()
                elif metric == "summary":
                    self.llm_dict[metric][uid].thread = threading.Thread(
                        target=self.update_inference,
                        args=(dialogue, metric, uid, timestamp),
                    )
                    self.llm_dict[metric][uid].thread.start()

    def update_inference(self, dialogue, metric, uid, timestamp, color=""):
        if metric == "recommend":
            self.llm_dict[metric][uid][color].response = self.llm_dict[metric][uid
            ].llm_chain.predict(chat_summary=self.get_response("summary",uid))

            self.graph_manager.save_recommend(
                uid, self.llm_dict[metric][uid][color].response, timestamp, color
            )
            
        elif metric != "contribution":
            self.llm_dict[metric][uid].response = self.llm_dict[metric][uid
            ].llm_chain.predict(human_input=dialogue)

            if metric == "summary":
                self.graph_manager.save_summary(
                    uid, self.llm_dict[metric][uid].response, timestamp
                )

            elif metric == "hat":
                self.graph_manager.save_metric(
                    metric, uid, self.llm_dict[metric][uid].response, timestamp
                )
                self.graph_manager.save_graph(
                    metric, uid, timestamp
                )

    def get_response(self, metric, uid):
        return self.llm_dict[metric][uid].response
