# Dockerfile.render - 专门用于Render部署

# 使用 uv 包管理器的官方镜像作为构建阶段的基础镜像，给这个阶段命名为 python-build-stage，用于多阶段构建
FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim AS python-build-stage

# 编译 Python 字节码；使用复制模式链接包，而不是符号链接；禁用 Python 下载，使用系统 Python
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=0

# 定义构建参数，设置应用主目录为 /app
ARG APP_HOME=/app

# 切换到应用程序根目录
WORKDIR ${APP_HOME}

#  安装编译工具链，不安装推荐包，减少镜像大小；libpq-dev: PostgreSQL 开发库；清理 apt 缓存，减少镜像大小
RUN apt-get update && apt-get install --no-install-recommends -y \
  build-essential \
  libpq-dev \
  && rm -rf /var/lib/apt/lists/*

# 第一次安装依赖，uv sync --locked: 使用锁定的依赖版本安装，只安装依赖包，项目代码还没复制进来
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --no-dev

# 将项目代码复制到容器内
COPY . ${APP_HOME}

# 第二次安装依赖，uv sync --locked: 使用锁定的依赖版本安装，安装依赖包 + 项目本身
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-dev

# 生产阶段基础镜像
FROM python:3.13-slim-bookworm AS python-run-stage

# 定义构建参数，设置应用主目录为 /app
ARG APP_HOME=/app
WORKDIR ${APP_HOME}

# 创建Django系统用户，创建系统用户 django 并加入 django 组
RUN addgroup --system django && adduser --system --ingroup django django

# 安装运行时依赖， PostgreSQL 客户端库，gettext: 国际化工具，用于 Django 的翻译功能。apt-get purge --auto-remove: 自动移除不需要的包
RUN apt-get update && apt-get install --no-install-recommends -y \
  libpq-dev \
  gettext \
  && apt-get purge -y --auto-remove -o APT::AutoRemove::RecommendsImportant=false \
  && rm -rf /var/lib/apt/lists/*

# 从构建阶段复制应用程序，设置文件所有者为 django 用户
COPY --from=python-build-stage --chown=django:django ${APP_HOME} ${APP_HOME}

# 创建媒体目录，设置整个应用目录的所有者为 django 用户
RUN mkdir -p ${APP_HOME}/holy_marriage_backend/media
RUN chown django:django ${APP_HOME}

# 将虚拟环境的 bin 目录添加到 PATH，确保能找到 Python 包
ENV PATH="/app/.venv/bin:$PATH"

# 切换到 django 用户
USER django

# 编译 Django 的翻译文件（.po 文件编译为 .mo 文件）
RUN DATABASE_URL="" \
  DJANGO_SETTINGS_MODULE="config.settings.test" \
  python manage.py compilemessages

# 暴露端口，Render 使用 PORT 环境变量
EXPOSE $PORT

# 启动命令，支持通过 CRON_COMMAND 环境变量执行自定义命令（用于 Cron Job）
# 如果设置了 CRON_COMMAND，则执行该命令；否则执行正常的 Web 服务启动流程
CMD ["sh", "-c", "if [ -n \"$CRON_COMMAND\" ]; then $CRON_COMMAND; else python manage.py collectstatic --noinput && python database/create_admin_user.py && gunicorn config.wsgi --bind 0.0.0.0:${PORT:-8000} --chdir=/app; fi"]
