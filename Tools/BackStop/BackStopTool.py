import os
import sys

ToolVersionString = "BackStopTool Version = 0.9"
MemoryVendors = [ "Hynix", "Micron", "elpida"]
OEMNames = [ "Acer", "Asus", "Fujitsu", "HuaWei", "Xiaomi", "Toshiba", "Panasonic", "VAIO", "Samsung", "LG", "NEC", "surface", "Quanta", "Compal", "Wistron", "foxconn", "pegatron", "HON HAI", "inventec", "EVGA", "lcfc", "ecs", "Razor", "microstar", "micro star", "gigabyte", "biostar", "AMD", "asrock", "clevo", "byd", "nvidia", "HP", "Dell", "Lenovo", "Apple", "Microsoft", "Google", "FTS", "MSFT"]
IBVNames = [ "Pheonix", "Insyde", "AMI", "BIOSOFT", "America MegaTrend"]
WarningSignals = [ "future","silicon bug", "strap", "silent","step", "stepping","restricted", "internal", "HW", "HW Bug","chicken", " silicon ", "fuse", "http", "hardware", "Workaround", "work around", " WA ", " W/A ","bypass","security","kc","key customer" ,"useless","revert","qdf","sku", "security" , "psirt" , "prt", "brand", "marketing", "branding", "fusing", "qsr"]

RestrictedTechnologies = [] 
CodeNames = []

SpecialChars = ["/","\\"," ",".","-","[", "]"]

SuspectCommitCount = 0

TagBuffer = []
WarningReporter = []
WarningReporterCommits = []
Verbose = 'False'

def get_file_contents(filename, attributes, file_encoding):

	file = open(filename, attributes, encoding=file_encoding)
	file_contents = file.readlines()
	file.close()

	return file_contents

def write_file_contents(filename, attributes, content_lines, verbose):

	with open(filename, attributes) as f:
		for item in content_lines:
			if 'true' in verbose.lower():
				print(item)
			f.write("%s" % item)

def check_line_for_signals( signal_list, line ,signal_name,FoundList,Found, verbose):

	for signal in signal_list:
		for char in SpecialChars:
			if ((char + signal.lower() + char) in line.lower()) or ((signal.lower() + char) in line.lower()) or ((char + signal.lower()) in line.lower()) or (signal.lower()+ "\n" == line.lower()) :
				Found = 1

				if '  --Commit Message Contains '+ signal_name + ': ' + signal + '\n' not in FoundList:
					FoundList.append('  --Commit Message Contains '+ signal_name + ': ' + signal + '\n')
					if 'true' in verbose.lower():
						print(signal)
						print(line)

	return Found, FoundList

def append_warnings(FoundList, WarningBuffer):
	for warning in FoundList:
		if warning not in WarningBuffer:
			WarningBuffer.append(warning)

	return WarningBuffer


def generate_report_content(loglines, verbose):

	#
	# Declarations
	#
	CommitContent = []
	WarningBuffer = []

	ReportText = []
	Found = 0
	IgnoreLine = 0
	SuspectCommitCount = 0
	CommitHash = ""
	FoundList = []
	CommitNumber = 0


	for index, line in enumerate(loglines):
		if "================================================================================" in line and index == 0:
			del WarningBuffer[:]
			del CommitContent[:]
			CommitNumber = 1
			if 'true' in verbose.lower():
				print("Signal found at line: " + str(index+1) + ": 0")
			continue
		if "================================================================================" in line:
			if 'true' in verbose.lower() and CommitNumber != 0:
				print("Commit Number: " + str(CommitNumber) + " end")
				for warning in WarningBuffer:
					print(warning)
			CommitNumber += 1
			if len(WarningBuffer) != 0:
				SuspectCommitCount += 1
				#
				# Add commit hash to report entry
				#
				ReportText.append('*********************************************************************************\n')
				ReportText.append(CommitHash.strip(' '))
				ReportText.append('*********************************************************************************\n')
				ReportText.append('\n')

				#
				# Add IP tags to report entry
				#
				for line in TagBuffer:
					if line in TagBuffer[-1]:
						ReportText.append(line.strip(' ') + '\n')
					else:
						ReportText.append(line.strip(' ') + ', ')
				ReportText.append('\n')
				
				#
				# Add actual commit message content to report entry
				#
				for item in CommitContent:
					if "Changed Files" not in item:
						ReportText.append("  " + item.strip(' '))


				#
				# Add detected errors to report entry
				#
				ReportText.append('\n')
				ReportText.append('+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++\n')
				ReportText.append("Potential Errors Below:\n")
				ReportText.append('\n')

				for warning in WarningBuffer:
					ReportText.append("  " + warning.strip(' '))
					
					#
					# used later for report summary section at bottom of report
					#
					WarningReporter.append("  " + warning.strip(' '))
					WarningReporterCommits.append("  " + CommitHash.strip(' '))
				ReportText.append("\n")

				#
				# Clear report info for current commit before continuing
				#
				del WarningBuffer[:]
				del CommitContent[:]
				Found = 0
			else:
				del CommitContent[:] #Clear commit comment info for commit that did not have any warnings
			IgnoreLine = 1
		if "HSD:" in line:
			IgnoreLine = 1
		if "Signed-off-by:" in line:
			IgnoreLine = 1
		if "Tested-by:" in line:
			IgnoreLine = 1
		if "Test-Verified:" in line:
			IgnoreLine = 1
		if "Reviewed-by:" in line:
			IgnoreLine = 1
		if "Original commit date:" in line:
			IgnoreLine = 1
		if "Reviewed-by:" in line:
			IgnoreLine = 1
#		if "Hsd-es-id:" in line:
#			IgnoreLine = 1
		if "--------------------------------------------------------------------------------" in line:
			IgnoreLine = 1
		if "Author:" in line:
			IgnoreLine = 1
		if "Date:" in line:
			IgnoreLine = 1
		if "IP Tags:" in line:
			IgnoreLine = 1
		if "Reviewed-on:" in line:
			IgnoreLine = 1
		if "Tracker-link:" in line:
			IgnoreLine = 1
		if "Attestation-link:" in line:
			IgnoreLine = 1

		if "Commit:" in line:
			CommitHash = line.strip(' ')
			IgnoreLine = 1

		#
		# Check Commit message line against warning signals
		#
		Found, FoundList = check_line_for_signals( IBVNames, line , 'IBV',FoundList, Found, verbose)
		Found, FoundList = check_line_for_signals( WarningSignals, line , 'Key Word',FoundList, Found, verbose) #todo change Warning to 'Key'
		Found, FoundList = check_line_for_signals( OEMNames, line , 'Oem',FoundList, Found, verbose)
		Found, FoundList = check_line_for_signals( MemoryVendors, line , 'Memory Vendor',FoundList, Found, verbose)
		Found, FoundList = check_line_for_signals( CodeNames, line , 'Code Name',FoundList, Found, verbose)
		Found, FoundList = check_line_for_signals( RestrictedTechnologies, line , 'Restricted Technology',FoundList, Found, verbose)
		if 'true' in verbose.lower():
			print("Signal found at line: " + str(index+1) + ": " + str(Found))
		if Found == 1:
			append_warnings(FoundList, WarningBuffer)
			del FoundList[:]
		if IgnoreLine == 1:
			IgnoreLine = 0
			continue
		CommitContent.append(line.strip(' '))

		if IgnoreLine == 1:
			IgnoreLine = 0
			continue

		if "[Changed Files]" in line:
			del TagBuffer[:] # Clear tag buffer before scanning files changed to identify IPs affected by this commit

		#
		# Get tags from file names in log
		#
		if "PlatSamplePkg" in line:
			if '[PlatformPkg]' not in TagBuffer:
				TagBuffer.append('[PlatformPkg]')

		if "BoardPkg" in line:
			if '[BoardPkg]' not in TagBuffer:
				TagBuffer.append('[BoardPkg]')

		if "SiliconPkg/SystemAgent/MemoryInit" in line:

			if '[MRC]' not in TagBuffer:
				TagBuffer.append('[MRC]')
		if "SiliconPkg/SystemAgent" in line and not ("MemoryInit" in line or "Mrc" in line):
			if '[SA]' not in TagBuffer:
				TagBuffer.append('[SA]')

		if "SiliconPkg/Pch" in line:
			if '[PCH]' not in TagBuffer:
				TagBuffer.append('[PCH]')

		if "SiliconPkg/Cpu" in line:
			if '[CPU]' not in TagBuffer:
				TagBuffer.append('[CPU]')

		if "SiliconPkg/Amt" in line:
			if '[AMT]' not in TagBuffer:
				TagBuffer.append('[AMT]')

		if "SiliconPkg/Tbt" in line:
			if '[TBT]' not in TagBuffer:
				TagBuffer.append('[TBT]')

		if "SiliconPkg/Me" in line:
			if '[ME]' not in TagBuffer:
				TagBuffer.append('[ME]')

		if ".asl" in line or ".ASL" in line:
			if '[ASL]' not in TagBuffer:
				TagBuffer.append('[ASL]')
			
		if len(TagBuffer) == 0 and "SiliconPkg/" in line:
			if '[SiliconPkg]' not in TagBuffer:
				TagBuffer.append('[SiliconPkg]')

		#
		# Copy Commit Line Content for last commit in log
		#
		if len(WarningBuffer) != 0 and loglines[-1] in line:
			if not index == 0:
				if 'true' in verbose.lower() and CommitNumber != 0:
					print("Commit Number: " + str(CommitNumber) + " end")
					for warning in WarningBuffer:
						print(warning)
				if 'true' in verbose.lower():
					print("Last Commit End")
				#
				# Add commit hash to report entry
				#
				ReportText.append('*********************************************************************************\n')
				ReportText.append(CommitHash.strip(' '))
				ReportText.append('*********************************************************************************\n')
				ReportText.append('\n')
				
				#
				# Add IP tags to report entry
				#
				for line in TagBuffer:
					if line in TagBuffer[-1]:
						ReportText.append(line.strip(' ') + '\n')
					else:
						ReportText.append(line.strip(' ') + ', ')
				ReportText.append('\n')
				
				#
				# Add actual commit message content to report entry
				#
				for item in CommitContent:
					if "Changed Files" not in item:
						ReportText.append("  " + item.strip(' '))
				SuspectCommitCount += 1

				#
				# Add detected errors to report entry
				#
				ReportText.append('\n')
				ReportText.append('+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++\n')
				ReportText.append("Potential Errors Below:\n")
				ReportText.append('\n')

				for warning in WarningBuffer:
					ReportText.append("  " + warning.strip(' '))
					
					#
					# used later for report summary section at bottom of report
					#
					WarningReporter.append("  " + warning.strip(' '))
					WarningReporterCommits.append("  " + CommitHash.strip(' '))

				#
				# Clear report info for current commit before continuing
				#
				del WarningBuffer[:]
				del CommitContent[:]

	return SuspectCommitCount, ReportText


if '--v' in sys.argv[1]:
	print(ToolVersionString)
	exit()
#
# Import file content from log
#
loglines = get_file_contents(sys.argv[1], "r", "utf8")
if len(sys.argv) > 2:
	Verbose = sys.argv[2]

#
# Scrub file and generate report
#
SuspectCommitCount, ReportText = generate_report_content(loglines, Verbose)

ReportContent = []


#
# Add in report content from previous processing
#
for line in ReportText:
	ReportContent.append(line)

#
# Report number of suspected issues in summary at end of report
#
ReportContent.append('################################################################################\n')
#ReportContent.append('Report Summary:\n')
ReportContent.append('\n')
ReportContent.append('Report Summary: Backstop found ' + str(SuspectCommitCount) + ' suspect commits for review \n\n')
ReportContent.append('Warnings Found:\n')
for index, warning in enumerate(WarningReporter):
	ReportContent.append(WarningReporterCommits[index][:17])
	ReportContent.append("  " + warning)

#
# Write out to file
#
write_file_contents( "ReportText.txt", 'w', ReportContent, Verbose)
