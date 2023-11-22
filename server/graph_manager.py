import matplotlib.pyplot as plt
from template import *
import numpy as np
from utils import get_file_path

class GraphManager:
    def __init__(self,uid_list):
        self.uid_list = uid_list

    def save_summary(self, uid, response, timestamp):
        file_path = get_file_path(uid, timestamp, "summary")
        with open(file_path, 'w') as file:
            file.write(response)

    def save_metric(self, uid, response, timestamp):
        pass

    def save_graph(self, metric, uid, resposne,timestamp):
        if metric == 'hat':
            pairs = ['red/white', 'blue/green', 'black/yellow']
            colors = [['red', 'white'], ['blue', 'green'], ['black', 'yellow']]
            v = list(map(int,resposne.split()))
            values = [[v[0],v[1]],[v[2],v[3]],[v[4],v[5]]]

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

        
        