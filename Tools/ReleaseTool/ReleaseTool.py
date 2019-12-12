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

parser.add_argument('-ww', '--work_week', 
                    help='workweek for release ',
                    nargs="*"
                    )

parser.add_argument('-p', '--program', 
                    help='3 letter program code, i.e. TGL ',
                    nargs="*"
                    )

parser.add_argument('-f', '--fetch_log', 
                    help='This command will fetch a staging log '
                    'from the current repo between two tags or commits',
                    nargs="*"
                    )
#
# Support Functions
#
def fetch_log(start, end, workweek, program):
    result = os.system(
        'git log --pretty=format:"================================================================================ '
        '%nCommit: %H %nAuthor: %cn <%ce> %nDate: %cd %n'
        '-------------------------------------------------------------------------------- %n'
        '%B%n-------------------------------------------------------------------------------- %n[Changed '
        'Files]" --name-only ' + start + '..' + end + ' > ' + os.environ["base"] + '/staginglogs/pre-staging_' + 'WW' + workweek +'_' + program +'.log')

    if result != 0:
        print( 'Git reported an error code of: ' + result)
    else:
        print('Staging Log created here: ' + os.environ["base"] + '/staginglogs/pre-staging_' + 'WW' + workweek +'_' + program +'.log')
        run_backstop(os.environ["base"] + '/staginglogs/pre-staging_' + 'WW' + workweek +'_' + program +'.log',workweek, program)

    if not os.path.exists(os.environ["base"] + '/CCG-CNLCFL-SiCReleaseNote/' + 'WW' + workweek + '_' + program):
        os.system('mkdir ' + os.path.abspath(os.environ["base"] + '/CCG-CNLCFL-SiCReleaseNote/' + 'WW' + workweek + '_' + program))
    os.system('cp ' + os.environ["base"] + '/staginglogs/ReportText_'+ 'WW'  + workweek +'_' + program + '.txt ' + os.environ["base"] + '/CCG-CNLCFL-SiCReleaseNote/' + 'WW' + workweek + '_' + program + '/ReportText_Pre-Review.txt')        
    os.system('cp ' + os.environ["base"] + '/staginglogs/pre-staging_WW' + workweek +'_' + program +'.log ' + os.environ["base"] + '/CCG-CNLCFL-SiCReleaseNote/' + 'WW' + workweek + '_' + program + '/staging.log')        


def run_backstop(log_file,workweek, program):
    result = os.system('py ' + os.environ["base"] + '/client_sil_code-ccg-bios-release-tool/Tools/Backstop/BackStopTool.py ' + log_file)
    print(log_file)
    os.system('mv ReportText.txt ' + os.environ["base"] + '/staginglogs/ReportText_'+ 'WW'  + workweek +'_' + program + '.txt')
    if result != 0:
        print(result)
    else:
        print('Backstop Report created here: ' + os.environ["base"] + '/staginglogs/Report.txt')

#
# Main Execution Flow
#
args = parser.parse_args()
workweek = ''
program = ''
if args.work_week is not None:
    print(args.work_week)
    workweek = args.work_week[0]

if args.program is not None:
    print(args.program)
    program = args.program[0]

if args.fetch_log is not None:
    if len(args.fetch_log) <= 2:
        fetch_log('master', 'staging',workweek, program)
    else:
        fetch_log(args.fetch_log[0], args.fetch_log[1],workweek, program)