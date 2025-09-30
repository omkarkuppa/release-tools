@echo off
SET DIR_TESTBUILD="%cd%"

REM Extract the binary files required for BIOS build
call cd /D %DIR_TESTBUILD%
echo "Extract binaries required for BIOS build . . ."
call 7z x BinFilesForExternalBuild.7z

REM Substitute the directory to a virtual drive J
call subst J: %DIR_TESTBUILD%
REM Move to the folder with build scripts for JSL platform
call cd /D J:\Intel\JasperLakeBoardPkg

echo "Release Build For Jasper Lake . . ."
REM Start the release build
call cln.bat  
call prep.bat jsp r 
call bld.bat

REM Delete the virtual drive J
call subst J: /D
