import os
from functools import partial
from urllib.request import urlopen
import re

from bs4 import BeautifulSoup

from rich.progress import (
    BarColumn,
    DownloadColumn,
    Progress,
    TextColumn,
    TimeRemainingColumn,
    TransferSpeedColumn,
)

def DownloadFile(Url, DestFilePath):
    '''
    Download file from url

    Args:
        Url[in]: Url to download file
        DestFilePath[in]: Destition File Path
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

    with ProgessInfo:
        FileName = Url.split("/")[-1]
        TaskId = ProgessInfo.add_task('Download', False, FileName=FileName)

        Response = urlopen(Url)

        # This will break if the response doesn't contain content length
        print(Response.info()["Content-length"])
        ProgessInfo.update(TaskId, total=int(Response.info()["Content-length"]))


        with open(DestFilePath, "wb") as dest_file:
            ProgessInfo.start_task(TaskId)
            for data in iter(partial(Response.read, 32768), b""):
                dest_file.write(data)
                ProgessInfo.update(TaskId, advance=len(data))

    print('Finished Download. File Location: {}'.format(DestFilePath))

def FindUrlBaseOffStr(BaseUrl, Str):
    '''
    Finds the URL by searching for a string in name

    Uses a RE base off '.*{}.*'.format(Str)

    Args:
        BaseUrl[in]: Base URL to search for 
        Str[in]: string to search for 
    Return:
        LabelUrl: Label URL
    '''
    FoundLink = None

    # if search string is None then return baseurl
    if Str == None:
        return BaseUrl
    print('*******************')
    print('Searching for: {}'.format(BaseUrl))
    print('*******************')
    Response = urlopen(BaseUrl)

    html = Response.read()

    soup = BeautifulSoup(html, 'html.parser')

    FindRe = re.compile('.*{}.*'.format(Str))

    FoundLinks = soup.findAll('a', string=FindRe)
    
    print(Str)
    if len(FoundLinks) == 1:
        FoundLink = os.path.join(BaseUrl, FoundLinks[0]['href'])
        print(FoundLink)
    elif len(FoundLinks) == 0:
        print('No Links found')
    else:
        print('Multiple links found')
        for Link in FoundLinks:
            print(Link)
    
    return FoundLink