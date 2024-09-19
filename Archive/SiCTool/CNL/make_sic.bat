
::  make a sic only folder from the full folder
::  need to remove the folders(files) as below:
::      BaseToolsWin32
::      Edk2
::      Intel/BpCommonPkg
::      Intel/CannonLakePlatSamplePkg
::      Intel/IA32FamilyCpuPkg
::      Intel/MinPlatformPkg
::      Intel/ClientCommonPkg
::      Intel/CannonLakeFspBinPkg/Fsp.fd
::      Intel/CannonLakeFspBinPkg/Fsp.bsf
::      BpCommonPkg
::      CannonLakePlatSamplePkg
::      IA32FamilyCpuPkg
::      MinPlatformPkg
::      ClientCommonPkg
::      CannonLakeFspBinPkg/Fsp.fd
::      CannonLakeFspBinPkg/Fsp.bsf

@git filter-branch -f --index-filter "git rm -r --quiet --cached --ignore-unmatch - BaseToolsWin32 Edk2 Intel/BpCommonPkg Intel/CannonLakePlatSamplePkg Intel/IA32FamilyCpuPkg Intel/MinPlatformPkg Intel/ClientCommonPkg Intel/CannonLakeFspBinPkg/Fsp.fd Intel/CannonLakeFspBinPkg/Fsp.bsf BpCommonPkg CannonLakePlatSamplePkg IA32FamilyCpuPkg MinPlatformPkg ClientCommonPkg CannonLakeFspBinPkg/Fsp.fd CannonLakeFspBinPkg/Fsp.bsf" --prune-empty -- --all