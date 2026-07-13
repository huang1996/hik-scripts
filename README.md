# hik-scripts
本仓库是我日常用到的一些海康威视相关的脚本，不定期更新，已提交的脚本介绍及用法如下


### HikCloudClient
HikCloudClient是对接海康威视云存储、ASW等软件的脚本，用于图片上传，使用示例如下代码

```python
from hik_cloud_client.hik_cloud_client import HikCloudClient

if __name__ == '__main__':
    client = HikCloudClient('127.0.0.1',password='123',access_key='access_key',
                            secret_key='secret_key',pool_id='123456789')
    client.get_best_node()
    res1 = client.upload_data('3.jpg')
    if res1:
        print(f'http://{client.ip}:6120{res1.get("PictureUrl", "")}')
```

字段解释：

`password`: 云存储密码（asw密码需要在组件配置文件中获取）
`access_key`: 从云存储管理后台导出（asw需要从xres数据库的storage表中获取）
`secret_key`: 从云存储管理后台导出（asw需要从xres数据库的storage表中获取，并且SK需要使用解密工具进行解密）
