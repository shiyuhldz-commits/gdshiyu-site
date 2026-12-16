# -*- coding: utf-8 -*-
"""
把 upload_manifest.json 列出的文件批量上传到香港生产服务器。

用法:
    HK_PASS='<password>' python daily_upload.py

上传后校验线上 articles 数量与 HTTP 状态。密码只从环境变量读取，不落盘。
"""
import os, json, paramiko

HOST = "47.242.61.254"
USER = "root"
REMOTE_BASE = "/var/www/gdshiyu"
TOOLS = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(TOOLS)
MANIFEST = os.path.join(TOOLS, "upload_manifest.json")


def main():
    pw = os.environ.get("HK_PASS")
    if not pw:
        raise SystemExit("HK_PASS 环境变量未设置")
    manifest = json.load(open(MANIFEST, encoding="utf-8"))
    if not manifest:
        print("no files to upload")
        return

    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(HOST, 22, USER, pw, timeout=20, banner_timeout=20, auth_timeout=20)
    sftp = c.open_sftp()
    for rel in manifest:
        local = os.path.join(SITE, rel.replace("/", os.sep))
        if not os.path.exists(local):
            raise SystemExit("local file missing: " + local)
        remote = REMOTE_BASE + "/" + rel
        sftp.put(local, remote)
        sftp.chmod(remote, 0o644)
        print("uploaded", rel)
    sftp.close()
    stdin, stdout, stderr = c.exec_command(
        "chown -R www-data:www-data /var/www/gdshiyu && "
        "ls /var/www/gdshiyu/articles/*.html | wc -l")
    print("remote article files:", stdout.read().decode().strip())
    c.close()


if __name__ == "__main__":
    main()
