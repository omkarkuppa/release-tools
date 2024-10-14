from subprocess import call


def Compress7z(ToolPath, SourcePath, ZipFilePath):
    '''
    Compress Files into 7z zip

    Args:
        ToolPath: Path to 7z tool
        SourcePath: Source path to zip
        ZipFilePath: Zip file path
    '''
    command = ToolPath
    command += ' a "{}" {}'.format(ZipFilePath, SourcePath)

    print('Run command: {}'.format(command))
    call (command)

def Extract7z(ToolPath, ZipFilePath, DestPath):
    '''
    Extract 7z zip file

    Args:
        ToolPath[in]: Path to 7z tool
        ZipFilePath[in]: Zip File Path to extract
        DestPath[in]: Destination path for extracted files
        '''
    command = ToolPath
    command += ' x "{}" -o{}'.format(ZipFilePath, DestPath)

    print('Run command: {}'.format(command))
    call (command)