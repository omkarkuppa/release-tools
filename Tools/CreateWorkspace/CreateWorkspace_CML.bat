@echo off
setlocal EnableDelayedExpansion EnableExtensions

setx path "%path%;C:\Program Files\7-Zip"

set RemovePackages=FspSdkBuildBase,LakeFieldOpenBoardPkg,MinPlatformPkg,PrepNaturalAlignment,SiPkgBuildBase
for %%a in ("%RemovePackages:,=" "%") do (
  if exist %%~a.7z (
    echo Deleting %%~a.7z
    del %%~a.7z
  )
)


set PLATFORM_NAME=CometLake
set SILICON_NAME=CometLake
echo %PLATFORM_NAME%
echo %SILICON_NAME%
call 7z x RoyalPark.7z
call 7z x %PLATFORM_NAME%FspPkg.7z
call 7z x %PLATFORM_NAME%FspBinPkg.7z
call 7z x %SILICON_NAME%Silicon.7z
call 7z x %PLATFORM_NAME%Platform.7z
call 7z x %PLATFORM_NAME%SiliconPkg.7z
call 7z x %PLATFORM_NAME%PlatSamplePkg.7z

REM mkdir Release
REM mkdir Release\Intel 
REM xcopy Intel Release\Intel /E
xcopy CometLakeFspPkg Intel\CometLakeFspPkg /E
xcopy CometLakeFspBinPkg Intel\CometLakeFspBinPkg /E
REM xcopy Intel Release\Intel /E
rmdir Intel\CometLakeSamplePkg\Binaries /S /Q
rmdir Intel\CometLakePlatSamplePkg\Tools\ToolScripts\BpmGen2 /S /Q
rmdir Intel\CometLakeSiliconPkg\SystemAgent\IntelGraphicsPeim\Binaries /S /Q


endlocal