# firmware.boot.uefi.iafw.customerenabling.releasenotes_generator
Client BIOS Release Notes Generator

# Silicon/Binary Release Notes Generator
**INTEL CONFIDENTIAL**
**Copyright 2024 Intel Corporation.**

"Silicon_ReleaseNotes_Generator" & "Binary_ReleaseNotes_Generator" is a python script created for Release Notes.

## Supported Client Products

  - PantherLake
  - LunarLake
  - ArrowLake
  - MeteorLake
  - TwinLake

## Prerequisites

- "Silicon_ReleaseNotes_Generator.py" & "Binary_ReleaseNotes_Generator" is currently only supported by Python **3.8** and **3.10**.
- You should be Git folder to run the command where you want to generate Release Notes i.e. OTCShare Customer Repo for Silcion Code.
- Intel Logo ("RN_Intel_Logo.jpg")to be placed in the path where the tool is being run.
- To view the output as 2 separate sections under "Features Added List" and "Features Changed/Modified List",
	comment the function call write_section_in_one_table() and uncomment the call write_section_in_multiple_tables()
- To view the output under 1 section "Features Changed/Modified List",
	un comment the function call write_section_in_one_table() and comment the call write_section_in_multiple_tables()
```
## Running the tool

**Note: remember to change the python path to your own**

Required parameters to run the tool:

-program \<program> ex: ARL-H
-project \<project> ex: ARL

- You can see the available program and project options using 
  ```
For Silicon Release Notes
  C:\python38\python.exe Silicon_releaseNotes_Generator.py -h for Help
OR
For Binary Release Notes  
  C:\python38\python.exe Binary_releaseNotes_Generator.py -h for Help
  ```
-start \<start tag>
-end \<end tag>

Example of how to run the tool:
```
For Silicon Release Notes
  C:\python38\python.exe Silicon_releaseNotes_Generator.py -program ARL-H -project ARL -start ARLH.4341.81 -end ARLH.4341.83
OR
For Binary Release Notes 
  C:\python38\python.exe Binary_releaseNotes_Generator.py -program ARL-H -project ARL -start ARLH.4341.81 -end ARLH.4341.83 
```
**NOTE:**
If you have python installed at a different 
location you can just change the **Python executable path:** ```C:\python38\python.exe``` to your specific location.

### Providing the ingredient versions

1. The `program.json` file should be edited to input your specific data. Find bellow an example of how the Json looks like.

    ```json
    {
         "ARL-S": {
        "name": "ArrowLake",
        "program_name": "ARL-S",
        "project_name": "ARL",
        "project_title": "ArrowLake",
        "tags": "ARLS",
        "Repos": {
            "production": {
                "url": "https://api.github.com/repos/otcshare/CCG-ARL-S-Generic-Full",
                "branch": "master"
            },
            "staging": {
                "url": "https://api.github.com/repos/intel-innersource/firmware.boot.uefi.iafw.customerenabling.arl-s-generic-full",
                "branch": "master"
            },
            "Internal Platform": {
                "url": "https://api.github.com/repos/intel-restricted/firmware.boot.uefi.iafw.intel",
                "branch": "platform/arrowlake_s_program"
            },
            "Internal Edk2": {
                "url": "https://api.github.com/repos/intel-restricted/firmware.boot.uefi.iafw.externalmirror.edk2",
                "branch": "platform/arrowlake_s_program"
            },
            "Internal Edk2 Platforms": {
                "url": "https://api.github.com/repos/intel-restricted/firmware.boot.uefi.iafw.externalmirror.edk2-platforms",
                "branch": "platform/arrowlake_s_program"
            },
            "External Edk2": {
                "url": "https://api.github.com/repos/tianocore/edk2",
                "branch": "FceFmmt2022"
            },
            "External Edk2 Platforms": {
                "url": "https://api.github.com/repos/tianocore/edk2-platforms",
                "branch": "FceFmmt2022"
            },
            "Edk2 Staging": {
                "url": "https://api.github.com/repos/tianocore/edk2-staging",
                "branch": "FceFmmt2022"
            }
        }
    
    }
    ```

## Output files

"Silicon_releaseNotes_Generator" & "Binary_releaseNotes_Generator" is capable of generating ```.docx``` Release Notes which needs to be convereted to PDF and then can be uploaded in OTCSHare customer GitHub Repo.
