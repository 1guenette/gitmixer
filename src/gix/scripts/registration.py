import os
from random import randint
import json
import pandas as pd
from pathlib import Path
import subprocess
import logging
from dotenv import get_key, set_key
# 1. Configure the logging settings
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# 2. Create the logger instance
logger = logging.getLogger(__name__)

accounts = json.loads(Path('/Users/sguenette/research/gitmixer/accounts_local.json').read_text(encoding="utf-8")) #TODO: set to relative path
owner_uname = os.environ.get('PRIMARY_ACCOUNT') or accounts[0]['username']
ACCOUNT_MASTER = list(filter(lambda x: x['username'] == owner_uname,  accounts))[0]



def init_info():
    ['git','remote', 'set-url', 'origin', f'https://{accounts[loc]['username']}:{accounts[loc]['pat']}@{origin}']

def set_owner(rand_owner: bool):
    register_list = None
    primary_user = None
    if (rand_owner == False):
        primary_user = ACCOUNT_MASTER
        register_list = list(filter(lambda x: x['username'] != primary_user['username'], accounts))
    else:
        loc = randint(0,len(accounts)-1)
        primary_user =  accounts[loc]
        register_list = list(filter(lambda x: x['username'] != primary_user['username'], accounts))
    print(f'Project owner: {primary_user['username']}')
    return {'contributor_list': register_list, 'owner': primary_user}


def init_account_collab(repo: str, accounts:list = accounts, admin: bool = True, randomize_owner: bool = False ):
    register_info = set_owner(randomize_owner)

    dir = subprocess.run(['pwd'], text=True, capture_output=True).stdout 
    project_name = dir[dir.rfind('/')+1:].strip()
    init_git_project(project_name)

    #Login with primary account
    primary_login_cmd = ['gh', 'auth', 'switch', '--user',  f'{register_info['owner']['username']}']
    subprocess.run(primary_login_cmd)
    
    #Traverse through secondary accounts and invite secoondry users to project
    register_list = register_info['contributor_list']    
    for account in register_list:
        logging.info(f"-----Registering {account['username']}")
        cmd = ['gh', 'api', '--method', 'PUT', '-H', 'Accept: application/vnd.github+json', f'/repos/{repo[:-4]}/collaborators/{account['username']}'] 
        try:
            subprocess.run(cmd, text=True, capture_output=True)
        except Exception as e:
            logging.error(f'ERR: {account['username']} {e}')
        
    subprocess.run(primary_login_cmd)
    # Traverse through accounts and accept invite
    for account in register_list:
        #Login to secondary account
        result = subprocess.run(
            ['gh', 'auth', 'login', '--with-token'],
            input=account['pat'],
            text=True,
            capture_output=True,
        )
        if result.returncode != 0:
            logging.warning(f"Failed to auth {account.get('name', '?')}: {result.stderr}")
        result_invite = subprocess.run(
            ['gh', 'api', '--method', 'GET', 'user/repository_invitations'],
            text=True,
            capture_output=True,
        )
        ##TODO: implement error handling
        invites = json.loads(result_invite.stdout)#[0].get('id')
        for inv in invites: ##TODO: accept only invite that was just created
            #TODO: filter by only gix invite
            proj_id = inv.get('id')
            print(f'ACCEPTING INVITE {proj_id}')
            subprocess.run(
                        ['gh', 'api', '--method', 'PATCH', f'user/repository_invitations/{proj_id}'],
                        text=True,
                        capture_output=True,
                    )
            print(f"{account['username']} ACCEPTED INVITE")
    subprocess.run(primary_login_cmd)

def init_git_project(project_name: str):
   cmd = [ 'gh', 'repo', 'create', project_name, '--public', '--source=.', '--remote=origin']
   subprocess.run(cmd)

#Sets random account for commit author anonymization
def set_account(origin: str):
    loc = randint(0,len(accounts)-1)
    cmd = ['git','remote', 'set-url', 'origin', f'https://{accounts[loc]['username']}:{accounts[loc]['pat']}@{origin}']
    logging.info(f"SETTING ACCOUNT {accounts[loc]['username']}")
    subprocess.run(cmd)
    return accounts[loc]