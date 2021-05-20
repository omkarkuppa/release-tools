
::  make a sic only folder from the full folder
::  need to remove the folders(files) as below:
::      BluetoothPkg
::      BpCommonPkg
::      TigerLakePlatSamplePkg
::      ClientCommonPkg
::      TigerLakeBoardPkg
::      ClientCommonPkg
::      TigerLakeOpenBoardPkg
::      TigerLakeFspBinPkg/Fsp.fd
::      TIgerLakeFspBinPkg/Fsp.bsf

@git filter-branch -f --index-filter "git rm -r --quiet --cached --ignore-unmatch - BluetoothPkg BpCommonPkg ClientCommonPkg JasperLakeBoardPkg JasperLakePlatSamplePkg JasperLakeOpenBoardPkg" --prune-empty -- --all
