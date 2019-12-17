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

parser.add_argument('-s', '--start_hash', 
                    help='This command will fetch a staging log '
                    'from the current repo between two tags or commits',
                    nargs="*"
                    )

parser.add_argument('-e', '--end_hash', 
                    help='This command will fetch a staging log '
                    'from the current repo between two tags or commits',
                    nargs="*"
                    )

parser.add_argument('-ec', '--export_code', 
                    help='This command will fetch a staging log '
                    'from the current repo between two tags or commits',
                    nargs="*"
                    )
#
# Support Functions
#
def fetch_log(args):

#
# Check arguements: workweek and program are required, starthash and endhash must both be specified or not specified
#
    if args.work_week is None \
        or args.work_week == [] \
        or args.program is None \
        or args.program == [] \
        or (not ((args.start_hash is None or args.start_hash == []) == (args.end_hash is None or args.end_hash == []))):
        print('Please check parameters: workweek and program are required '
               'arguments. Also, start is specified, end must also be specified')
        sys.exit()

    workweek = args.work_week[0]
    program = args.program[0]

    if args.start_hash is None or args.start_hash == []:
        start = 'master'
        end = 'staging'
    else:
        start = args.start_hash[0]
        end = args.start_hash[0]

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

def export_code(args):
#
# Check arguements: program, starthash, and endhash are required
#
    if args.program is None \
        or args.program == [] \
        or (((args.start_hash is None or args.start_hash == []) or (args.end_hash is None or args.end_hash == []))):
        print('Please check parameters: Program is a required '
               'argument. Also, start and end must be specified')
        sys.exit()

    program = args.program[0]

    print('got here')
    print(os.getcwd())
    os.chdir(os.path.abspath(os.environ["base"]) + "\C1S")
    os.system("edkrepo sync")
    print(os.getcwd())
    print(program)
#    os.system('git checkout -b staging')


#
# Main Execution Flow
#
args = parser.parse_args()

if args.fetch_log is not None:
    fetch_log(args)

if args.export_code is not None:
    print(args)
    export_code(args)
