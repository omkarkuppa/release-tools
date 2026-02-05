import logging
from subprocess import call


def Compress7z(ToolPath, SourcePath, ZipFilePath):
    '''
    Compress Files into 7z zip

    Args:
        ToolPath: Path to 7z tool
        SourcePath: Source path to zip
        ZipFilePath: Zip file path
    Return:
        RetCode: Return Code
    '''
    Command = ToolPath
    Command += ' a "{}"'.format(ZipFilePath)
    Command += ' "{}"'.format(SourcePath)

    logging.info('Run command: {}'.format(Command))
    RetCode = call(Command)

    return RetCode

def Extract7z(ToolPath, ZipFilePath, DestPath):
    '''
    Extract 7z zip file

    Args:
        ToolPath[in]: Path to 7z tool
        ZipFilePath[in]: Zip File Path to extract
        DestPath[in]: Destination path for extracted files
    Return:
        RetCode: Return Code
    '''
    Command = ToolPath
    Command += ' x "{}"'.format(ZipFilePath)
    Command += ' -aoa'
    Command += ' -o"{}" '.format(DestPath)

    logging.info('Run command: {}'.format(Command))
    RetCode = call(Command)

    return RetCode