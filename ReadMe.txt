
1.	fetch_log.bat
    •	fetch the commit logs from the repository, only fetch the changes.
    •	It needs 2 arguments. The Range of changes and the branch name.
    •	For example: fetch_log.bat  WW25_2018..HEAD  origin/staging
    •	If you would like to print it in a file, you can add " > staging.log" behind the above command.

2.	reword.bat & reword.py
    •	there is a pair of tool, only needs to execute .bat file. Do the reword work for the git commits.
    •	It needs 2 arguments. The path of reviewed commit logs and the range of changes.
    •	For example: reword.bat  D:\staging.log  WW25_2018..HEAD
    •   the path of reviewd commit logs should be full path instead of relative path.

3.	make_sic.bat:
    •	removes certain folders/files that not necessary for SiC folder.
    •	It need no argument, execute it directly.

4.  fetch_log_ex.bat
    •   extended from "fetch_log.bat", it only needs 1 argument that is the branch name.
    •   it will fetch the log from "origin/master" to "branch name". (origin/master..[branch name])
    •   For example: fetch_log_ex.bat origin/staging
    
The above tools, all needs to execute under the CNL/ICL git folder directly and use Command Line instead of GitBash.

For example: (fetch_log.bat)
    D:\client_sil_code-ccg-cr-cnl-intel>  D:\client_sil_code-ccg-bios-release-tool\fetch_log.bat  WW25_2018..HEAD  origin/staging  >  staging.log
