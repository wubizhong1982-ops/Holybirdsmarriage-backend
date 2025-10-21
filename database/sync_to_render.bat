@echo off
REM Render数据库同步批处理脚本 - Windows版本
REM 使用方法：sync_to_render.bat

setlocal enabledelayedexpansion

echo ============================================================
echo Render数据库同步工具
echo ============================================================
echo 目标数据库: dpg-d3rhu7hr0fns73dlld60-a.oregon-postgres.render.com:5432/holy_marriage_db
echo ============================================================

REM 设置Render数据库连接信息
set RENDER_HOST=dpg-d3rhu7hr0fns73dlld60-a.oregon-postgres.render.com
set RENDER_PORT=5432
set RENDER_DB=holy_marriage_db
set RENDER_USER=root
set RENDER_PASSWORD=LFMnloJTnMZyFY50penoJB62kD0K3TYh

REM 生成时间戳
for /f "tokens=2 delims==" %%a in ('wmic OS Get localdatetime /value') do set "dt=%%a"
set "YY=%dt:~2,2%" & set "YYYY=%dt:~0,4%" & set "MM=%dt:~4,2%" & set "DD=%dt:~6,2%"
set "HH=%dt:~8,2%" & set "Min=%dt:~10,2%" & set "Sec=%dt:~12,2%"
set "timestamp=%YYYY%%MM%%DD%_%HH%%Min%%Sec%"

echo 🔍 测试Render数据库连接...
set PGPASSWORD=%RENDER_PASSWORD%
psql -h %RENDER_HOST% -p %RENDER_PORT% -U %RENDER_USER% -d %RENDER_DB% -c "SELECT version();" >nul 2>&1
if errorlevel 1 (
    echo ❌ Render数据库连接失败
    echo 请检查网络连接和数据库信息
    pause
    exit /b 1
)
echo ✅ Render数据库连接成功

echo.
echo 📤 备份Render数据库...
set "render_backup=render_backup_%timestamp%.sql"
psql -h %RENDER_HOST% -p %RENDER_PORT% -U %RENDER_USER% -d %RENDER_DB% -c "\q" >nul 2>&1
pg_dump -h %RENDER_HOST% -p %RENDER_PORT% -U %RENDER_USER% -d %RENDER_DB% > database\%render_backup%
if errorlevel 1 (
    echo ❌ Render数据库备份失败
    pause
    exit /b 1
)
echo ✅ Render数据库备份成功: database\%render_backup%

echo.
echo 📤 从本地Docker导出数据库...
set "local_backup=local_to_render_%timestamp%.sql"
docker exec holy_marriage_backend_local_postgres pg_dump -U root -d HolyMarriage > database\%local_backup%
if errorlevel 1 (
    echo ❌ 本地数据库导出失败
    pause
    exit /b 1
)
echo ✅ 本地数据库导出成功: database\%local_backup%

echo.
echo ⚠️  警告: 这将覆盖Render数据库的所有数据!
echo 目标数据库: %RENDER_HOST%:%RENDER_PORT%/%RENDER_DB%
set /p confirm="确认继续? (yes/no): "
if /i not "%confirm%"=="yes" (
    echo ❌ 操作已取消
    pause
    exit /b 1
)

echo.
echo 🔄 正在同步数据到Render...
psql -h %RENDER_HOST% -p %RENDER_PORT% -U %RENDER_USER% -d %RENDER_DB% < database\%local_backup%
if errorlevel 1 (
    echo ❌ 数据库同步失败
    pause
    exit /b 1
)

echo ✅ 数据库同步成功!

echo.
echo 🔍 验证同步结果...
psql -h %RENDER_HOST% -p %RENDER_PORT% -U %RENDER_USER% -d %RENDER_DB% -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';" 2>nul
if errorlevel 1 (
    echo ⚠️  验证失败，但数据库可能已同步
) else (
    echo ✅ 数据库同步验证完成
)

echo.
echo 🎉 数据库同步完成!
echo 📁 Render备份文件: %render_backup%
echo 📁 本地备份文件: %local_backup%

pause
