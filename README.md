# CCG Customer Enabling Release Tools

Welcome to the CCG Customer Enabling Release Tools repository. This toolset is designed to streamline and enhance the release process for our customers. Below is a detailed description of each tool included in this set.

## Prerequisite
1. Install [7zip](https://www.7-zip.org/download.html)
2. Download require python modules. [Proxy info](https://wiki.ith.intel.com/display/proxy/Windows+Proxy+Environment+Variables)
```
set PIP_PROXY=PlaceProxyHere
py -m pip install -r requirements.txt
```
3. Create workspace
4. Download CrTools
```
edkrepo clone \path\to\workspace CrTools
```
5. Copy UserConfig_template.yaml and rename to UserConfig.yaml
6. Update UserConfig.yaml
7. Vscode setting for unittesting
```json
{
    "python.testing.unittestArgs": [
        "-v",
        "-s",
        "./Tests",
        "-p",
        "test_*.py"
    ],
    "python.testing.pytestEnabled": false,
    "python.testing.unittestEnabled": true
}
```

## Tools Overview

### 1. BackStop
The BackStop tool is used to flag specific keywords from commit messages in the `Staging.log`. It identifies and flags in following categories defined in .\Tools\Backstop\Warnings.json:
- OEM names
- Memory Vendor names
- IBV names
- Keywords

Usage:
```command-line
py .\Tools\BackStopTool.py .\path\to\Staging.log GNRWS -o ReportText.txt
```
### 2. BinaryRelease
The BinaryRelease tool gathers FSP/BIOS files and packages them into a zip file for releasing to customers.

Usage:
```command-line
py .\Tools\BinaryRelease GNRWS 30.D.59
```

### 3. FetchLog
FetchLog is responsible for collecting all commit messages for a release. The output shoul be saved to a `Staging.log`, which can then be used by the BackStop and Reword tools as `Staging.log`.

Usage:
```command-line
cd \path\to\repo
c:\path\to\Tools\FetchLog\fetch_log.bat WW25_2018..HEAD origin/staging >> Staging.log
```
### 4. ReleaseNotesGenerator
The ReleaseNotesGenerator tool generates release notes using commit messages. It compiles these messages into a Word document that is released to customers.

### 5. Reword
The Reword tool rewrites commit messages based on the updated `Staging.log`. This allow us to update all commit messages in `Staging.log`  so they are free of any flagged keywords before being release to cusomters

Usage:
```command-line
cd \path\to\repo
reword.bat D:\staging.log WW25_2018..HEAD
```
### 6. SrcRelease
The SrcRelease tool prepares internal source code for external release to customers.

Usage:
```command-line
py .\Tools\SrcRelease\SrcReleaseTool.py GNRWS 30.D.59
```

### 7. VersionGenerator

