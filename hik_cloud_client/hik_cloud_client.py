import hmac
import random
from requests.sessions import Session
import hashlib
from datetime import datetime
import base64
from requests_toolbelt import MultipartEncoder
import time
from os import path
from uuid import uuid4
import logging


logging.basicConfig(level=logging.ERROR, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

PictureType = {
    '.jpg': '1',
    '.bmp': '2',
    '.png': '3',
}


class HikCloudClient:
    def __init__(self, ip, /, port=6011, *, username='admin', password='',
                 access_key: str = '',secret_key: str = '', pool_id=''):
        self.ip = ip
        self.port = port
        self.username = username
        self.password = password
        self.session = Session()
        self.access_key = access_key
        self.secret_key = secret_key
        self.pool_id = pool_id
        self.serial_id = str(random.randint(11111111111, 99999999999))
        self.gateway_ip = None
        self.gateway_port = None
        self.token = None

    def reset_headers(self, uri):
        self.session.headers.clear()
        self.session.headers['User-Agent'] = 'HikCloudClient'
        self.session.headers['Connection'] = 'keep-alive'
        self.session.headers['Host'] = f'{self.ip}:{self.port}'
        self.session.headers['Date'] = datetime.now().strftime('%a, %d %b %Y %H:%M:%S GMT')
        self.session.headers['Content-Type'] = 'text/json'

    def generator_authorization(self, *, method='GET', content_md5='', uri=''):
        date = self.session.headers.get('Date', '')
        content_type = self.session.headers.get('Content-Type', '').split(';')[0]
        string_to_sign = f'{method}\n{content_md5}\n{content_type}\n{date}\n{uri}'
        hmac_sha1 = hmac.new(
            self.secret_key.encode(encoding='utf-8'),
            string_to_sign.encode(encoding='utf-8'),
            hashlib.sha1
        ).digest()
        self.session.headers[
            'Authorization'] = f'hikcstor {self.access_key}:{base64.b64encode(hmac_sha1).decode(encoding="utf-8")}'

    def get_best_node(self):
        uri = f'/HikCStor/BestNode?SerialID={self.serial_id}&PoolID={self.pool_id}&Replication=0'
        url = f"http://{self.ip}:{self.port}{uri}"
        self.reset_headers(uri)
        self.generator_authorization(uri=uri)
        try:
            res = self.session.get(url=url)
            if res.status_code == 200:
                res_json = dict(res.json())
                self.gateway_ip, self.gateway_port, self.token = res_json.values()
                logger.debug(f'{self.gateway_ip}:{self.gateway_port}')
            else:
                logger.error(f'get best node failed: {res.status_code} {res.text}')
        except Exception as e:
            logger.error(f'get best node failed: {e}')

    def upload_data(self, file_path, content_type='image/jpeg'):
        uri = f'/HikCStor/Picture/Write'
        url = f"http://{self.gateway_ip}:{self.gateway_port}{uri}"

        boundary = uuid4()
        self.reset_headers(uri)
        self.session.headers['Content-Type'] = f'multipart/form-data; boundary={boundary}'
        self.generator_authorization(uri=uri, method='POST')

        m = MultipartEncoder(
            fields={
                'SerialID': self.serial_id,
                'PoolID': self.pool_id,
                'TimeStamp': (lambda: str(int(time.time() * 1000)))(),
                'PictureType': PictureType.get(str(path.splitext(file_path)[1]), '1'),
                'Token': self.token,
                'PictureLength': str(path.getsize(file_path)),
                'Picture': ('filename', open(file_path, 'rb'), content_type)
            }, boundary=boundary
        )
        try:
            res = self.session.post(url=url, data=m.read())
            return res.json()
        except Exception as e:
            logger.error(f'upload data failed: {e}')
