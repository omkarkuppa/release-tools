import os
import sys
import argparse
import json
import re
from enum import Enum

ToolVersion = 0.91

SkipLineList = [
	'HSD:',
	'Signed-off-by:',
	'Tested-by:',
	'Test-Verified:',
	'Reviewed-by:',
	'Original commit date:',
	'IP Tags:',
	'Reviewed-on:',
	'Author:',
	'Date:',
	'--------------------------------------------------------------------------------',
	'This reverts commit',
	'Attestation-link:',
	'Tracker-link:'
]

class IpSection(Enum):
	Header = 0
	Tag = 1 
	PathTrigger = 2

	def GetIpSections(program_expand):
		'''
		Get Ip sections.

		Args:
			program_expand(in): Full Program Name
		return:
			ip_sections: ip section array for program
		'''
		# Same as Release Notes tool.
		#
		# Entry format [['Section Header','Tag',['Path Trigger1', 'Path Trigger2']]
		#
		ip_sections = [['System Agent','[SA]',['SystemAgent']], \
						['Pch','[PCH]',['Pch']], \
						['MRC','[MRC]',['SystemAgent/MemoryInit','IpBlock/MemoryInit']], \
						['CPU','[CPU]',['Cpu']], \
						['AMT','[AMT]',['Amt']], \
						['GPIO','[GPIO]',['Gpio']], \
						['ThunderBolt','[TBT]',['Tbt']], \
						['Type C SubSystem','[TCSS]',['Tcss']], \
						['Management Engine','[ME]',['IpBlock/Me/']], \
						['SiliconPkg','[SiliconPkg]',['ClientOneSiliconPkg']], \
						[program_expand + 'BoardPkg','[BoardPkg]',[program_expand + 'BoardPkg']], \
						['Asl','[ASL]',['.asl', '.ASL']]]
		
		return ip_sections

def AddTagBaseOffChangedFile(line, TagBuffer, ProgramName):
	'''
	Add Tag commit base off changed file

	Args:
		line(in): Commit line that has change file path
		TagBuffer(in/out): Buffer of tags for commit
		ProgramName(in): Program Name
	'''
	for Ip in IpSection.GetIpSections(ProgramName):
		for PathTrigger in Ip[IpSection.PathTrigger.value]:
			if PathTrigger.lower() in line.lower():
				if Ip[IpSection.Tag.value] not in TagBuffer:
					TagBuffer.append(Ip[IpSection.Tag.value])
				continue


def CheckLineForWarning (WarningJson, Line, FoundList, Verbose, ChangeFileLine):
	'''
	Check line for warnings

	Args:
		Warning[in]: Warning Json
		Line[in]: Line to check if there a warning
		FoundList[in/out]: Append new warning found to the list
		Verbose[in]: Provide more detail output
		ChangeFileLine[in]: is it a change file line
	return:
		FoundWarning: True if warning keyword was founded, else False
		MarkKeyword: String of warning keyword marked
	'''
	FoundWarning = False

	# Create string of all whitespace
	# We will add '^' same position as keywords are found.
	MarkKeyword = ' ' * len(Line) + '\n'

	for WarningList in WarningJson["Warnings"]:
		for Warning in WarningList["List"]:
			if ChangeFileLine and Warning["SearchFilePath"] == False:
				continue

			# Use finditer to find all Warning Keyword
			SearchWarning = re.compile("\\b" + Warning["Keyword"] + "|" + Warning["Keyword"] +"\\b", re.RegexFlag.IGNORECASE | re.RegexFlag.MULTILINE)

			IsKeywordFound = False
			for FoundKeyword in SearchWarning.finditer(Line):
				IsKeywordFound = True
				MarkKeyword = MarkKeyword[:FoundKeyword.start()] + "^"*(FoundKeyword.end()-FoundKeyword.start()) + MarkKeyword[FoundKeyword.end():]
				if Verbose:
					print(Warning["Keyword"])
					print(Line)
			
			if IsKeywordFound:
				FoundWarning =  True
				FoundList.append('--Commit Message Contains '+ WarningList["Type"] + ': ' + Warning["Keyword"] + '\n')

	return FoundWarning, MarkKeyword

def AppendWarning(FoundList, WarningBuffer):
	'''
	Add warning to Buffer

	Args:
		FoundList[in]: List of Warning that were found
		WarningBuffer[in/out]: List of warning
	'''
	for warning in FoundList:
		if warning not in WarningBuffer:
			WarningBuffer.append(warning)

def AddCommitToReport (ReportText, WarningBuffer, CommitBuffer, CommitId, TagBuffer, WarningReport):
	'''
	Add Commit to Report that we found a warning/tag issue

	Args:
		ReportText[in/out]: Report
		WarningBuffer[in]: Warning found
		CommitBuffer[in]: Commit message
		CommitId[in]: Commit ID
		TagBuffer[in]: Tags that should be added
		WarningReport[in/out]: Warning report
	'''
	#
	# Add commit hash to report entry
	#
	ReportText.append('*********************************************************************************\n')
	ReportText.append(CommitId)
	ReportText.append('*********************************************************************************\n')
	ReportText.append('\n')

	#
	# Add IP tags to report entry
	#
	for line in TagBuffer:
		if line in TagBuffer[-1]:
			ReportText.append(line + '\n')
		else:
			ReportText.append(line + ', ')
	ReportText.append('\n')
	
	#
	# Add actual commit message content to report entry
	#
	for item in CommitBuffer:
		ReportText.append("  " + item)

	#
	# Add detected errors to report entry
	#
	ReportText.append('\n')
	ReportText.append('+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++\n')
	ReportText.append("Potential Errors Below:\n")
	ReportText.append('\n')

	for warning in WarningBuffer:
		ReportText.append("  " + warning)
		
		#
		# used later for report summary section at bottom of report
		#
		WarningReport.append("  " + CommitId[:15] + "    "+ warning)
	ReportText.append("\n")

def GenerateReportContent(LogLines, WarningJson, Verbose, ProgramName):
	'''
	Generate Report Content

	Args:
		LogLines[in]: Commit Log 
		WarningsJson[in]: Warning Lists in JSON
		Verbose[in]: Provide more detail output
		ProgramName[in]: Program Name
	return:
		ReportText: Report text
	'''
	ReportText = []
	CommitBuffer = []
	WarningBuffer = []
	TagBuffer = []
	WarningReport = []
	CommitId = ''
	CommitNum = 0
	SuspectCommitCount = 0

	FoundWarningList = []
	FoundWarning = False
	ChangeFileLine = False

	for index, line in enumerate(LogLines):
		# Found next Commit or last line of log
		if "================================================================================" in line or index == len(LogLines)-1:
			CommitNum += 1

			# if previous commit had warning then add it to report
			if len(WarningBuffer) != 0:
				SuspectCommitCount += 1
				AddCommitToReport (ReportText, WarningBuffer, CommitBuffer, CommitId, TagBuffer, WarningReport)

			# clear buffers
			CommitBuffer.clear()
			WarningBuffer.clear()
			TagBuffer.clear()
			ChangeFileLine = False
			continue
		
		# Get Commit ID
		if "Commit:" in line:
			CommitId = line.strip(' ')
			continue

		# Skip line if its part of list
		if any (s in line for s in SkipLineList):
			continue

		#Skip looking at file pathnames
		if "Changed Files" in line:
			ChangeFileLine = True

		if ChangeFileLine:
			AddTagBaseOffChangedFile(line, TagBuffer, ProgramName)
		

		FoundWarning, MarkKeyword = CheckLineForWarning ( WarningJson, line, FoundWarningList, Verbose, ChangeFileLine)
		
		CommitBuffer.append(line)
		if FoundWarning:
			AppendWarning(FoundWarningList, WarningBuffer)
			FoundWarning = False
			FoundWarningList.clear()
			CommitBuffer.append(MarkKeyword)

	#
	# Report number of suspected issues in summary at end of report
	#
	ReportText.append('################################################################################\n')
	ReportText.append('\n')
	ReportText.append('Report Summary: Backstop found ' + str(SuspectCommitCount) + ' suspect commits for review \n\n')
	ReportText.append('Warnings Found:\n')
	ReportText.extend(WarningReport)

	return ReportText

def ParseArgs ():
	'''
	Parse command line arguments

	Return:
		ArgumentParser: Argument Parser
	'''
	parser = argparse.ArgumentParser ("Back Stop Tool v{}".format(ToolVersion))
	parser.add_argument ("CommitLogPath", help="Commit Log File Path")
	# Need to tag BoardPkg
	parser.add_argument ("ProgramName", help="Program Name ex. MeteorLake. Need to tag BoardPkg.")
	parser.add_argument ("-o", "--Output", help="Output File Path", default="ReportText.txt")
	parser.add_argument ("-v", "--Verbose", help="Provide more detail output", action='store_true')
	
	return parser.parse_args ()

def main ():
	args = ParseArgs ()

	#
	# Open Commit Log
	#
	with open(args.CommitLogPath, "r", encoding="utf8") as f:
		LogLines = f.readlines ()
	#
	# Open Warning Json
	#	
	ToolPath = os.path.dirname(os.path.abspath(sys.argv[0]))
	JsonPath = os.path.join(ToolPath, 'Warnings.json')
	with open (JsonPath, "r") as f:
		WarningsJson = json.load(f)

	#
	# Scrub file and generate report
	#
	ReportText = GenerateReportContent(LogLines, WarningsJson, args.Verbose, args.ProgramName)

	#
	# Write report to file
	#
	Report = "".join(ReportText)

	with open(args.Output, "w") as f:
		f.write(Report)
		
	if args.Verbose:
		print(Report)

if __name__ == "__main__":
    main ()