import argparse
from typing import Text
import subprocess
from github import Github, Auth, Repository
# from git import Repo
import os
from .gix_cli.cmd_gix import GixCMD
import random
import string
import random
from .scripts import registration
from os import environ
from dotenv import get_key, set_key
ENV_PATH = '.env'
def main():
    parser = argparse.ArgumentParser(prog="gix", description="Git mixer utility")

    ##Connect to github
    # auth = Auth.Token(os.environ.get('ACCOUNT_TOKEN'))
    # g = Github(auth=auth)
    # user = g.get_user().login
    # # Forward all commands for git
    
    parser.add_argument(
        "arg",
        nargs=argparse.REMAINDER,
        help="Additional arguments",
    )
    parsed_args = parser.parse_args()


    print(f"******Main argument: {parsed_args}")
    process(parsed_args.arg)
    
    # for repo in g.get_user().get_repos():
    #     print(repo.name)
def random_id_generator():
    return ''.join(random.choice(string.ascii_uppercase + string.digits) for _ in range(6))

def process(cmd_list:list[str]):
    git_cmd = cmd_list[0]
    account_id = random_id_generator()
    account_email = f'{account_id}@{account_id}.com'
    if git_cmd == 'commit':
        #TODO
        account_id = random_id_generator()
        account_email = f'{account_id}@{account_id}.com'
        print("--------")
        print(get_key(ENV_PATH, "REPO"))
        registration.set_account('github.com/' + get_key(ENV_PATH, "REPO"))
        subprocess.run(["git"] + cmd_list)
        subprocess.run(['git', 'config', '--global', 'user.name', account_id])
        subprocess.run(['git', 'config', '--global', 'user.email', account_email])
        subprocess.run(['git', 'commit', '--amend', f'--author={account_id} <{account_email}>', '--no-edit'])
    elif git_cmd == 'config':
        cfg = cmd_list[1]
        key = cmd_list[2]
        val = cmd_list[2]
        if cfg == "set" and key in ['hide_author', 'local']:
            set_key(ENV_PATH, key, val)
        elif cfg == 'get':
            #print(environ.get(key))
            print(get_key(ENV_PATH, key))
    elif git_cmd == 'init':
        subprocess.run(["git"] + cmd_list)
        registration.init_git_project('test_project')
        remote_branch = subprocess.run([ 'git', 'remote', 'get-url', '--all', 'origin'], text=True, capture_output=True).stdout 
        print("PROJECT: " + remote_branch)
        repo = remote_branch[remote_branch.index(".com/")+5:].strip()
        print("REPO: " + repo)
        set_key(ENV_PATH, 'REPO', repo)
        registration.init_account_collab(repo=repo)
    elif git_cmd == 'test':
        #x = subprocess.run([ 'git', 'remote', 'get-url', '--all', 'origin'], text=True, capture_output=True).stdout
        r = 'TEST'
        set_key(ENV_PATH, 'REPO', r)
    elif git_cmd == 'user':
        subprocess.run([ 'gh', 'auth', 'status', '--active'])
        
    elif git_cmd == 'reset_gix':
        #TODO
        subprocess.run(['git', 'config', '--global', 'user.name', '"' + os.environ.get('OG_USERNAME') + '"' ])
        subprocess.run(['git', 'config', '--global', 'user.email', '"' + os.environ.get('OG_EMAIL') + '"'])
        subprocess.run(["git"] + cmd_list)
    else:
        subprocess.run(["git"] + cmd_list)
