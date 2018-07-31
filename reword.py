import os
import sys

# Author: simon.hsu@intel.com

# Usage Example.
# git filter-branch -f --msg-filter "python reword.py file.log" WW24_2017..HEAD

commit_id = os.environ["GIT_COMMIT"]

logfile = open(sys.argv[1], "r")
loglines = logfile.readlines()
logfile.close()

logtext = []

for line in loglines:
	if "Author:" in line:
		continue
	if "Date:" in line:
		continue
	if "Original commit hash:" in line:
		continue
	if "Original commit date:" in line:
		continue
	if "Change-Id:" in line:
		continue
	if "HSD:" in line:
		continue
	if "Hsd-es-id:" in line:
		continue
	if "================================================================================" in line:
		continue
	if "--------------------------------------------------------------------------------" in line:
		continue
	if "This reverts commit" in line:
		continue
	if "Attestation-link:" in line:
		continue
    if "Tracker-link:" in line:
        continue
    if "https://hsdes.intel.com/" in line:
        continue
	if not line.split():
		continue
	logtext.append(line.strip(' '))

flag = 0
content = []

for line in logtext:
	if flag == 1 and "[Changed Files]" in line:
		break
	if commit_id in line:
		flag = 1
		continue
	if flag == 1:
		content.append(line)
		continue

print "".join(content)