@echo off
SET DIR_TESTBUILD="%cd%"

REM Extract the binary files required for BIOS build
REM call cd /D %DIR_TESTBUILD%
echo "Extract binaries required for BIOS build . . ."
call 7z x BinFilesForExternalBuild.7z -r
call 7z x InternalValidaton.7z -r

REM Substitute the directory to a virtual drive J
REM call subst J: %DIR_TESTBUILD%
REM Move to the folder with build scripts for JSL platform
call cd \Intel\MeteorLakeBoardPkg

echo "Release Build For Arrow Lake S . . ."
REM Start the release build
call cln.bat  
call prep.bat mts r 
call bld.bat

REM Delete the virtual drive J
REM call subst J: /D
