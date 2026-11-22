#!/usr/bin/env python3
"""Exercise the installed HTTP server against disposable files on loopback."""
import base64
from pathlib import Path
import re
import secrets
import socket
import subprocess
import tempfile
import time
import urllib.error
import urllib.request


def main():
    with tempfile.TemporaryDirectory() as folder:
        password = secrets.token_hex(16)
        with socket.socket() as reservation:
            reservation.bind(('127.0.0.1', 0))
            port = reservation.getsockname()[1]
        base = f'http://127.0.0.1:{port}'
        process = subprocess.Popen(['/usr/bin/simple-http-server', '--ip', '127.0.0.1',
                                    '-i', '--nocache', '-p', str(port), '-a', 'root:' + password,
                                    '-s', '-u', folder], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        auth = 'Basic ' + base64.b64encode(('root:' + password).encode()).decode()
        def request(path='/', data=None, headers=None):
            return urllib.request.urlopen(urllib.request.Request(base + path, data=data, headers=headers or {}), timeout=3)
        try:
            for _ in range(50):
                try:
                    request()
                except urllib.error.HTTPError as error:
                    assert error.code == 401
                    break
                except OSError:
                    time.sleep(.1)
            else:
                raise AssertionError('Server did not start with authentication')
            print('PASS: anonymous access rejected')
            try:
                request(headers={'Authorization': 'Basic ' + base64.b64encode(b'root:wrong').decode()})
                raise AssertionError('Wrong password accepted')
            except urllib.error.HTTPError as error:
                assert error.code == 401
            print('PASS: wrong password rejected')
            with request(headers={'Authorization': auth}) as response:
                html = response.read().decode()
            token = re.search(r'name="csrf" value="([^"]+)"', html).group(1)
            payload = b'ButterflyOS transfer fixture\n' * 4096
            boundary = secrets.token_hex(16)
            body = (f'--{boundary}\r\nContent-Disposition: form-data; name="csrf"\r\n\r\n{token}\r\n'
                    f'--{boundary}\r\nContent-Disposition: form-data; name="files"; filename="transfer-test.bin"\r\n'
                    'Content-Type: application/octet-stream\r\n\r\n').encode() + payload + f'\r\n--{boundary}--\r\n'.encode()
            with request(data=body, headers={'Authorization': auth,
                         'Content-Type': 'multipart/form-data; boundary=' + boundary}) as response:
                response.read()
            assert (Path(folder) / 'transfer-test.bin').read_bytes() == payload
            print('PASS: authenticated upload preserved every byte')
            with request('/transfer-test.bin', headers={'Authorization': auth}) as response:
                assert response.read() == payload
            print('PASS: authenticated download preserved every byte')
        finally:
            process.terminate()
            process.wait(timeout=3)


if __name__ == '__main__':
    main()
