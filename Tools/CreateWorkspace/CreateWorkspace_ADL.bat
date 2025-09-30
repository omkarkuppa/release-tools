@echo off
setlocal EnableDelayedExpansion EnableExtensions

setx path "%path%;C:\Program Files\7-Zip"

REM set RemovePackages=FspSdkBuildBase,LakeFieldOpenBoardPkg,MinPlatformPkg,PrepNaturalAlignment,SiPkgBuildBase
REM for %%a in ("%RemovePackages:,=" "%") do (
  REM if exist %%~a.7z (
    REM echo Deleting %%~a.7z
    REM del %%~a.7z
  REM )
REM )


set PLATFORM_NAME=Alderlake
set SILICON_NAME=Alderlake
echo %PLATFORM_NAME%
echo %SILICON_NAME%

REM Unzip the folders required for the release
REM call 7z x ADLS_FspBinPkgVsDbgWithSymbol.7z
REM call 7z x ADLS_FspBinPkgVsRel.7z
REM call 7z x ADLS_FspBinPkgVsRelWithSymbol.7z
REM call 7z x BinFilesForExternalBuild.7z
REM call 7z x Edk2.7z
REM call 7z x Edk2Platforms.7z
call 7z x Intel.7z

REM call 7z x %PLATFORM_NAME%SiliconPkg.7z
REM call 7z x %PLATFORM_NAME%PlatSamplePkg.7z
REM call 7z x %PLATFORM_NAME%BoardPkg.7z
REM call 7z x  ClientOneSiliconPkg.7z

REM mkdir Release
REM mkdir Release\Intel 
REM xcopy Intel Release\Intel /E
REM rmdir Release\Intel\ClientOneSiliconPkgPlatSamplePkg\Binaries /S /Q
REM rmdir Release\Intel\LakeFieldPlatSamplePkg\Tools\ToolScripts\BpmGen2 /S /Q
REM rmdir Release\Intel\LakeFieldSiliconPkg\SystemAgent\IntelGraphicsPeim\Binaries /S /Q

REM call 7z x BinFilesForExternalBuild.7z
REM if exist C:\Users\dsahu5\PVT\Projects\Win32 (
  REM if exist %cd%\Edk2\BaseTools\Bin\Win32 (
    REM rmdir %cd%\Edk2\BaseTools\Bin\Win32 /S /Q
  REM )
  REM mkdir %cd%\Edk2\BaseTools\Bin\Win32
  REM xcopy C:\Users\dsahu5\PVT\Projects\Win32 %cd%\Edk2\BaseTools\Bin\Win32 /E
REM )
endlocal