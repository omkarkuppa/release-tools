# Usage Example.
# git filter-branch -f --msg-filter "python reword.py file.log" WW24_2017..HEAD

import os
import sys

def main():
	SkipLineList = [
		"Author:",
		"Date:",
		"================================================================================",
		"--------------------------------------------------------------------------------",
		"This reverts commit",
		"Attestation-link:",
		"Tracker-link:",
		"https://",
	]

	# Before this script is ran, git filter-branch will update 
	# the GIT_COMMIT environment variable.
	# This commit will be reworded.
	CommitId = os.environ["GIT_COMMIT"]
	CommitLine = "Commit: " + CommitId

	LogFile = open(sys.argv[1], "r")
	LogLines = LogFile.readlines()
	LogFile.close()

	NewCommitMessage = []
	FoundCommit = False

	for line in LogLines:
		# Find the commit
		if not FoundCommit:
			if CommitLine in line:
				FoundCommit = True
			continue

		#
		# CommitId was found parse and create new commit message
		#

		# Skip line if its part of SkipLineList
		if any (s in line for s in SkipLineList):
			continue

		# At the end of Commit Message 
		if "[Changed Files]" in line:
			break

		NewCommitMessage.append(line)

	str = "".join(NewCommitMessage)
	print(str)

if __name__ == '__main__': # pragma: no cover
    main()