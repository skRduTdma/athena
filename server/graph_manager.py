import matplotlib.pyplot as plt
from template import *
import re
import numpy as np
from utils import get_file_path

class GraphManager:
    def __init__(self,uid_list,llm_manager):
        self.uid_list = uid_list
        self.lm = llm_manager

    def save_graph(self, metric, uid, timestamp):
        if metric == 'hat':
            pairs = ['red/white', 'blue/green', 'black/yellow']
            colors = [['red', 'white'], ['blue', 'green'], ['black', 'yellow']]
            values = []

            for hat in ["redwhite","bluegreen","blackyellow"]:
                if not self.lm.get_response(hat,uid):
                    self.lm.llm_dict[hat][uid].thread.join()
                numbers = re.findall(r'\d+', self.lm.get_response(hat,uid))
                number_list = [int(num) for num in numbers]
                values.append(number_list)

            fig, axs = plt.subplots(1, 3, figsize=(15, 3))

            for i, (pair, value, color) in enumerate(zip(pairs, values, colors)):
                left = np.cumsum(value) - value
                for val, col, lef in zip(value, color, left):
                    axs[i].barh(pair, val, left=lef, color=col, height=0.5)
                axs[i].set_title(pair)

            plt.suptitle('Six Hats Results', y=1.02, fontsize=16)
            plt.tight_layout()
            
            file_path = get_file_path(uid, timestamp, "graph")
            plt.savefig(file_path, bbox_inches='tight')
        
        elif metric == 'contribution':
            pass

        else : #novelty, relevance, workability
            pass

        
        