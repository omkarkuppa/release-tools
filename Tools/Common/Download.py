import os
from functools import partial
import re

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

    print('Start Downloading File. From: {}'.format(Url))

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

    print('Finished Download. File Location: {}'.format(DestFilePath))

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
    print('*******************')
    print('Searching for: {}'.format(BaseUrl))
    print('*******************')

    auth = HTTPBasicAuth(Username, Password) if Username and Password else None

    r = requests.get(BaseUrl, auth=auth)
    r.raise_for_status()
    html = r.text

    soup = BeautifulSoup(html, 'html.parser')
    FindRe = re.compile('.*{}.*'.format(Str))
    FoundLinks = soup.find_all('a', string=FindRe)
    
    print(Str)
    if len(FoundLinks) == 1:
        FoundLink = os.path.join(BaseUrl, FoundLinks[0]['href'])
        print(FoundLink)
    elif len(FoundLinks) == 0:
        raise Exception('No links were found matching the search criteria: {}'.format(Str))        
    else:
        print('Multiple links found')
        for Link in FoundLinks:
            print(Link)
        raise Exception('Multiple links were found matching the search criteria: {}'.format(Str))
    
    return FoundLink