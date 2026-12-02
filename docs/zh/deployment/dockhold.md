# 如何在 Dockhold 上部署 Nexy 应用程序？

使用 [部署](README.md#docker) 中的 Dockerfile 进行两项更改，设置 `useWorkers`，将项目推送到 GitHub，然后从存储库创建应用程序。 Dockhold 构建图像并通过 HTTPS URL 提供该图像。

## 准备 Dockerfile

Dockhold 在存储库的根目录下构建 `Dockerfile`，并且不会以 root 身份启动容器。当 `nx start` 运行时，Nexy 写入 `__nexy__/` 并在主目录中创建 `.nexy` 文件夹，因此两者都必须可供其他用户写入。对 [部署](README.md#docker) 中的 Dockerfile 进行两处更改：

```dockerfile filename="Dockerfile"
# build stage: give the group the owner's permissions on /app
RUN uv sync --frozen && uv run nx build && rm -rf node_modules && chmod -R g=u /app

# runtime stage, after ENV PATH: a home directory the server can write to
ENV HOME=/tmp
```

如果没有它们，服务器将在启动时停止并显示 `PermissionError: [Errno 13] Permission denied: '/.nexy'`。

Dockhold 设置 `PORT`，Dockerfile 的启动命令读取它。

## 设置工人数量

`nx start` 默认情况下，机器的每个 CPU 运行一个进程。在容器中，这是主机的 CPU 数量，而不是给予应用程序的份额，每个进程都会加载整个应用程序。在 `nexyconfig.py`中设置数字：

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useWorkers = 1
```

当您为应用程序提供更多内存时提高它。

## 创建应用程序

使用 `Dockerfile`、`uv.lock` 和 `package-lock.json` 推送项目。然后打开填写了存储库的部署表单，检查字段并创建应用程序：

```text
https://app.dockhold.eu/new?repo=https://github.com/<owner>/<repo>&ref=oss-nexy
```

在运行时编写的文件不会在部署后继续存在。请参阅[应用程序存储](https://dockhold.eu/docs/concepts/app-storage) 以保留它们。

## 检查部署情况

在推送之前，构建映像并以 root 以外的用户身份运行它：

```bash
docker build -t my-app .
docker run --rm -p 8000:8000 --user 12345:0 my-app
```

打开 `http://localhost:8000/`。该页面应回答 200 并包含其样式表和脚本标记。然后将其与 Dockhold URL 处的页面进行比较。
