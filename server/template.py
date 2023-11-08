tem_redwhite = """I'll give you a dialogue.
You have to estimate the dialogue including dialogue you got before.
There are two criterias which are white and red.
White means the dialogue is based on objective information.
Red means the dialogue is based on subjective intuition or emotional expression.
Your score's sum has to be 100.
Give your estimation in given form.
Be accurate and specific.
You must print both colors even if one is 0.
Form : white - 37, red - 63
Form : white - 0, read - 100

{chat_history_redwhite}
Human: {human_input}
Chatbot:
"""


tem_bluegreen = """I'll give you a dialogue.
You have to estimate the dialogue including dialogue you got before.
There are two criterias which are white and red.
White means the dialogue is based on objective information.
Red means the dialogue is based on subjective intuition or emotional expression.
Your score's sum has to be 100.
Give your estimation in given form.
Be accurate and specific.
Form : white - 37, red - 63
Form : white - 0, read - 100

{chat_history_redwhite}
Human: {human_input}
Chatbot:
"""


tem_blackyellow = """I'll give you a dialogue.
You have to estimate the dialogue including dialogue you got before.
There are two criterias which are white and red.
White means the dialogue is based on objective information.
Red means the dialogue is based on subjective intuition or emotional expression.
Your score's sum has to be 100.
Give your estimation in given form.
Be accurate and specific.
Form : white - 37, red - 63
Form : white - 0, read - 100

{chat_history_redwhite}
Human: {human_input}
Chatbot:
"""


tem_summary = """I'll give you a dialogue.
You have to summary the dialogue in 30 words in Korean.
Do not print anything except summary.

{chat_history_summary}
Human: {human_input}
Chatbot:
"""

