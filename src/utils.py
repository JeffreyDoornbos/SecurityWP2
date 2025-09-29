import os
import errno
import bleach

def load_env(env_path: str) -> dict:
    """Load environment variables from a file and return them as a dictionary
    
       Based on https://stackoverflow.com/a/64229684 with correct exception included"""
    if not os.path.exists(env_path) or not os.path.isfile(env_path):
        raise FileNotFoundError(errno.ENOENT, os.strerror(errno.ENOENT), env_path)
    
    with open(env_path, 'r') as env_file:
        return process_file(env_file)
 

def process_file(env_file) -> dict:
    """Process the contents of the environment file and return a dictionary of key-value pairs."""
    env_dict = {}

    for line in env_file.readlines(): # The readlines() method returned een list met elke lijn in de file als listitem
        line = line.strip() # The strip() method verwijdert alle voor- en achteraanstaande witruimte (spaties, tabs en linebreaks)

        if not line or line.startswith("#"): # Skip lege lijnen en lijnen die beginnen met #
            continue

        key, value = line.split("=", 1) # Splitst de string bij het eerste "=" en returned een lijst van strings, die wordt unpacked in "key" en "value"
        value = value.strip('"')
        env_dict[key] = value

    return env_dict

def process_input(inp:str|None):
    if not inp:
        return inp
    ALLOWED_TAGS = ['b', 'i', 'u', 'a']
    value = inp
    value = bleach.clean(value, ALLOWED_TAGS, strip=True)
    return value