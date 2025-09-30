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


set PLATFORM_NAME=JasperLake
set SILICON_NAME=JasperLake
echo %PLATFORM_NAME%
echo %SILICON_NAME%
call 7z x RoyalPark.7z
call 7z x %PLATFORM_NAME%FspPkg.7z
call 7z x %PLATFORM_NAME%FspBinPkgRel.7z
call 7z x %SILICON_NAME%Silicon.7z
call 7z x %PLATFORM_NAME%Platform.7z
call 7z x %PLATFORM_NAME%SiliconPkg.7z
call 7z x %PLATFORM_NAME%PlatSamplePkg.7z
call 7z x %PLATFORM_NAME%BoardPkg.7z
call 7z x  ClientOneSiliconPkg.7z



mkdir Release
mkdir Release\Intel 
xcopy Intel Release\Intel /E
REM rmdir Release\Intel\ClientOneSiliconPkgPlatSamplePkg\Binaries /S /Q
REM rmdir Release\Intel\LakeFieldPlatSamplePkg\Tools\ToolScripts\BpmGen2 /S /Q
REM rmdir Release\Intel\LakeFieldSiliconPkg\SystemAgent\IntelGraphicsPeim\Binaries /S /Q

call 7z x BinFilesForExternalBuild.7z
if exist C:\Users\dsahu5\PVT\Projects\Win32 (
  if exist %cd%\Edk2\BaseTools\Bin\Win32 (
    rmdir %cd%\Edk2\BaseTools\Bin\Win32 /S /Q
  )
  mkdir %cd%\Edk2\BaseTools\Bin\Win32
  xcopy C:\Users\dsahu5\PVT\Projects\Win32 %cd%\Edk2\BaseTools\Bin\Win32 /E
)
endlocal