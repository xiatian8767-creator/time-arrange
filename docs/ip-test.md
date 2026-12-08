# 公网 IP 接口测试（Bruno）

入口：`https://8.154.43.154/api/v1`。本轮仅增加 HTTPS 测试代理，应用代码与现有 HTTP 下载站未改动。后端仍为回环地址 `127.0.0.1:18080`，数据库没有宿主机公网端口。

服务器入口容器：`xingke-v2-ip-test-proxy-1`，映射公网 443 到容器 8443。配置保存在 `/opt/xingke-v2/compose.v2.ip-test.yaml` 与 `/opt/xingke-v2/backend/ip-test-nginx.conf`。

## 当前验证结果

- 服务器本地使用正确 CA 与 IP 主机名校验请求 HTTPS 健康接口成功，返回 `{"ok":true,"version":"2.0.0"}`。
- 本机直连公网 IP 的 443 超时；原 80 下载站仍返回 200。公网连通性尚未完成验证，需排查云安全组/云防火墙入站规则。
- 当前没有可操作的阿里云控制台浏览器连接，服务器没有阿里云管理 CLI。需要用户在实例关联安全组中允许 TCP 443 入站。测试来源建议填测试电脑当前公网 IP `/32`；换网络后须相应更新来源。
- HTTP 明文登录入口在自动审批时被拒绝，本轮已改为带证书校验的 HTTPS。

## Bruno 设置

1. Open Collection，选择项目中的 `qa/bruno-ip-test` 文件夹。
2. 在 Bruno 设置的请求/SSL 区域启用 **Use Custom CA Certificate**，选择 `C:\Users\15072\Desktop\TIM\dist\xingke-ip-test-ca.crt`。保持 SSL verification 开启，不需把 CA 安装到 Windows 系统信任库。
3. 选择 `IP-test` 环境，先运行“01 健康检查”，预期状态 200。
4. 在环境中填入临时测试用户名、昵称和 Secret 类型的 password（至少 10 位），运行“02 注册测试账号”（201）或“03 登录”（200）。脚本把 accessToken 放入运行时变量，不写入集合文件。
5. 运行“04 读取我的数据”，预期 200；新账号 document 为 null。访问令牌过期时重新登录。

集合没有预设真实账号或密码。测试账号是普通 API 账号，不会自动删除。Bruno 如果使用安全运行模式阻止响应脚本，可从登录响应手动复制 accessToken 到运行时变量后请求。

CA 证书是公钥文件；CA 私钥、服务器私钥仅留在 `/opt/xingke-v2/tls-test/`，权限受限。服务器测试证书有效期至 2026-11-01 14:33:56 UTC，未配置自动续期；正式上线应换为自动续期的公网可信证书。这份 CA 未被安卓 App 信任，因此本次完成的是 Bruno 测试入口配置，不代表 App 已可直接登录。

## 重启与关闭

```sh
cd /opt/xingke-v2
docker compose -f compose.v2.yaml -f compose.v2.ip-test.yaml up -d ip-test-proxy
# 关闭测试公网入口（不停止内部 API 与数据库）
docker compose -f compose.v2.yaml -f compose.v2.ip-test.yaml stop ip-test-proxy
```

关闭测试入口后，可同时撤回安全组的测试入站规则。原下载站和内部数据库不受上述代理停止命令影响。
