metric_list = ["redwhite","bluegreen","blackyellow","novelty","workability","relevance","contribution","summary"]

tem_redwhite = """I'll give you a dialogue.
You have to estimate the dialogue including dialogue you got before.
There are two criterias which are white and red.
White means the dialogue is based on objective information.
Red means the dialogue is based on subjective intuition or emotional expression.
Your score's sum has to be 100.
Give your estimation in given format.
Don't output anything but score. 
Be accurate and specific.
You must print both colors even if one is 0.

I give you some format.
Format : red - 37, white - 63
Format : red - 0, white - 100

{chat_history_redwhite}
Human: {human_input}
Chatbot:
"""


tem_bluegreen = """I'll give you a dialogue.
You have to estimate the dialogue including dialogue you got before.
There are two criterias which are blue and green.
Blue means the dialogue is based on organizing information.
Green means the dialogue is based on creative ideas.
Your score's sum has to be 100.
Give your estimation in given format.
Don't output anything but score. 
Be accurate and specific.
You must print both colors even if one is 0.

I give you some format.
Format : blue - 37, green - 63
Format : blue - 0, green - 100

{chat_history_bluegreen}
Human: {human_input}
Chatbot:
"""


tem_blackyellow = """I'll give you a dialogue.
You have to estimate the dialogue including dialogue you got before.
There are two criterias which are black and yellow.
Black means the dialogue has pessimistic percpective.
Yellow means the dialogue has optimistic percpective.
Your score's sum has to be 100.
Give your estimation in given format.
Don't output anything but score. 
Be accurate and specific.
You must print both colors even if one is 0.

I give you some format.
Format : black - 37, yellow - 63
Format : black - 0, yellow - 100

{chat_history_blackyellow}
Human: {human_input}
Chatbot:
"""

tem_novelty = """I'll give you a dialogue.
You have to estimate novelty of dialogue including dialogue you got before.
There are two criterias which are black and yellow.
Black means the dialogue has pessimistic percpective.
Yellow means the dialogue has optimistic percpective.
Your score's sum has to be 100.
Give your estimation in given format.
Don't output anything but score. 
Be accurate and specific.
You must print both colors even if one is 0.

I give you some format.
Format : novelty - 63
Format : novelty - 0

{chat_history_novelty}
Human: {human_input}
Chatbot:
"""

tem_workability = """I'll give you a dialogue.
You have to estimate the dialogue including dialogue you got before.
There are two criterias which are black and yellow.
Black means the dialogue has pessimistic percpective.
Yellow means the dialogue has optimistic percpective.
Your score's sum has to be 100.
Give your estimation in given format.
Don't output anything but score. 
Be accurate and specific.
You must print both colors even if one is 0.

I give you some format.
Format : black - 37, yellow - 63
Format : black - 0, yellow - 100

{chat_history_workability}
Human: {human_input}
Chatbot:
"""

tem_relevance = """I'll give you a dialogue.
You have to estimate the dialogue including dialogue you got before.
There are two criterias which are black and yellow.
Black means the dialogue has pessimistic percpective.
Yellow means the dialogue has optimistic percpective.
Your score's sum has to be 100.
Give your estimation in given format.
Don't output anything but score. 
Be accurate and specific.
You must print both colors even if one is 0.

I give you some format.
Format : black - 37, yellow - 63
Format : black - 0, yellow - 100

{chat_history_relevance}
Human: {human_input}
Chatbot:
"""

tem_contribution = """I'll give you a dialogue.
You have to estimate the dialogue including dialogue you got before.
There are two criterias which are black and yellow.
Black means the dialogue has pessimistic percpective.
Yellow means the dialogue has optimistic percpective.
Your score's sum has to be 100.
Give your estimation in given format.
Don't output anything but score. 
Be accurate and specific.
You must print both colors even if one is 0.

I give you some format.
Format : black - 37, yellow - 63
Format : black - 0, yellow - 100

{chat_history_contribution}
Human: {human_input}
Chatbot:
"""


tem_summary = """I'll give you a dialogue.
You have to summary the dialogue in Korean.
Do not print anything except summary.
Be as short as you can.

{chat_history_summary}
Human: {human_input}
Chatbot:
"""

tem_dict = {"redwhite":tem_redwhite,"bluegreen":tem_bluegreen,"blackyellow":tem_blackyellow,
            "novelty":tem_novelty,"workability":tem_workability,"relevance":tem_relevance,
            "contribution":tem_contribution,"summary":tem_summary}