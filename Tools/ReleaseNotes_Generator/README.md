# firmware.boot.uefi.iafw.customerenabling.releasenotes_generator
Client BIOS Release Notes Generator

# Silicon/Binary Release Notes Generator
**INTEL CONFIDENTIAL**
**Copyright 2024 Intel Corporation.**

"ReleaseNotes_Generator" is a python script created to generate Release Notes.

## Supported Client Products

  - PantherLake
  - LunarLake
  - ArrowLake
  - MeteorLake
  - TwinLake

## Prerequisites

- "ReleaseNotes_Generator.py" is currently only supported by Python **3.8** and **3.10**.
- The silicon release notes will **only** have the details of commits that contains hsds number in the commit message. All other commits are discarded
- You should be Git folder to run the command where you want to generate Release Notes i.e. OTCShare Customer Repo for Silcion Code.
- To view the output as 2 separate sections under "Features Added List" and "Features Changed/Modified List",
	comment the function call write_section_in_one_table() and uncomment the call write_section_in_multiple_tables()
- To view the output under 1 section "Features Changed/Modified List",
	un comment the function call write_section_in_one_table() and comment the call write_section_in_multiple_tables()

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
