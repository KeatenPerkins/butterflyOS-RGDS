import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools/btools/bwitch'))
import account
import stream


class BwitchTests(unittest.TestCase):
    def test_channel(self):
        self.assertEqual(stream.channel(' Test_123 '), 'test_123')
        for name in ('', 'bad/name', 'https://twitch.tv/test', 'é', 'a'*26, 'a;cmd'):
            with self.assertRaises(ValueError):
                stream.channel(name)

    def test_quality_cap(self):
        keys = ['audio_only', '720p60', '480p60', '480p30', '160p', 'best']
        self.assertEqual(stream.choose(keys, 480), '480p30')
        self.assertEqual(stream.choose(keys, 360), '160p')
        self.assertIsNone(stream.choose(['audio_only', '720p60', 'best'], 480))

    def test_login_and_logout(self):
        with tempfile.TemporaryDirectory() as root:
            user = account.Account('public', Path(root))
            with patch('account.request', side_effect=[
                {'message':'authorization_pending'},
                dict(access_token='access',refresh_token='refresh',expires_in=14400),
                dict(user_id='123',client_id='public',scopes=[account.SCOPE]),
                {'data':[dict(user_login='test', game_name='Music')]},
                {'data':[dict(broadcaster_login='test2')]},
            ]) as api, patch.object(threading.Event,'wait', return_value=False):
                user.save(user.poll(dict(interval=5, expires_in=90, device_code='code'),threading.Event()))
                self.assertEqual(user.path.stat().st_mode & 0o777, 0o600)
                self.assertEqual(user.channels(), [('test','Music')])
                self.assertEqual(user.channels('test2'), [('test2','')])
                self.assertNotIn('access',api.call_args.args[0])
                user.logout()
                self.assertFalse(user.path.exists())

    def test_cancel(self):
        cancel = threading.Event()
        cancel.set()
        with patch('account.request') as api, self.assertRaises(account.AccountError):
            account.Account('public').poll(dict(interval=5,expires_in=60), cancel)
        api.assert_not_called()


if __name__ == '__main__':
    unittest.main()
