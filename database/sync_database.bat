@echo off
REM 数据库同步批处理脚本 - Windows版本
REM 使用方法：
REM   导出: sync_database.bat export
REM   恢复: sync_database.bat restore backup_file.sql

setlocal enabledelayedexpansion

if "%1"=="export" goto export
if "%1"=="restore" goto restore
goto usage

:export
echo ============================================================
echo 从本地Docker导出数据库
echo ============================================================

REM 检查本地PostgreSQL容器是否运行
docker ps --filter name=holy_marriage_backend_local_postgres --format "table {{.Names}}\t{{.Status}}" | findstr "holy_marriage_backend_local_postgres" >nul
if errorlevel 1 (
    echo ❌ 本地PostgreSQL容器未运行，请先启动:
    echo    docker-compose -f docker-compose.local.yml up -d postgres
    pause
    exit /b 1
)

REM 生成时间戳
for /f "tokens=2 delims==" %%a in ('wmic OS Get localdatetime /value') do set "dt=%%a"
set "YY=%dt:~2,2%" & set "YYYY=%dt:~0,4%" & set "MM=%dt:~4,2%" & set "DD=%dt:~6,2%"
set "HH=%dt:~8,2%" & set "Min=%dt:~10,2%" & set "Sec=%dt:~12,2%"
set "timestamp=%YYYY%%MM%%DD%_%HH%%Min%%Sec%"

set "backup_file=local_database_backup_%timestamp%.sql"
set "dump_file=local_database_backup_%timestamp%.dump"

echo 🔄 导出数据库到 %backup_file%...
docker exec holy_marriage_backend_local_postgres pg_dump -U root -d HolyMarriage > database\%backup_file%
if errorlevel 1 (
    echo ❌ 导出失败
    pause
    exit /b 1
)

echo 🔄 导出数据库到 %dump_file% (自定义格式)...
docker exec holy_marriage_backend_local_postgres pg_dump -U root -d HolyMarriage -Fc > database\%dump_file%
if errorlevel 1 (
    echo ❌ 导出失败
    pause
    exit /b 1
)

echo ✅ 数据库导出成功!
echo 📁 SQL格式: database\%backup_file%
echo 📁 自定义格式: database\%dump_file%

echo.
echo 📋 下一步操作:
echo 1. 将备份文件传输到生产服务器:
echo    scp database\%backup_file% user@production-server:/tmp/
echo    scp database\%dump_file% user@production-server:/tmp/
echo 2. 在生产服务器上运行恢复命令:
echo    python database/sync_database.py restore %backup_file%

pause
goto end

:restore
if "%2"=="" goto usage

set "backup_file=%2"
echo ============================================================
echo 在生产环境恢复数据库
echo ============================================================

REM 检查生产PostgreSQL容器是否运行
docker ps --filter name=holy_marriage_backend_production_postgres --format "table {{.Names}}\t{{.Status}}" | findstr "holy_marriage_backend_production_postgres" >nul
if errorlevel 1 (
    echo ❌ 生产PostgreSQL容器未运行，请先启动:
    echo    docker-compose -f docker-compose.production.yml up -d postgres
    pause
    exit /b 1
)

if not exist "database\%backup_file%" (
    echo ❌ 备份文件不存在: database\%backup_file%
    pause
    exit /b 1
)

echo 📁 使用备份文件: database\%backup_file%
echo.
echo ⚠️  警告: 这将覆盖生产数据库的所有数据!
set /p confirm="确认继续? (yes/no): "
if /i not "%confirm%"=="yes" (
    echo ❌ 操作已取消
    pause
    exit /b 1
)

REM 检查文件格式并选择恢复方式
echo %backup_file% | findstr /i "\.dump$" >nul
if errorlevel 1 (
    echo 🔄 使用SQL格式恢复...
    docker exec -i holy_marriage_backend_production_postgres psql -U debug -d holy_marriage_backend < database\%backup_file%
) else (
    echo 🔄 使用自定义格式恢复...
    docker exec -i holy_marriage_backend_production_postgres pg_restore -U debug -d holy_marriage_backend --clean --if-exists < database\%backup_file%
)

if errorlevel 1 (
    echo ❌ 恢复失败
    pause
    exit /b 1
)

echo ✅ 数据库恢复成功!

echo.
echo 🔍 验证恢复结果...
docker exec holy_marriage_backend_production_django python manage.py showmigrations
if errorlevel 1 (
    echo ⚠️  验证失败，但数据库可能已恢复
) else (
    echo ✅ 数据库同步完成!
)

pause
goto end

:usage
echo 使用方法:
echo   %0 export                    - 从本地Docker导出数据库
echo   %0 restore backup_file.sql   - 在生产环境恢复数据库
echo.
echo 示例:
echo   %0 export
echo   %0 restore local_database_backup_20241201_143000.sql
pause
goto end

:end
