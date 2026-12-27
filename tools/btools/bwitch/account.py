# SPDX-License-Identifier: GPL-2.0-or-later
"""Twitch public-client login. Helix credentials never go to the playback process."""
import json
import os
from pathlib import Path
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

HOME = Path('/storage/.config/butterflyos/bwitch')
SCOPE = 'user:read:follows'
AUTH = 'https://id.twitch.tv/oauth2/'
HELIX = 'https://api.twitch.tv/helix/'


class AccountError(Exception):
    pass


def store(path, data):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, delete=False) as f:
        json.dump(data, f)
    os.replace(f.name, path)


def read(path):
    try:
        data = json.loads(path.read_text())
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise AccountError('Unexpected login redirect.')


def request(url, form=None, headers=None):
    data = urllib.parse.urlencode(form).encode() if form is not None else None
    req = urllib.request.Request(url, data=data, headers=headers or {})
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=12) as response:
            return json.load(response)
    except urllib.error.HTTPError as e:
        if e.code == 400:
            body = json.loads(e.read(8192))
            if body.get('message') in ('authorization_pending', 'slow_down'):
                return body
        if e.code == 401:
            raise AccountError('Please sign in again.') from None
        raise AccountError('Twitch could not complete the request.') from None


class Account:
    def __init__(self, client, home=HOME):
        self.client = client
        self.path = home / 'login.json'
        self.tokens = read(self.path)
        if self.tokens.get('client') != client:
            self.tokens = {}
        self.valid_until = 0
        self.user = ''

    def logout(self):
        self.path.unlink(missing_ok=True)
        self.tokens = {}
        self.user = ''
        self.valid_until = 0

    def device(self):
        return request(AUTH + 'device', dict(client_id=self.client, scopes=SCOPE))

    def poll(self, device, cancel):
        delay = max(2, int(device['interval']))
        end = time.monotonic() + int(device['expires_in'])
        while time.monotonic() < end and not cancel.wait(delay):
            data = request(AUTH + 'token', dict(client_id=self.client, scopes=SCOPE,
                           device_code=device['device_code'], grant_type='urn:ietf:params:oauth:grant-type:device_code'))
            if 'access_token' in data:
                return data
            if data.get('message') == 'slow_down':
                delay += 5
        raise AccountError('Code expired. Try Sign in again.')

    def save(self, tokens):
        self.tokens = dict(access_token=tokens['access_token'], refresh_token=tokens['refresh_token'],
                           client=self.client, expires=time.time() + int(tokens['expires_in']))
        self.valid_until = 0
        store(self.path, self.tokens)

    def validate(self):
        if not self.tokens:
            raise AccountError('Sign in to see your followed channels.')
        if self.tokens['expires'] < time.time() + 120:
            self.save(request(AUTH + 'token', dict(client_id=self.client, grant_type='refresh_token',
                                                   refresh_token=self.tokens['refresh_token'])))
        if self.valid_until <= time.monotonic():
            info = request(AUTH + 'validate', headers={'Authorization': 'OAuth ' + self.tokens['access_token']})
            if info.get('client_id') != self.client or SCOPE not in info.get('scopes', []):
                raise AccountError('Sign in again to allow followed channels.')
            self.user = info['user_id']
            self.valid_until = time.monotonic() + 3500

    def channels(self, query=''):
        self.validate()
        if query:
            endpoint = 'search/channels?' + urllib.parse.urlencode(dict(query=query, live_only='true', first=50))
        else:
            endpoint = 'streams/followed?' + urllib.parse.urlencode(dict(user_id=self.user, first=100))
        rows = request(HELIX + endpoint, headers={'Client-Id': self.client,
                       'Authorization': 'Bearer ' + self.tokens['access_token']})['data']
        return [(x['broadcaster_login'] if query else x['user_login'], x.get('game_name', '')) for x in rows]
