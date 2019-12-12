import os
import sys
import subprocess
import re
import argparse
import textwrap
if sys.platform != "darwin":
    from pathlib import Path, PureWindowsPath


parser = argparse.ArgumentParser(
    prog='ReleaseTool',
    formatter_class=argparse.RawDescriptionHelpFormatter,
    description=textwrap.dedent('''\
        Welcome to the BIOS Release Tool
        -------------------------------- 
        This tool can be used at every 
        stage of release to simplify the
        process.

        O'Doyle rules!!!'''))

subparsers = parser.add_subparsers(help='sub-command help')

parser.add_argument('-u', '--user', default='ClientSysFWGit',
                    help='user name used for git commit '
                    '(default: %(default)s)',
                    nargs=1)

parser.add_argument('-f', '--fetch_log', 
                    help='This command will fetch a staging log '
                    'from the current repo between two tags or commits',
                    nargs="*"
                    )

#
# Support Functions
#
def fetch_log(start, end):
    result = os.system(
        'git log --pretty=format:"================================================================================ '
        '%nCommit: %H %nAuthor: %cn <%ce> %nDate: %cd %n'
        '-------------------------------------------------------------------------------- %n'
        '%B%n-------------------------------------------------------------------------------- %n[Changed '
        'Files]" --name-only ' + start + '..' + end + ' > ' + os.environ["base"] + '/staginglogs/staging.log')

    if result != 0:
        print( 'Git reported an error code of: ' + result)
    else:
        print('Staging Log created here: ' + os.environ["base"] + '/staginglogs/staging.log')
        run_backstop(os.environ["base"] + '/staginglogs/staging.log')

def run_backstop(log_file):
    result = os.system('py ' + os.environ["base"] + '/client_sil_code-ccg-bios-release-tool/Tools/Backstop/BackStopTool.py ' + log_file)
    print(log_file)
    os.system('mv ReportText.txt ' + os.environ["base"] + '/staginglogs/ReportText.txt')
    if result != 0:
        print(result)
    else:
        print('Backstop Report created here: ' + os.environ["base"] + '/staginglogs/Report.txt')

#
# Main Execution Flow
#
args = parser.parse_args()

if args.fetch_log is not None:
    if len(args.fetch_log) <= 2:
        fetch_log('master', 'staging')
    else:
        fetch_log(args.fetch_log[0], args.fetch_log[1])