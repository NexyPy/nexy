# 部署

两个命令：`nx build` 生成工件，`nx start` 为它们提供服务。

**开始之前：** 使用 `nx build` 在本地构建的项目，以及 - 对于客户端页面 - `nx new` 安装的前端工具链。

```bash
nx build
nx start --host 0.0.0.0 --port 8000
```

运行时仅需要 Python。 Uvicorn 提供编译后的应用程序和静态资源；不涉及 Node 进程和 Vite 进程。

## 构建产生什么

`__nexy__/` 包含已编译的路由模块、`__nexy__/client/` 下的客户端包以及框架路由的预渲染 HTML。复制项目 - 源加 `__nexy__/` - 或在图像内构建。

## Docker

构建阶段需要 Node（对于 Vite）和 Python（对于编译器）。运行时阶段仅需要 Python。

```dockerfile filename="Dockerfile"
FROM node:22-bookworm-slim AS build
WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
ENV UV_PYTHON_INSTALL_DIR=/python
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN uv sync --frozen && uv run nx build && rm -rf node_modules

FROM debian:bookworm-slim
WORKDIR /app
COPY --from=build /python /python
COPY --from=build /app /app
ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000
CMD ["sh", "-c", "exec nx start --host 0.0.0.0 --port ${PORT:-8000}"]
```

当基础镜像没有时，`uv` 会获取托管的 Python，这就是构建阶段可以从 Node 镜像开始的原因。 `UV_PYTHON_INSTALL_DIR` 将 Python 放入 `/python` 中。虚拟环境指向它，因此运行时阶段也会复制它。

`npm ci` 在 `nx build` 之前安装 Vite 和客户端软件包。此示例适用于具有 `package-lock.json` 的项目。运行时不使用 `node_modules`，因此构建阶段将其删除。

当主机设置为 1 时，服务器侦听 `$PORT`，否则侦听端口 8000。

## 在反向代理后面

在本地主机上运行 `nx start` 并让 Nginx、Caddy 或平台代理终止 TLS：

```bash
nx start --host 127.0.0.1 --port 8000
```

如果您使用 `SOCKET` 处理程序，请确保代理转发 WebSocket 升级，并且它转发原始主机 - FastAPI 从中构建绝对 URL。

### 在子路径下服务

当应用程序在前缀而不是域根下发布时设置 `useBasePath`：

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useBasePath = "/app"
```

每个公共答案都位于 `/app` 下：页面、客户端导航、资产、服务器操作、API 文档、站点地图和运行状况探测。对 `/` 的请求回答 404。Nexy 接受 `app/`、`/app/` 和 `/app` 作为相同的设置，并将其标准化为 `/app`。

路由文件保留根相对路径。在 `/app/about` 上提供的页面仍然是 `src/routes/about.tsx` 或 `about.nexy`，并且内部路径仍然是 `/about`。 Nexy 仅将前缀添加到写入浏览器的 URL。

配置代理以不变地转发前缀，例如 `/app/...` 到 `http://127.0.0.1:8000/app/...`。 WebSocket 升级需要相同的前缀。 Nexy 在请求到达后将其剥离，因此不需要重写规则。

## 健康检查

<!-- router:fbr,custom -->
添加处理程序文件 `src/routes/api/health.py` 和探测 `/api/health` - 而不是可能渲染缓慢的页面：

```python filename="src/routes/api/health.py"
async def GET():
    return {"status": "ok"}
```
<!-- /router -->

<!-- router:modular -->
添加一个控制器，并探测 `/health/` - 而不是可能渲染缓慢的视图：

```python filename="src/apps/health_controller.py"
from nexy.decorators import Controller


@Controller("/health")
class HealthController:
    async def get(self):
        return {"status": "ok"}
```

将其列在根模块的 `controllers` 中。
<!-- /router -->

### 内置端点

负载均衡器或 Kubernetes 会问两个问题：进程是否处于活动状态，是否可以接收流量？设置 `useHealth`，Nexy 都会回答这两个问题，没有处理程序文件，也没有控制器：

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useHealth = True
```

| 端点 | 答案 200 | 答案 503 |
|---|---|---|
| `GET /health/live` | 当进程回答时 | 从不 |
| `GET /health/ready` | 一旦应用程序开始 | 当它启动时，一旦服务器要求它停止 |

Nexy 保证 `/health/ready` 跟随服务器的启动和关闭。

Nexy 保证两个端点都不在访问日志和 OpenAPI 模式之外。

Nexy 保证两个端点在 `useTrustedHost` 和 `useHTTPSRedirect` 之前应答，因此通过 HTTP 发送到 pod 地址的探测不会被拒绝。

按照惯例，当 `useHealth` 打开时，您将自己的路由保持在 `/health/live` 和 `/health/ready` 关闭状态：Nexy 的端点首先应答。默认情况下，`useHealth` 为 `False`，因此未设置它的项目将保留这两个路径。

您的应用程序负责检查它所依赖的内容：`/health/ready` 报告服务器的生命周期，而不是数据库的状态。

将 Kubernetes `Deployment` 的探针指向它们：

```yaml filename="k8s/deployment.yaml"
apiVersion: apps/v1
kind: Deployment
metadata:
  name: app
spec:
  replicas: 2
  selector:
    matchLabels:
      app: app
  template:
    metadata:
      labels:
        app: app
    spec:
      containers:
        - name: app
          image: registry.example.com/app:1.0
          ports:
            - containerPort: 8000
          livenessProbe:
            httpGet:
              path: /health/live
              port: 8000
            periodSeconds: 10
          readinessProbe:
            httpGet:
              path: /health/ready
              port: 8000
            periodSeconds: 5
```

## 静态托管

每个页面都是 HTML，但 Nexy 假定有一个用于路由和 API 处理程序的服务器。

> [!NOTE]
> 没有 `--static` 构建模式。必须在管道中从 `nx build` 输出生成纯静态导出。

## 清单

- [ ] `nx build` 在 CI 中，对于您希望在服务器上呈现的路由没有警告
- 当路由文件无法加载时，[ ] `nx start` 退出并显示代码 1，并且不启动任何内容
- [ ] `NEXY_ACTION_SECRET` 设置，或 `__nexy__/action.key` 与构建一起保留
- [ ] `useDocs` 留在 `"dev"`，因此生产既不服务于 `/docs` 也不服务于 `/openapi.json`
- [ ] `useTrustedHost` 和 `useHTTPSRedirect` 设置为公共部署
- [ ] `useHealth = True` 当负载均衡器或 Kubernetes 探测应用程序时
- [ ] `__nexy__/` 未提交

## 后续步骤

- [配置](../reference/config.md)：HTTPS、受信任的主机、会话
- [前端](../guides/frontend.md)：Vite 构建什么
- [测试](../guides/testing.md)：在 CI 中运行的命令
