import csv
import requests
import json
import sys
import time

#init variables
client_secret = '' #WARNING DONOT STORE HERE MAKE A THING OPEN THE TEXT FILE
app_id = ''
auth_code = '' #get new auth code before running
token = '' #token not initilized
refresh_token = '' #token not initilized
authorization_url = ''
token_url = 'https://id.twitch.tv/oauth2/token'

#init user ids
summer_id = '' #summer's id
ben_id = '' #ben's id
moderator_id = '' #my user id
broadcaster_id = '' #my user id. temp for testing

#get secret
try:
    with open('twitch_secret.txt', 'r') as file:
        client_secret = file.read()
        print(f'client secret: aquired')
        file.close()
except FileNotFoundError:
    print("secret file not found try again")
    sys.exit()

#get app id
try:
    with open('auth_url.txt', 'r') as file:
        auth_url = file.read()
        print(f'auth url: aquired')
        file.close()
except FileNotFoundError:
    print("auth url file not found try again")
    sys.exit()
    
#get auth url
try:
    with open('app_id.txt', 'r') as file:
        app_id = file.read()
        print(f'app id: aquired')
        file.close()
except FileNotFoundError:
    print("app id file not found try again")
    sys.exit()

#get token
try:
    with open('token.txt', 'r') as file:
        token = file.read()
        print(f'token: aquired')
        file.close()
except FileNotFoundError:
    print("token file not found try again")
    sys.exit()
    
#get refresh token
try:
    with open('refresh_token.txt', 'r') as file:
        refresh_token = file.read()
        print(f'refresh_token: aquired')
        file.close()
except FileNotFoundError:
    print("refresh token file not found try again")
    sys.exit()
    
    


def validate():
    #validate token to make sure it is still valid else get a new one
    headers = {'Authorization' : 'OAuth '+token}
    validate_url = 'https://id.twitch.tv/oauth2/validate'
    validation = requests.get(validate_url, headers=headers)
    return validation.status_code
def refresh():
    #create data for request
    data = {'client_id' : app_id, 'client_secret' : client_secret, 'code' : auth_code, 'grant_type' : 'refresh_token', 'refresh_token' : 'refresh_token='+refresh_token}#data for token request
    headers ={'Content-Type' : 'application/x-www-form-urlencoded'}
    refresh_token_response = requests.post(token_url, json=data, headers=headers)
    #make request
    if refresh_token_response.status_code != 400: #if token is sucessfuly refreshed write new tokens
        refresn_json = refresh_token_response.json()
        token_path = 'token.txt'
        with open(token_path, "w") as fout:
            print("writing token to file")
            fout.write(refresn_json['access_token'])
            print("success")
            file.close()
        refresh_token_path = 'refresh_token.txt'
        with open(refresh_token_path, "w") as fout2:
            print("writing refresh token to file")
            fout2.write(refresn_json['refresh_token'])
            print("success")
            file.close()
        print('tokens successfully refreshed')
    return(refresh_token_response.status_code)
def new_token():
    print('refresh token not workin generating entirely new pair')
    data = {'client_id' : app_id, 'client_secret' : client_secret, 'code' : auth_code, 'grant_type' : 'authorization_code', 'redirect_uri' : 'http://localhost:3000'}#data for token request
    token_response = requests.post(token_url, json=data) #token request
    if token_response.status_code == 400: #make sure the token is properly generated
        print(f"invalid auth code. generate a new one here\n{authorization_url}")
        sys.exit()
    token_json = token_response.json()
    token = token_json['access_token']
    token_path = 'token.txt'
    with open(token_path, "w") as fout:
        print("writing token to file")
        fout.write(token_json['access_token'])
        print("success")
        file.close()
    refresh_token_path = 'refresh_token.txt'
    with open(refresh_token_path, "w") as fout2:
        print("writing refresh token to file")
        fout2.write(token_json['refresh_token'])
        print("success")
        file.close()
    print('new pair written')
    return(token_response.status_code)

def validate_token():
    print('validating tokens')
    if validate() == 401:
        print('need new auth token attempting to refresh old token')
        if refresh() == 400: #need a new token so we generate a new one
            new_token()
    print('all tokens are refreshed or validated successfully')

def restrict(target_user):
    request_url = f'https://api.twitch.tv/helix/moderation/suspicious_users?broadcaster_id={broadcaster_id}&moderator_id={moderator_id}'
    headers = {'Authorization' : 'Bearer '+token,'Client-Id' : app_id,'Content-Type' : 'application/json'}
    data = {'user_id' : target_user, 'status' : 'RESTRICTED'}
    response = requests.post(request_url, json=data, headers=headers)
    #print(f"status code {response.status_code}")
    print(f"response body: {response.json()}")
    limit = response.headers.get('Ratelimit-Limit')
    remaining = response.headers.get('Ratelimit-Remaining')
    print(f'rate limit total points: {limit}\nrate limit remaining: {remaining}')
    return(response.status_code)
def unrestrict(target_user):
    request_url = f'https://api.twitch.tv/helix/moderation/suspicious_users?broadcaster_id={broadcaster_id}&moderator_id={moderator_id}'
    headers = {'Authorization' : 'Bearer '+token,'Client-Id' : app_id,'Content-Type' : 'application/json'}
    data = {'user_id' : target_user, 'status' : 'RESTRICTED'}
    response = requests.delete(request_url, json=data, headers=headers)
    #print(f"status code {response.status_code}")
    print(f"response body: {response.json()}")
    limit = response.headers.get('Ratelimit-Limit')
    remaining = response.headers.get('Ratelimit-Remaining')
    print(f'rate limit total points: {limit}\nrate limit remaining: {remaining}')
    return(response.status_code)

validate_token()
restrict(ben_id)
restrict(summer_id)

csv_path = 'test user list.csv'
print("starting restricting")
with open(csv_path, newline='') as csvfile:
    file_reader = csv.reader(csvfile, delimiter=',', dialect='excel')
    for row in file_reader:
        if row[1] != "userID":
            if restrict(row[1]) == 429:
                time.sleep(61)
                restrict(row[1])
                
    file.close()
print("done\nnow exiting")



