
:: arguments 1: range of changes. (e.g. WW25_2018..HEAD)
:: arguments 2: branch name. (e.g. origin/staging)

:: example1: D:\fetch_log.bat WW25_2018..HEAD origin/staging
:: example2: D:\fetch_log.bat WW25_2018..HEAD origin/staging >> staging.log

@git log --pretty=format:"================================================================================ %%nCommit: %%H %%nAuthor: %%cn <%%ce> %%nDate: %%cd %%n-------------------------------------------------------------------------------- %%n%%B%%n-------------------------------------------------------------------------------- %%n[Changed Files]" --name-only %1 %2
