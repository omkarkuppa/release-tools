
::  make a sic only folder from the full folder
::  need to remove the folders(files) as below:
::      BpCommonPkg
::      ClientCommonPkg
::      LakefieldFspBinPkg/Fsp.fd
::      LakefieldFspBinPkg/Fsp.bsf
::      LakefieldPlatSamplePkg

@git filter-branch -f --index-filter "git rm -r --quiet --cached --ignore-unmatch - BpCommonPkg ClientCommonPkg CryptoPkg LakeFieldFspBinPkg/Fsp.fd LakeFieldFspBinPkg/Fsp.bsf LakeFieldPlatSamplePkg" --prune-empty -- --all