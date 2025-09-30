@echo off
REM setlocal EnableDelayedExpansion EnableExtensions

REM setx path "%path%;C:\Program Files\7-Zip"

set PLATFORM_NAME=PantherLake
set SILICON_NAME=PantherLake
echo %PLATFORM_NAME%
echo %SILICON_NAME%

REM Unzip the folders required for the release
call 7z x Intel.7z
call 7z x Edk2.7z
call 7z x Edk2Staging.7z
call 7z x Edk2Platforms.7z
call 7z x Binaries.7z

endlocal