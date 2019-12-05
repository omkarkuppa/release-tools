import os
import sys
import subprocess
import re
from pathlib import Path, PureWindowsPath


#
# Support Functions
#

def import_bash_helper():
    #bashrc_path = sys.argv[1]
    bashrc_path = os.path.abspath(os.environ["bashhome"][2:] + "/.bashrc")
    #print(bashrc_path)
    logfile = open(bashrc_path, "r")
    loglines = logfile.readlines()
    logfile.close()
    return loglines




#
# Main Execution Flow
#
command = 0
if len(sys.argv) > 1:
    command = sys.argv[1]
    print( command )

if command == 'f':
    bashrc_lines = import_bash_helper()

    for index, line in enumerate(bashrc_lines):
        if re.match(re.compile('# Help Function*'),line):
            helpline = line.strip('# Help Function')
        if re.match(re.compile('function.+\(\)'),line):
            print(line.strip('\n').strip('function'))
            if helpline != '':
                print(helpline.strip('#'))
                helpline = ''
                
if command == 'n':
    bashrc_path = os.environ["base"]
    crtools_path = os.environ["crtools"]
    ini_path = os.environ["inihome"]
    bashrc_lines = import_bash_helper()
    print('Navigation Shortcuts:')
    print('Command \t \t Description \n')
    for index, line in enumerate(bashrc_lines):
        if re.match(re.compile('^\s*alias'),line):
            if re.match(re.compile('.*cd'),line):
                helpline = line.strip('\t').strip('\n')
                print(helpline.replace('    alias ', ' ').replace('="cd', '     \t \t').replace('$base', bashrc_path).replace('$inihome',ini_path).replace('$crtools',crtools_path).replace('\'','').replace('\"',''))
                
