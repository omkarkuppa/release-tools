
::  make a sic only folder from the full folder
::  need to remove the folders(files) as below:
::      BpCommonPkg
::      IceLakePlatSamplePkg
::      IA32FamilyCpuPkg
::      MinPlatformPkg
::      ClientCommonPkg
::      IceLakeFspBinPkg/Fsp.fd
::      IceLakeFspBinPkg/Fsp.bsf

@git filter-branch -f --index-filter "git rm -r --quiet --cached --ignore-unmatch - BpCommonPkg IceLakePlatSamplePkg IA32FamilyCpuPkg MinPlatformPkg ClientCommonPkg IceLakeFspBinPkg/Fsp.fd IceLakeFspBinPkg/Fsp.bsf" --prune-empty -- --all