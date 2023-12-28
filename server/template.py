tem_hat = """I'll give you a dialogue.
You have to estimate the dialogue including dialogue you got before.
There are six criterias which are red, white, blue, green, black and yellow.
Red means the dialogue is based on subjective intuition or emotional expression.
White means the dialogue is based on objective information.
Blue means the dialogue is based on organizing information.
Green means the dialogue is based on creative ideas.
Black means the dialogue has pessimistic percpective.
Yellow means the dialogue has optimistic percpective.
You should make a list of 6 score with six criterias above.
Sum of red and white should be 100.
Sum of blue and green should be 100.
Sum of black and yellow should be 100.
Give your estimation in given format.
Don't output anything but score. 
Be accurate and specific.
You must print both colors even if one is 0.
I give you some format.
Format : 37 63 9 91 100 0
Format : 49 51 62 38 89 11

{chat_history_hat}
Human: {human_input}
Chatbot:
"""

tem_disqual = """I'll give you a dialogue.
You have to estimate novelty, relevance, and workability of dialogue including dialogue you got before.
Novelty means how creative the dialogue is.
Relevance means how relevant it is to the topic.
Topic is saving water.
Workability means how pragmatic the idea is.
Each score has to be 0 to 100.
Give your estimation in given format.
Don't output anything but score. 
Be accurate and specific.

I give you some format.
Format : 37 53 62
Format : 0 100 79

{chat_history_disqual}
Human: {human_input}
Chatbot:
"""

tem_summary = """I'll give you a previous summary of brainstorming and current dialogue.
You have to summarize the dialogue in Korean.
Summarize the context within three sentences.
This is the first-person recording of the discussion.
Keep in mind that when writing a summary.
Just give me the content of the summary.

{chat_history_summary}
Human: {human_input}
Chatbot:
"""

tem_recommend = {}

tem_recommend["red"] = ("""I'm going to give you a summary of my brainstorming about {topic}.
                        All you need to do is to recommend 3 more detailed keywords to talk about.
                        I hope these 3 are based on the summary much and can make as emotional brainstorming as possible.
                        Give me just 3 options in 3 lines with numbering like "1."and "2.".
                        Write in Korean in 15 words. Answer doesn't need to be a full sentence.
                        Don't output anything but options. 

                        Summary: {chat_summary}
                        Chatbot:""")

tem_recommend["white"] = ("""I'm going to give you a summary of my brainstorming about {topic}.
                        All you need to do is to recommend 3 more detailed keywords to talk about.
                        I hope these 3 are based on the summary much and can make as rational brainstorming as possible.
                        Give me just 3 options in 3 lines with numbering like "1."and "2.".
                        Write in Korean in 15 words. Answer doesn't need to be a full sentence.
                        Don't output anything but options. 
                        
                        Summary: {chat_summary}
                        Chatbot:""")

tem_recommend["blue"] = ("""I'm going to give you a summary of my brainstorming about {topic}.
                        All you need to do is to recommend 3 more detailed keywords to talk about.
                        I hope these 3 are based on the summary much and can make as organized brainstorming as possible.
                        Give me just 3 options in 3 lines with numbering like "1."and "2.".
                        Write in Korean in 15 words. Answer doesn't need to be a full sentence.
                        Don't output anything but options. 

                        Summary: {chat_summary}
                        Chatbot:""")

tem_recommend["green"] = ("""I'm going to give you a summary of my brainstorming about {topic}.
                        All you need to do is to recommend 3 more detailed keywords to talk about.
                        I hope these 3 are based on the summary much and can make as creative brainstorming as possible.
                        Give me just 3 options in 3 lines with numbering like "1."and "2.".
                        Write in Korean in 15 words. Answer doesn't need to be a full sentence.
                        Don't output anything but options. 

                        Summary: {chat_summary}
                        Chatbot:""")

tem_recommend["black"] = ("""I'm going to give you a summary of my brainstorming about {topic}.
                        All you need to do is to recommend 3 more detailed keywords to talk about.
                        I hope these 3 are based on the summary much and can make as pessimistic brainstorming as possible.
                        Give me just 3 options in 3 lines with numbering like "1."and "2.".
                        Write in Korean in 15 words. Answer doesn't need to be a full sentence.
                        Don't output anything but options. 
                          
                        Summary: {chat_summary}
                        Chatbot:""")

tem_recommend["yellow"] = ("""I'm going to give you a summary of my brainstorming about {topic}.
                        All you need to do is to recommend 3 more detailed keywords to talk about.
                        I hope these 3 are based on the summary much and can make as optimistic brainstorming as possible.
                        Give me just 3 options in 3 lines with numbering like "1."and "2.".
                        Write in Korean in 15 words. Answer doesn't need to be a full sentence.
                        Don't output anything but options. 

                        Summary: {chat_summary}
                        Chatbot:""")

tem_dict = {"hat":tem_hat,"disqual":tem_disqual,"summary":tem_summary, "recommend":tem_recommend}

