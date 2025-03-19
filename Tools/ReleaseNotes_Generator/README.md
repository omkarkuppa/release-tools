# firmware.boot.uefi.iafw.customerenabling.releasenotes_generator
Client BIOS Release Notes Generator

# Silicon/Binary Release Notes Generator
**INTEL CONFIDENTIAL**
**Copyright 2025 Intel Corporation.**

"ReleaseNotes_Generator" is a python script created to generate Release Notes.

## Supported Client Products

  - PantherLake
  - WildcatLake
  
## Prerequisites

- "ReleaseNotes_Generator.py" is currently only supported by Python **3.8** and **3.10**.
- The silicon release notes will **only** have the details of commits that contains hsds number in the commit message. All other commits are discarded
- You should be Git folder to run the command where you want to generate Release Notes i.e. OTCShare Customer Repo for Silcion Code.

## Running the tool

**Note: remember to change the python path to your own**
Required parameters to run the tool:

-start \<start tag>
-end \<end tag>

Example of how to run the tool:

- In terminal, change directory to the git folder of Generic-Full/Generic-Binaries
- For Silicon/Binary Release Notes run 
  C:\python38\python.exe <path to ReleaseNotes_Generator.py>\ReleaseNotes_Generator.py -start <start tag> -end <end tag>
  Ex: C:\python38\python.exe <path to ReleaseNotes_Generator.py>\ReleaseNotes_Generator.py -start ARLH.4341.81 -end ARLH.4341.83
- output docx file will be created in the same folder

**NOTE:**
If you have python installed at a different 
location you can just change the **Python executable path:** ```C:\python38\python.exe``` to your specific location.

### Providing the ingredient versions

1. The <program name>.yaml under Platforms folder should be should be edited to input your specific data. 

## Output files

"ReleaseNotes_Generator" is capable of generating ```.docx``` Release Notes which needs to be convereted to PDF and then can be uploaded in OTCSHare customer GitHub Repo.

## Error messages and resolution

1. **Error message**
	<component name> not found in the predefined list. Follow readme for the instructions
   **Cause and Resolution**
	In the script, ip_sections defines the section header name for a component.
	If any new component is found, we should add the component and corresponding header name in the variable and run the script again

## Revision history and fixes
 **Updates on release notes generator (0.9)**
	1. Fixed issue "empty table is displayed when there are no bugs in the commits"   
	2. Fixed issue "script throws error if multiple hsds are present in the commit"   
	3. delete temp_rn.log   
	4. changed title from "features changed/modified" to "issues fixed"       
	5. remove "list" in headings    
	6. Added "known issues" page as a place holder    
	7. Added the column "as of version"     
	8. Removed commits containing daily versions and doxygen commits  
	9. Updated ip_sections fields
	10. Updated version to 0.9
	11. Added "ip_sections" for Security, FSP and TCSS.
 **Updates on release notes generator (1.0)**
	1. Added code to differentiate commits into multiple tables 'Features Added','Features Changed/Modified','Features Deprecated/Removed','Issues Fixed' based on hsd
	2. Moved IP sections under above tables
	3. Updated kit contents as per PTL
	4. Updated titles and format
	5. Removed unused code
	6. Updated readme
	