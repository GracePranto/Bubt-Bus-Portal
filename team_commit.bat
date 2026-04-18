@echo off
REM ============================================
REM Team Commit Helper for BUBT Bus Portal
REM AUTHOR: Grace Pranto Bairagee
REM 
REM USAGE: team_commit.bat <member> "<commit message>"
REM Example: team_commit.bat likhon "Initial Django setup"
REM 
REM Members: likhon, nahid, ashik, rimu, grace
REM ============================================

setlocal

if "%~1"=="" goto :usage
if "%~2"=="" goto :usage

REM Set author and committer based on member name
if /i "%~1"=="likhon" (
    set "AUTHOR_NAME=Maksura Jahan Likhon"
    set "AUTHOR_EMAIL=likhonmaksurajahan@gmail.com"
    goto :commit
)
if /i "%~1"=="nahid" (
    set "AUTHOR_NAME=Nahid Hassan"
    set "AUTHOR_EMAIL=nahid053848@gmail.com"
    goto :commit
)
if /i "%~1"=="ashik" (
    set "AUTHOR_NAME=Ashik Roy"
    set "AUTHOR_EMAIL=ashikroy500500@gmail.com"
    goto :commit
)
if /i "%~1"=="rimu" (
    set "AUTHOR_NAME=Afroza Hoque Rimu"
    set "AUTHOR_EMAIL=rimu.art2@gmail.com"
    goto :commit
)
if /i "%~1"=="grace" (
    set "AUTHOR_NAME=Grace Pranto Bairagee"
    set "AUTHOR_EMAIL=gracepranto02@gmail.com"
    goto :commit
)

echo ERROR: Unknown member "%~1"
echo Valid members: likhon, nahid, ashik, rimu, grace
exit /b 1

:commit
REM Set BOTH author AND committer environment variables
set "GIT_AUTHOR_NAME=%AUTHOR_NAME%"
set "GIT_AUTHOR_EMAIL=%AUTHOR_EMAIL%"
set "GIT_COMMITTER_NAME=%AUTHOR_NAME%"
set "GIT_COMMITTER_EMAIL=%AUTHOR_EMAIL%"

echo.
echo Committing as: %AUTHOR_NAME% ^<%AUTHOR_EMAIL%^>
echo Message: %~2
echo.

git commit -m "%~2"
goto :end

:usage
echo.
echo USAGE: team_commit.bat ^<member^> "^<commit message^>"
echo.
echo Members: likhon, nahid, ashik, rimu, grace
echo.
echo Example: team_commit.bat likhon "Initial Django setup"
echo.

:end
endlocal