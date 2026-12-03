import os
from random import randint
import json
import pandas as pd
from pathlib import Path
import subprocess
import logging
# 1. Configure the logging settings
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# 2. Create the logger instance
logger = logging.getLogger(__name__)

accounts = json.loads(Path('/Users/sguenette/research/gitmixer/accounts_local.json').read_text(encoding="utf-8"))
owner_uname = os.environ.get('PRIMARY_ACCOUNT') or accounts[0]['username']
ACCOUNT_MASTER = list(filter(lambda x: x['username'] == owner_uname,  accounts))[0]

def init_info():
    ['git','remote', 'set-url', 'origin', f'https://{accounts[loc]['username']}:{accounts[loc]['pat']}@{origin}']


def init_account_collab(repo: str, accounts:list = accounts, admin: bool = True ):
    register_list = list(filter(lambda x: x['username'] != ACCOUNT_MASTER['username'], accounts))

    #Login with primary account
    primary_login_cmd = ['echo', f'{ACCOUNT_MASTER['pat']}', '|',  'gh', 'auth', 'login', '--with-token']
    subprocess.run(primary_login_cmd)
    
    #Traverse through secondary accounts and invite secoondry users to project
    #TODO: Randomize original owner boolean
    for account in register_list:
        logging.info(f"-----Registering {account['username']}")
  
        # ##TODO: set project                                                                '/repos/1guenette/test_project.git/collaborators/gix-user'
        cmd = ['gh', 'api', '--method', 'PUT', '-H', 'Accept: application/vnd.github+json', f'/repos/{repo[:-4]}/collaborators/{account['username']}'] 

        try:
            x = subprocess.run(cmd, text=True, capture_output=True)
            print(x)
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
        #TODO: Accept project
        result_invite = subprocess.run(
            ['gh', 'api', '--method', 'GET', 'user/repository_invitations'],
            text=True,
            capture_output=True,
        )
        ##TODO: implement error handling
        invites = json.loads(result_invite.stdout)#[0].get('id')
        #if(len(invites) >0):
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
            print("XXXX____")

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