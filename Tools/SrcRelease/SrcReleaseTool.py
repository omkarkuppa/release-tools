'''
Source Release Tool
This tool gets internal source and prepares it for release.

Args:
    Platform: Platform that being release
    Label: Label to release

Ex.
    GNRWS:
    py BinaryReleaseTool.py GNRWS 30.D.59
'''
#todo: add handling of code moves to different branch, utilizing the pinfile
#todo: add handling when code moves from milestone branch back to the main branch
import sys
import os
import argparse
import shutil
import stat
import time
import re
import getpass
import logging
from datetime import datetime
from subprocess import call

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from Common.UserConfig import *
from Common.PlatformConfig import *
import Common.Artifactory as Artifactory
import Common.GitHelper as Git
import Common.PinFile as PinHelper
import Common.Email as Email
import Common.Logger as LoggerHelper

# Create Logger
Logger = logging.getLogger(__name__)
    


class StepInformation():
    '''
    Class to hold information about a step in the release process.
    '''
    def __init__(self, PlatConfig, UserConfig, Workspaces, Args, RelInfo):
        self.PlatConfig = PlatConfig
        self.UserConfig = UserConfig
        self.Workspaces = Workspaces
        self.Args = Args
        self.RelInfo = RelInfo
        self.Stage = None
        self.StepName = None

class StructWorkspaces():
    Root = None         # Main Workspace for this release
    ExternSource = None # External Source Workspace to download code/git export to/upload to Staging/OTC 
    InternSource = None # Internal Source Workspace to download code
    Temp = None         # Temporary workspace to save files that only be used during this process
    Tools = None        # CE CCG Tool workspace

def SetupSrcRelWorkspace(UserConfig, Platform, Label):
    '''
    Create SRC Release Workspace and setup it up
    Args:
        UserConfig[in]: User Config settings
        Platform[in]: Platform of release
        Label[in]: Label of release
    
    Return:
        Workspace: All Workspaces paths
    '''
    Workspaces = StructWorkspaces()
    Name = 'SrcRel_{}_{}'.format(Platform, Label)

    Workspaces.Root = os.path.join(UserConfig['Workspace'], Name)
    if not os.path.exists(Workspaces.Root):
        os.mkdir(Workspaces.Root)

    Workspaces.Temp = os.path.join(Workspaces.Root, 'Temp')
    if not os.path.exists(Workspaces.Temp):
        os.mkdir(Workspaces.Temp)

    # Internal source gets created by edkrepo clone
    Workspaces.InternSource = os.path.join(Workspaces.Root, "InternSource")

    Workspaces.ExternSource = os.path.join(Workspaces.Root, "ExternSource")
    if not os.path.exists(Workspaces.ExternSource):
        os.mkdir(Workspaces.ExternSource)

    # CE Tool Directory
    Workspaces.Tools = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
    Logger.info(f'Tool Directory: {Workspaces.Tools}')

    return Workspaces

def IsAllReposCompleted(StepInfo):
    '''
    This is used to check if all Repos have been completed for a specific step
    Args:
        StepInfo[in]: Step Information
    Return:
        Status: True if all Repos have been completed otherwise False
    '''
    Status =  True
    for Repo in StepInfo.PlatConfig['CERepos']:
        if Repo['Name'] in StepInfo.RelInfo[StepInfo.Stage][StepInfo.StepName]['Repo']:
            Status &= StepInfo.RelInfo[StepInfo.Stage][StepInfo.StepName]['Repo'][Repo['Name']]
        else:
            Status = False
    
    return Status

def GetPinManifestPath(Workspaces):
    return os.path.join(Workspaces.Root, 'PinFile.xml')
    

def FetchCommitLog(ToolDirPath, BeginCommit, EndCommit, OutputFilePath):
    '''
    Calls Fetch tool to log commit messages from range of two commits

    Args:
        ToolDirPath[in]: Path to Tool Directory
        BeginCommit[in]: Beginning commit id 
        EndCommit[in]: End Commit id
        OutputFilePath[in]: Output File Path
    Return:
        RetCode: Return code from Fetch Tool
    '''
    Command = os.path.join(ToolDirPath, 'FetchLog\\fetch_log.bat')
    Command += ' {}..{}'.format(BeginCommit, EndCommit)
    Command += ' > {}'.format(OutputFilePath)

    Logger.info(f'Executing fetch log command:\n {Command}')
    RetCode = call(Command)

    return RetCode

def BackStopLog(ToolDirPath, LogFile, ProjectName, OutputFile = None):
    '''
    Calls Back Stop Tool to flag keywords from commit messages to look into
    
    Args:
        ToolDirPath[in]: Path to Tool Directory
        LogFile[in]: Path to file to search for keywords
        ProjectName[in]: Project Name
        OutputFile[in]: Path to output file
    
    Return:
        RetCode: Return code from BackStop Tool
    '''
    BackStopTool = os.path.join(ToolDirPath, 'BackStop\\BackStopTool.py')
    Command =  'py {}'.format(BackStopTool)
    Command += ' {}'.format(LogFile)
    Command += ' {}'.format(ProjectName)
    if OutputFile != None:
        Command += ' -o {}'.format(OutputFile)

    Logger.info(f'Executing BackStop command:\n {Command}')
    RetCode = call(Command)

    return RetCode

def RewordTool(ToolDirPath, LogFile, BeginCommit, EndCommit):
    '''
    Calls Reword Tool to rewrite commit messages base off Log File

    Args:
        ToolDirPath[in]: Path to Tool Directory
        LogFile[in]: Path to file with commit changes
        BeginCommit[in]: Beginning commit id 
        EndCommit[in]: End Commit id
    '''
    RewordTool =  os.path.join(ToolDirPath, 'Reword\\Reword.bat')
    Command = RewordTool
    Command += ' {}'.format(LogFile)
    Command += ' {}..{}'.format(BeginCommit, EndCommit)

    print(Command)
    RetCode = call(Command)

    return RetCode

def GetReleaseInfo(Workspaces):
    '''
    Gets Release Info from yaml file, if exists copy over template

    Args:
        Workspace[in]: All Workspace path
    Return:
        RelInfo: Release info read from yaml
    '''

    RelInfoPath = os.path.join(Workspaces.Root, 'ReleaseInfo.yaml')
    if not os.path.exists(RelInfoPath):
        RelInfoTemplate = os.path.join(Workspaces.Tools, 'SrcRelease\\ReleaseInfo_template.yaml')
        shutil.copy(RelInfoTemplate, RelInfoPath)

    with open(RelInfoPath, 'r') as File:
        RelInfo = yaml.safe_load(File)
    
    return RelInfo

def UpdateReleaseInfo(Workspace, RelInfo):
    '''
    Write release info to yaml file
    
    Args:
        Workspace[in]: Workspace path
        RelInfo[in]: Release info to write to yaml file
    '''
    RelInfoPath = os.path.join(Workspace, 'ReleaseInfo.yaml')

    with open(RelInfoPath, 'w') as File:
        yaml.dump(RelInfo, File, sort_keys=False)

def ArtifactoryStep(StepInfo):
    '''
    Get Pin Manifest file from artifactory

    Args:
        StepInfo[in]: Step Information
    
    Return:
        Status: True if completed step otherwise False
    '''
    FilesKey = 'SrcRelFiles'
    Password = None
    if 'Auth' in StepInfo.PlatConfig['Artifactory'] and StepInfo.PlatConfig['Artifactory']['Auth']:
        Password = getpass.getpass("Enter Artifactory Password for {}: ".format(StepInfo.UserConfig['UserName']))

    Artifactory.GetArtifactoryFiles(
                            StepInfo.PlatConfig, 
                            StepInfo.UserConfig, 
                            FilesKey, 
                            StepInfo.Args.Label, 
                            StepInfo.Workspaces.Root,
                            StepInfo.Workspaces.Temp,
                            Password)

    
    return True

def GitInternalRepoStep(StepInfo):
    '''
    Get Source Repo(Internal repos)

    Args:
        StepInfo[in]: Step Information
    Return:
        Status: True if completed step otherwise False
    '''
    # Read Pinfile to get project name
    PinFilePath = GetPinManifestPath(StepInfo.Workspaces)
    ProjectName = PinHelper.GetEdkRepoProject(PinFilePath)
    print('Edkrepo ProjectName' + ProjectName)

    #todo: Check to make sure on correct branch, if not then switch to correct branch

    # Get Source Repo(Internal repos)
    if os.path.exists(StepInfo.Workspaces.InternSource):
        shutil.rmtree(StepInfo.Workspaces.InternSource)
    RetCode = Git.EdkRepoClone(ProjectName, StepInfo.Workspaces.InternSource)

    return (RetCode == 0)


def RemoveReadOnly(Func, Path, _):
    """
    Error handler for `shutil.rmtree`.

    If the removal fails, it changes the file to be writable and then retries.
    """
    os.chmod(Path, stat.S_IWRITE)
    Func(Path)


def FetchLogStep(StepInfo):
    '''
    Runs the FetchLog Tool which gets the commit messages between 
    to labels/commits id and saves them to a log file
    
    Args:
        StepInfo[in]: Step Information
    
    Return:
        Status: True if completed step otherwise False
    '''

    for Repo in StepInfo.PlatConfig['CERepos']:
        if Repo['FetchLog'] == False:
            continue

        # Get RepoInfo to use CommitIds to use for fetch tool
        for Info in StepInfo.RelInfo['Repo']:
            if Info['Name'] == Repo['Name']:
                RepoInfo = Info

        RepoPath = os.path.join(StepInfo.Workspaces.ExternSource, Repo['Name'])
        os.chdir(RepoPath)
        Logger.debug(f'Changed to directory: {os.getcwd()}')

        # ? Update to use repo name if we ever need to do checks for multiple repos?
        FetchLog = os.path.join(StepInfo.Workspaces.Root, 'Staging.log')
        Logger.info(f'Fetching commit log for repo: {Repo["Name"]}')
        FetchCommitLog(StepInfo.Workspaces.Tools, RepoInfo['External']['BaseCommit'], RepoInfo['External']['TargetCommit'], FetchLog)

    return True

def BackstopStep(StepInfo):
    '''
    Run BackStop tool which flags keywords found in fetch log and saves report

    Args:
        StepInfo[in]: Step Information
    
    Return:
        Status: True if completed step otherwise False
    '''
    # ? Update to use repo name if we ever need to do checks for multiple repos?
    FetchLog = os.path.join(StepInfo.Workspaces.Root, 'Staging.log')
    BackstopOutput = os.path.join(StepInfo.Workspaces.Root, 'ReportText.txt')
    BackStopLog (StepInfo.Workspaces.Tools, FetchLog, StepInfo.PlatConfig['ProjectName'], BackstopOutput)

    return True

def RewordStep(StepInfo):
    '''
    Run Reword tool which rewrites commit message base off Staging.log

    Args:
        StepInfo[in]: Step Information

    Return:
        Status: True if completed step otherwise False
    '''
    FetchLog = os.path.join(StepInfo.Workspaces.Root, 'Staging.log')

    for Repo in StepInfo.PlatConfig['CERepos']:
        if Repo['FetchLog'] == False:
            continue

        RepoInfo = None
        # Get RepoInfo to use CommitIds to use for fetch tool
        for Info in StepInfo.RelInfo['Repo']:
            if Info['Name'] == Repo['Name']:
                RepoInfo = Info

        RepoPath = os.path.join(StepInfo.Workspaces.ExternSource, Repo['Name'])
        os.chdir(RepoPath)
        Logger.debug(f'Changed to directory: {os.getcwd()}')

        # ? Update to use repo name if we ever need to do checks for multiple repos?
        FetchLog = os.path.join(StepInfo.Workspaces.Root, 'Staging.log')

        Logger.info(f'Running Reword Tool for repo: {Repo["Name"]}')
        RetCode = RewordTool(StepInfo.Workspaces.Tools, FetchLog, RepoInfo['External']['BaseCommit'], RepoInfo['External']['TargetCommit'])
        if RetCode != 0:
            Logger.error(f'Reword Tool failed with return code: {RetCode}')
            return False
    return True

def PreExportGetCommitIdSubtask(StepInfo, Repo, FailedPervious):
    '''
    Gets the commits ids before git export
    Args:
        StepInfo[in]: Step Information
    Return:
        Status: True if completed step otherwise False
    '''
    RetCode = 0
    PinFilePath = GetPinManifestPath(StepInfo.Workspaces)

    # Check if Repo path exists
    ExternRepoPath = os.path.join(StepInfo.Workspaces.ExternSource, Repo['Name'])
    ExternRepoExists = os.path.exists(ExternRepoPath)
    InternRepoPath = os.path.join(StepInfo.Workspaces.InternSource, Repo['Name'])
    InternRepoExists = os.path.exists(InternRepoPath)

    if not ExternRepoExists or not InternRepoExists:
        Logger.error(f'Repo does not exist: {Repo["Name"]} (External: {ExternRepoExists}, Internal: {InternRepoExists})')
        StepInfo.RelInfo[StepInfo.Stage][StepInfo.StepName]['Repo'][Repo['Name']] = False
        RetCode = 1
        return RetCode

    ExternBaseCommit, InternBaseCommit = Git.GetLastOriginalCommitIds(ExternRepoPath)
    IntenTargetBranch, InternTargetCommit = PinHelper.GetTargetInfo(PinFilePath, Repo['Name'])
    RepoInfo = {}
    RepoInfo['Name'] = Repo['Name']
    RepoInfo['Internal'] = {}
    RepoInfo['External'] = {}
    RepoInfo['Internal']['TargetCommit'] = InternTargetCommit
    RepoInfo['Internal']['BaseCommit'] = InternBaseCommit
    RepoInfo['External']['BaseCommit'] = ExternBaseCommit

    StepInfo.RelInfo['Repo'].append(RepoInfo)

    return RetCode

def PostExportGetCommitIdSubtask(StepInfo, Repo, FailedPervious):
    '''
    Gets the commits ids after git export
    '''
    RetCode = 1

    ExternRepoPath = os.path.join(StepInfo.Workspaces.ExternSource, Repo['Name'])
    ExternRepoExists = os.path.exists(ExternRepoPath)

    if not ExternRepoExists:
        Logger.error(f'External repo does not exist: {Repo["Name"]} at path: {ExternRepoPath}')
        StepInfo.RelInfo[StepInfo.Stage][StepInfo.StepName]['Repo'][Repo['Name']] = False
        RetCode = 1
        return RetCode

    ExternTargetCommit, InternTargetCommit = Git.GetLastOriginalCommitIds(ExternRepoPath)

    for RepoInfo in StepInfo.RelInfo['Repo']:
        if RepoInfo['Name'] == Repo['Name']:
            RepoInfo['External']['TargetCommit'] = ExternTargetCommit
            RetCode = 0
            break

    return RetCode

def StallWaStep(StepInfo):
    '''
    Stall WA Step need after the repos are cloned before git export
    Args:
        StepInfo[in]: Step Information

    Return:
        RetCode: Return code from Stall WA
    '''
    print("WA Stalling for 30 seconds...")
    time.sleep(30)

    return True

def GitExportSubTask(StepInfo, Repo, FailedPervious):
    '''
    Git Export Sub Task
    Args:
        StepInfo[in]: Step Information
        Repo[in]: Repository Information
        FailedPervious[in]: If this step failed for this repo

    Return:
        RetCode: Return code from Git Export
    '''
    RetCode = 0

    # CD to Git Export Directory
    SaveCurrentDir = os.getcwd()
    GitExportDir = os.path.join(StepInfo.UserConfig['CrTools'], 'xpg-tools\\GitExport')
    os.chdir(GitExportDir)
    print('GitExport CWD: ' + os.getcwd())


    RepoInfo = None
    for RepoInfoTemp in StepInfo.RelInfo['Repo']:
        if RepoInfoTemp['Name'] == Repo['Name']:
            RepoInfo = RepoInfoTemp
            break

    RetCode = Git.GitExport(
            StepInfo.Workspaces.InternSource, 
            StepInfo.Workspaces.ExternSource, 
            Repo['Name'],
            RepoInfo['Internal']['BaseCommit'],
            RepoInfo['Internal']['TargetCommit'],
            Repo['GitExportIni'])

    #CD back to original directory
    os.chdir(SaveCurrentDir)

    return RetCode

def DraftReleasePlanEmail(StepInfo):
    '''
    Draft Release Plan Email
    Args:
        StepInfo[in]: Step Information

    Return:
        RetCode: Return code from Draft Email Creation
    '''
    RetCode = 0
    # Get Path to template of PlanSrcReleaseEmail.html
    PlanSrcReleasePath = os.path.join(StepInfo.Workspaces.Tools, 'SrcRelease\\PlanSrcReleaseEmail_template.html')
    with open(PlanSrcReleasePath, 'r') as File:
        PlanReleaseEmailContent = File.read()

    # Release Notes Staging Log
    ReleaseNotesLogUrl = 'https://github.com/otcshare/CCG-ReleaseNotes-Review/tree/master/{}/{}'.format(StepInfo.PlatConfig['ReleaseNoteFolder'], StepInfo.RelInfo['WorkWeek'])

    CodeLink = GetCeRepoField(StepInfo.PlatConfig, 'Intel', 'Staging')
    # Format Email Content
    Test = PlanReleaseEmailContent.format(
                                PlatformName = StepInfo.PlatConfig['FullName'],
                                ReleaseWW = StepInfo.RelInfo['WorkWeek'],
                                BiosVersion = StepInfo.Args.Label,
                                RespondByWW = 'None',
                                ReleaseNotesLogUrl = ReleaseNotesLogUrl,
                                CodeLink = CodeLink,
                                SenderName = StepInfo.UserConfig['EmailName'])

    SubjectTitle = 'Release Plan: {} {}'.format(StepInfo.PlatConfig['FullName'], StepInfo.Args.Label)
    OutputPath = os.path.join(StepInfo.Workspaces.Root, 'ReleasePlan{}_{}.eml'.format(StepInfo.Args.Platform, StepInfo.Args.Label))

    # Note ',' are use to seperate so you need to replace '\,'
    ToEmail = StepInfo.PlatConfig['ReleasePlanEmail'].replace(',', '\,')
    # Create Draft Email
    Email.CreateDraftEmail(
        ToEmail=ToEmail,
        Subject=SubjectTitle,
        HtmlBody=Test,
        OutputPath=OutputPath
    )

    return RetCode

def GitExternalSubTask(StepInfo, Repo, FailedPervious):
    '''
    Git External Sub Task
    Args:
        StepInfo[in]: Step Information
        Repo[in]: Repository Information
        FailedPervious[in]: If this step failed for this repo

    Return:
        RetCode: Return code from Git Clone
    '''
    RepoPath = os.path.join(StepInfo.Workspaces.ExternSource, Repo['Name'])

    if FailedPervious:
        # If previous step failed, remove the repo path to ensure a clean clone
        if os.path.exists(RepoPath):
                shutil.rmtree(RepoPath, onerror=RemoveReadOnly)
                
                # Wait until the directory is removed
                while os.path.exists(RepoPath):
                    time.sleep(0.1)
    
    RetCode = Git.GitClone(Repo['Staging'], RepoPath)

    return RetCode
                        
def StagingSubTask(StepInfo, Repo, FailedPervious):
    '''
    Staging Sub Task
    Args:
        StepInfo[in]: Step Information
        Repo[in]: Repository Information
        FailedPervious[in]: If this step failed for this repo

    Return:
        RetCode: Return code from Git Push
    '''
    RepoPath = os.path.join(StepInfo.Workspaces.ExternSource, Repo['Name'])

    RetCode = Git.GitPush(RepoPath, BranchName=Repo['Staging'], Force=True, Tags=False)

    return RetCode

def FinalStagingSubTask(StepInfo, Repo, FailedPervious):
    '''
    Final Staging Sub Task
    Args:
        StepInfo[in]: Step Information
        Repo[in]: Repository Information
        FailedPervious[in]: If this step failed for this repo

    Return:
        RetCode: Return code from Git Push
    '''
    RepoPath = os.path.join(StepInfo.Workspaces.ExternSource, Repo['Name'])

    RetCode = Git.GitPush(RepoPath, BranchName=Repo['FinalStaging'], Force=True, Tags=True)

    return RetCode

def OtcShareSubTask(StepInfo, Repo, FailedPervious):
    '''
    OtcShare Sub Task
    Args:
        StepInfo[in]: Step Information
        Repo[in]: Repository Information
        FailedPervious[in]: If this step failed for this repo
    Return:
        RetCode: Return code from Git Push
    '''
    RepoPath = os.path.join(StepInfo.Workspaces.ExternSource, Repo['Name'])

    RetCode = Git.GitPush(RepoPath, BranchName=Repo['OtcShare'], Force=True, Tags=True)

    return RetCode

def PostLogsSubTask(StepInfo, Repo, FailedPervious):
    '''
    Post Logs Sub Task
    Args:
        StepInfo[in]: Step Information
        Repo[in]: Repository Information
        FailedPervious[in]: If this step failed for this repo
    Return:
        RetCode: Return code from Git Push
    '''
    
    # pull latest code
    RepoPath = os.path.join(StepInfo.UserConfig['CcgReleaseNotes'], Repo['Name'])
    RetCode = Git.GitPull(RepoPath)

    FetchLog = os.path.join(StepInfo.Workspaces.Root, 'Staging.log')
    BackstopOutput = os.path.join(StepInfo.Workspaces.Root, 'ReportText.txt')


    WorkWeekDir = os.path.join(RepoPath, 
                            StepInfo.PlatConfig['ReleaseNoteFolder'], 
                            StepInfo.RelInfo['WorkWeek'])
    if not os.path.exists(WorkWeekDir):
        os.makedirs(WorkWeekDir)
    

    DestFetchLog = os.path.join(WorkWeekDir, 'Staging.log')
    shutil.copy2(FetchLog, DestFetchLog)

    DestBackstopOutput = os.path.join(WorkWeekDir, 'ReportText.txt')
    shutil.copy2(BackstopOutput, DestBackstopOutput)

    # git add and commit files
    RetCode = Git.GitAdd(RepoPath, [DestFetchLog, DestBackstopOutput])
    GitMessage = 'Add Staging log and Backstop report for  {} {}'.format(StepInfo.Args.Platform, StepInfo.Args.Label)
    RetCode |= Git.GitCommit(RepoPath, GitMessage)
    RetCode |= Git.GitPush(RepoPath, Force=False, Tags=False)

    return RetCode

def GeneralStep(StepInfo, SubTask):
    '''
    General Step that can be used for any step that doesn't have a specific function

    Args:
        StepInfo[in]: Step Information

    Return:
        Status: True if completed step otherwise False
    '''
    print('Running General Step')
    for Repo in StepInfo.PlatConfig['CERepos']:

        FailedPervious = True
        # Check if Repo has already been pushed to staging
        if Repo['Name'] in StepInfo.RelInfo[StepInfo.Stage][StepInfo.StepName]['Repo']:
            if StepInfo.RelInfo[StepInfo.Stage][StepInfo.StepName]['Repo'][Repo['Name']] == True:
                continue
            else:
                FailedPervious = True

        RetCode  = SubTask(StepInfo, Repo, FailedPervious)

        # Ensure 'Repo' is a dictionary
        if not isinstance(StepInfo.RelInfo[StepInfo.Stage][StepInfo.StepName].get('Repo'), dict):
            StepInfo.RelInfo[StepInfo.Stage][StepInfo.StepName]['Repo'] = {}

        print('Repo: {}, RetCode: {}'.format(Repo['Name'], RetCode))

        StepInfo.RelInfo[StepInfo.Stage][StepInfo.StepName]['Repo'][Repo['Name']] = (RetCode == 0)
        if (RetCode != 0):
            break

    Status = IsAllReposCompleted(StepInfo)

    return Status

# Source Release Steps Dictonary
# 'NameOfStep': FunctionToCall
#  All Functions must have same Arguments/returns
StagesOfReleasePlan = {
    'Setup': {
        'Artifactory': {'Task': ArtifactoryStep, 'SubTask': None},
        'GitInternalRepo': {'Task': GitInternalRepoStep, 'SubTask': None},
        'GitExternalRepo': {'Task': GeneralStep, 'SubTask': GitExternalSubTask},
        'StallWA': {'Task': StallWaStep, 'SubTask': None},
        'PreExportGetCommitId': {'Task': GeneralStep, 'SubTask': PreExportGetCommitIdSubtask},
        'GitExport': {'Task': GeneralStep, 'SubTask': GitExportSubTask},
        'PostExportGetCommitId': {'Task': GeneralStep, 'SubTask': PostExportGetCommitIdSubtask},
        'FetchLog': {'Task': FetchLogStep, 'SubTask': None},
        'Backstop': {'Task': BackstopStep, 'SubTask': None},
        #post files to https://github.com/otcshare/CCG-ReleaseNotes-Review.git
        #'PostLogs': {'Task': PostLogsSubTask, 'SubTask': None},
        #push to staging
        #'Staging': {'Task': GeneralStep, 'SubTask': StagingSubTask}
        'DraftPlanEmail': {'Task': DraftReleasePlanEmail, 'SubTask': None}
    },
    'Staging': {
        #todo: test 'staging'
        #sync reword files from CCG-ReleaseNotes-Review.git
        'Reword': RewordStep,
        'Staging': {'Task': GeneralStep, 'SubTask': FinalStagingSubTask}
    },
    'Post': {
        #todo: test 'post'
        'OtcShare': {'Task': GeneralStep, 'SubTask': OtcShareSubTask}
    }
}

def GetStagesOfReleaseNames():
    '''
    Get the names of the stages of the release plan
    Return:
        List of stage names
    '''
    return list(StagesOfReleasePlan.keys())

def ValidateWorkweekFormat(WorkWeek):
    """
    Validate that workweek follows ww##_YYYY format
    Args:
        workweek: String to validate
    Returns:
        True if valid format, False otherwise
    """
    Pattern = r'^ww\d{2}_\d{4}$'
    return re.match(Pattern, WorkWeek) is not None

def ParseArgs():
    '''
    Parse ReleaseTool arguments
    '''
    print(sys.argv)
    Parser = argparse.ArgumentParser("Release reference code")
    Parser.add_argument('Platform', help='Platform that being release')
    Parser.add_argument('Label', help='Label of release')

    Parser.add_argument('-s', '--stage', choices=GetStagesOfReleaseNames(), help='Stage of release plan to run', default='Setup')
    Parser.add_argument('-w', '--workweek', help='Work week of release follow ww##_YYYY format ex. ww01_2023')
    Parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')
    #todo: implement logging
    return Parser.parse_args ()

def main():
    # Get User Args and configs
    Args = ParseArgs()
    UserConfig = GetUserConfig()
    PlatConfig = GetPlatformConfig(Args.Platform)

    # Setup Workspaces
    Workspaces = SetupSrcRelWorkspace(UserConfig, Args.Platform, Args.Label)
    
    # Setup logging with workspace path
    LogLevel = logging.INFO
    if Args.verbose:
        LogLevel = logging.DEBUG
    LoggerHelper.SetupLogging(Workspaces.Root, LogLevel)
    
    Logger.info(f"Starting Source Release Tool for Platform: {Args.Platform}, Label: {Args.Label}")
    Logger.info(f"Command line arguments: {sys.argv}")
    Logger.info(f"Workspace root: {Workspaces.Root}")
    Logger.debug(f"User config: {UserConfig}")
    Logger.debug(f"Platform config keys: {list(PlatConfig.keys()) if PlatConfig else 'None'}")

    RelInfo = GetReleaseInfo(Workspaces)
    StepInfo = StepInformation(PlatConfig, UserConfig, Workspaces, Args, RelInfo)


    # Set Work Week if not set
    if StepInfo.RelInfo['WorkWeek'] is None:
        if Args.workweek is None:
            Logger.error('Work week must be specified for Setup stage')
            sys.exit(1)
        elif not ValidateWorkweekFormat(Args.workweek):
            Logger.error('Work week must be in format ww##_YYYY')
            sys.exit(1)
        else:
            Logger.info(f'Setting work week to: {Args.workweek}')
            StepInfo.RelInfo['WorkWeek'] = Args.workweek
            UpdateReleaseInfo(Workspaces.Root, RelInfo)

    StepInfo.Stage = Args.stage
    Logger.info(f'Starting stage: {Args.stage}')
    StageSteps = StagesOfReleasePlan[StepInfo.Stage]
    for StepName, Task in StageSteps.items():
        StepInfo.StepName = StepName
        if StepInfo.RelInfo[StepInfo.Stage][StepName]['Status'] == True:
            Logger.info(f'Skipping Step: {StepName} (previously completed Successfully)')
        else:
            Logger.info(f'Running Step: {StepName}')

            #Start Task, Pass  in sub task if exists
            if Task['SubTask'] is None:
                Status = Task['Task'](StepInfo)
            else:
                Status = Task['Task'](StepInfo, Task['SubTask'])
    
            StepInfo.RelInfo[StepInfo.Stage][StepName]['Status'] = Status
            UpdateReleaseInfo(Workspaces.Root, RelInfo)

            if Status != True:
                # stop if a step fails
                Logger.error(f'Failed on Step: {StepName}')
                break
            else:
                Logger.info(f'Finished Step: {StepName}')
    

if __name__ == "__main__":
    main()