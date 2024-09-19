
:: arguments 1: branch name. (e.g. origin/staging)

:: example1: D:\fetch_log_ex.bat origin/staging
:: example2: D:\fetch_log_ex.bat origin/staging >> staging.log

@call %~dp0fetch_log.bat origin/master..%1 %1