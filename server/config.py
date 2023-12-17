import json
''' 
ID 대응 리스트
Rift
- 5869 의준 (정장)
Quest
- 6235 EJ3 (반팔 흰곱슬)
- 7029 의준 (정장)
- 7133 연구실 (거북이)
''' 

def load_config(config_file='config/config.json'):
    with open(config_file, 'r') as f:
        return json.load(f)

def load_credentials(credential_file='config/credential.json'):
    with open(credential_file) as f:
        return json.load(f)