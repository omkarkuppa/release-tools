
:: argument 1: the path of git commit logs. (e.g. D:\staging.log)
:: argument 2: range of changes. (e.g. WW25_2018..HEAD)

:: example: reword.bat D:\staging.log WW25_2018..HEAD

@setlocal EnableDelayedExpansion

@set Path=C:\Python27;%Path%

@set "reword_py=%~dp0"
@set "reword_py=%reword_py:\=\\\%"

@set "staging_log=%1"
@set "staging_log=%staging_log:\=\\\%"

@if "%1" equ "" (
    echo,please make sure the path of log.
    exit /B 80000001
)

@if "%2" equ "" (
    echo,please provide the tag of latest. ^(e.g. WW25_2018^)
    exit /B 80000002
)

@git filter-branch -f --msg-filter "python %reword_py%reword.py %staging_log%" -- --all %2