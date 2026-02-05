import os
from functools import partial
import re
import logging

import requests
from requests.auth import HTTPBasicAuth
from bs4 import BeautifulSoup

from rich.progress import (
    BarColumn,
    DownloadColumn,
    Progress,
    TextColumn,
    TimeRemainingColumn,
    TransferSpeedColumn,
)

Logger = logging.getLogger(__name__)

def DownloadFile(Url, DestFilePath, Username=None, Password=None):
    '''
    Download file from url

    Args:
        Url[in]: Url to download file
        DestFilePath[in]: Destination File Path
        Username[in]: Optional username for authentication
        Password[in]: Optional password for authentication
    '''
    ProgessInfo = Progress(
        TextColumn("[bold blue]{task.fields[FileName]}", justify="right"),
        BarColumn(bar_width=None),
        "[progress.percentage]{task.percentage:>3.1f}%",
        DownloadColumn(),
        TransferSpeedColumn(),
        TimeRemainingColumn(),
    )

    Logger.info(f'Start Downloading File. From: {Url}')

    auth = HTTPBasicAuth(Username, Password) if Username and Password else None

    with ProgessInfo:
        FileName = Url.split("/")[-1]
        TaskId = ProgessInfo.add_task('Download', False, FileName=FileName)

        with requests.get(Url, stream=True, auth=auth) as r:
            r.raise_for_status()
            total = int(r.headers.get('content-length', 0))
            ProgessInfo.update(TaskId, total=total)

            with open(DestFilePath, "wb") as dest_file:
                ProgessInfo.start_task(TaskId)
                for chunk in r.iter_content(chunk_size=32768):
                    if chunk:
                        dest_file.write(chunk)
                        ProgessInfo.update(TaskId, advance=len(chunk))

    Logger.info(f'Finished Download. File Location: {DestFilePath}')

def FindUrlBaseOffStr(BaseUrl, Str, Username=None, Password=None):
    '''
    Finds the URL by searching for a string in name

    Uses a RE base off '.*{}.*'.format(Str)

    Args:
        BaseUrl[in]: Base URL to search for 
        Str[in]: string to search for 
        Username[in]: Optional username for authentication
        Password[in]: Optional password for authentication
    Return:
        LabelUrl: Label URL
    '''
    FoundLink = None

    if Str is None:
        return BaseUrl
    Logger.info('*******************')
    Logger.info(f'Searching for: {Str}')
    Logger.info(f'In URL: {BaseUrl}')
    Logger.info('*******************')

    auth = HTTPBasicAuth(Username, Password) if Username and Password else None

    r = requests.get(BaseUrl, auth=auth)
    r.raise_for_status()
    html = r.text

    soup = BeautifulSoup(html, 'html.parser')
    FindRe = re.compile('.*{}.*'.format(Str))
    FoundLinks = soup.find_all('a', string=FindRe)
    
    if len(FoundLinks) == 1:
        FoundLink = os.path.join(BaseUrl, FoundLinks[0]['href'])
        Logger.info(FoundLink)
    elif len(FoundLinks) == 0:
        Logger.error(f'No links were found matching the search criteria: {Str}')
        raise Exception(f'No links were found matching the search criteria: {Str}')        
    else:
        Logger.error(f'Multiple links were found matching the search criteria: {Str}')
        for Link in FoundLinks:
            Logger.error(Link)
        raise Exception(f'Multiple links were found matching the search criteria: {Str}')
    
    return FoundLink