import json

def load_config(config_file='config.json'):
    with open(config_file, 'r') as f:
        return json.load(f)

def load_credentials(credential_file='credential.json'):
    with open(credential_file) as f:
        return json.load(f)