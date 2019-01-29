
::  make a sic only folder from the full folder
::  need to remove the folders(files) as below:
::      BpCommonPkg
::      ClientCommonPkg
::      CometLakeFspBinPkg/Fsp.fd
::      CometLakeFspBinPkg/Fsp.bsf
::      CometLakePlatSamplePkg

@git filter-branch -f --index-filter "git rm -r --quiet --cached --ignore-unmatch - BpCommonPkg ClientCommonPkg CometLakeFspBinPkg/Fsp.fd CometLakeFspBinPkg/Fsp.bsf CometLakePlatSamplePkg" --prune-empty -- --all