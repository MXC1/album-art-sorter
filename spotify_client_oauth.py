import os
import requests
import webbrowser
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()
CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID')
CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET')
REDIRECT_URI = 'http://localhost:8888/callback'
SCOPE = 'user-library-read'

AUTH_URL = 'https://accounts.spotify.com/authorize'
TOKEN_URL = 'https://accounts.spotify.com/api/token'
ALBUMS_URL = 'https://api.spotify.com/v1/me/albums'

class OAuthCallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        query = urlparse(self.path).query
        params = parse_qs(query)
        if 'code' in params:
            self.server.auth_code = params['code'][0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'Authentication successful! You can close this window.')
        else:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b'Authentication failed.')


def get_auth_code():
    auth_code = None
    server = HTTPServer(('localhost', 8888), OAuthCallbackHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    params = {
        'client_id': CLIENT_ID,
        'response_type': 'code',
        'redirect_uri': REDIRECT_URI,
        'scope': SCOPE
    }
    url = requests.Request('GET', AUTH_URL, params=params).prepare().url
    webbrowser.open(url)
    print('Please authenticate in the browser...')
    while not getattr(server, 'auth_code', None):
        pass
    auth_code = server.auth_code
    server.shutdown()
    return auth_code


def get_access_token(auth_code):
    data = {
        'grant_type': 'authorization_code',
        'code': auth_code,
        'redirect_uri': REDIRECT_URI,
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET
    }
    response = requests.post(TOKEN_URL, data=data)
    response.raise_for_status()
    return response.json()['access_token']


def fetch_saved_albums(access_token):
    headers = {'Authorization': f'Bearer {access_token}'}
    albums = []
    next_url = f'{ALBUMS_URL}?limit=50'
    while next_url:
        response = requests.get(next_url, headers=headers)
        response.raise_for_status()
        data = response.json()
        albums.extend(data.get('items', []))
        next_url = data.get('next')
    return albums


def main():
    album_names = get_album_names()
    for name in album_names:
        print(name)

def get_album_names():
    if not CLIENT_ID or not CLIENT_SECRET:
        print('Missing SPOTIFY_CLIENT_ID or SPOTIFY_CLIENT_SECRET in .env file.')
        return []
    print('Starting authentication...')
    auth_code = get_auth_code()
    access_token = get_access_token(auth_code)
    albums = fetch_saved_albums(access_token)
    return [item.get('album', {}).get('images')[0].get('url') for item in albums]

if __name__ == '__main__':
    main()
